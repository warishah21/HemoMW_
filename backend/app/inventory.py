from datetime import date, timedelta
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import Integer, case, cast, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from .authenticate import audit
from .config import settings
from .datamodels import BloodUnit,Donor,InventoryThreshold, StorageGuideline
from .db import get_db
from .models import User
from .security import get_current_user, require_role


router = APIRouter(prefix="/api/inventory",tags=["inventory"],dependencies=[Depends(get_current_user)])
BLOOD_GROUPS = ["A+","A-","B+","B-","AB+","AB-","O+","O-"]
Group = Literal["A+","A-","B+","B-","AB+","AB-","O+","O-"]
Component = Literal["PRBC", "PLT", "FFP"]
Status = Literal["In Stock","Issued","Expired","Discarded - TTI reactive","Discarded - damaged/lipaemic/leak",]
DEFAULT_SHELF_LIFE = {"PRBC": 35, "PLT": 5, "FFP": 365}
DEFAULT_VOLUME = {"PRBC": 280, "PLT": 60, "FFP": 220}
STORAGE = {"PRBC": "2-6 C (blood bank refrigerator)","PLT": "20-24 C with continuous agitation","FFP": "<= -30 C (plasma freezer)",}

def as_of() -> date:
    if settings.inventoryDate is not None:
        return settings.inventoryDate
    return date.today()


def stock_status(usable: int, critical: int, minimum: int, reorder: int) -> str:
    if usable <= critical:
        return "Critical"
    if usable <= minimum:
        return "Low Stock"
    if usable <= reorder:
        return "Reorder Soon"
    return "Available"

class UnitCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    blood_group: Group
    component: Component
    collection_date: date
    volume_ml: int | None = Field(default=None, ge=20, le=600)
    donor_id: str | None = Field(default=None, max_length=10)

class unitStatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: Status
class ThresholdUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    critical_level: int = Field(ge=0, le=1000)
    min_stock_level: int = Field(ge=0, le=1000)
    reorder_level: int = Field(ge=0, le=1000)

def unitOut(unit: BloodUnit, today: date) -> dict:
    return {"unit_id": unit.unit_id,"blood_group": unit.blood_group,"component": unit.component,"volume_ml": unit.volume_ml,"collection_date": unit.collection_date,"expiry_date": unit.expiry_date,"status": unit.status,"days_left": (unit.expiry_date - today).days if unit.expiry_date else None,}

@router.get("/summary")
def summary(db: Session = Depends(get_db)):
    today = as_of()
    in_stock = BloodUnit.status == "In Stock"
    usable = BloodUnit.expiry_date >= today

    def count_if(condition):
        return func.coalesce(func.sum(case((condition, 1), else_=0)), 0)

    counts = {
        (row.blood_group, row.component): row
        for row in db.execute(
            select(
                BloodUnit.blood_group,
                BloodUnit.component,
                count_if(usable).label("usable"),
                count_if(~usable).label("overdue"),
                count_if(usable & (BloodUnit.expiry_date <= today + timedelta(days=3))).label("exp3"),
                count_if(usable & (BloodUnit.expiry_date <= today + timedelta(days=7))).label("exp7"),
                func.min(case((usable, BloodUnit.expiry_date))).label("nearest"),
            )
            .where(in_stock)
            .group_by(BloodUnit.blood_group, BloodUnit.component)
        )
    }

    thresholds = db.scalars(select(InventoryThreshold)).all()
    thresholds.sort(key=lambda t: (BLOOD_GROUPS.index(t.blood_group), t.component))

    rows = []
    for t in thresholds:
        c = counts.get((t.blood_group, t.component))
        usable_units = int(c.usable) if c else 0
        rows.append(
            {
                "threshold_id": t.id,
                "blood_group": t.blood_group,
                "component": t.component,
                "usable_units": usable_units,
                "expiring_3d": int(c.exp3) if c else 0,
                "expiring_7d": int(c.exp7) if c else 0,
                "overdue_units": int(c.overdue) if c else 0,
                "nearest_expiry": c.nearest if c else None,
                "critical_level": t.critical_level,
                "min_stock_level": t.min_stock_level,
                "reorder_level": t.reorder_level,
                "status": stock_status(
                    usable_units, t.critical_level, t.min_stock_level, t.reorder_level
                ),
            }
        )

    return {
        "as_of": today,
        "rows": rows,
        "totals": {
            "usable_units": sum(r["usable_units"] for r in rows),
            "expiring_7d": sum(r["expiring_7d"] for r in rows),
            "overdue_units": sum(r["overdue_units"] for r in rows),
            "low_rows": sum(r["status"] in ("Low Stock", "Critical") for r in rows),
            "critical_rows": sum(r["status"] == "Critical" for r in rows),
        },
    }


@router.get("/units")
def list_units(
    status: str | None = None,
    blood_group: str | None = None,
    component: str | None = None,
    q: str | None = Query(default=None, max_length=30),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=100),
    db: Session = Depends(get_db),
):
    today = as_of()
    query = select(BloodUnit)
    if status:
        query = query.where(BloodUnit.status == status)
    if blood_group:
        query = query.where(BloodUnit.blood_group == blood_group)
    if component:
        query = query.where(BloodUnit.component == component)
    if q:
        query = query.where(BloodUnit.unit_id.ilike(f"%{q.strip()}%"))

    total = db.scalar(select(func.count()).select_from(query.subquery()))
    if status == "In Stock":  # first-expiry-first-out
        query = query.order_by(BloodUnit.expiry_date, BloodUnit.unit_id)
    else:
        query = query.order_by(BloodUnit.collection_date.desc(), BloodUnit.unit_id.desc())
    units = db.scalars(query.offset((page - 1) * page_size).limit(page_size)).all()
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": [unitOut(u, today) for u in units],
    }


@router.get("/guidelines")
def guidelines(db: Session = Depends(get_db)):
    rows = db.scalars(select(StorageGuideline).order_by(StorageGuideline.component_code)).all()
    return [
        {
            "component_code": g.component_code,
            "component_name": g.component_name,
            "storage_temperature": g.storage_temperature,
            "shelf_life_days": g.shelf_life_days,
            "notes": g.notes,
        }
        for g in rows
    ]


#editing (staff and admin)
@router.post("/units", status_code=201)
def add_unit(
    data: UnitCreate,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    today = as_of()
    if data.collection_date > today:
        raise HTTPException(422, "Collection date cannot be in the future")
    if data.donor_id and not db.get(Donor, data.donor_id):
        raise HTTPException(422, "Unknown donor ID")

    guideline = db.get(StorageGuideline, data.component)
    shelf_life = guideline.shelf_life_days if guideline else DEFAULT_SHELF_LIFE[data.component]
    expiry = data.collection_date + timedelta(days=shelf_life)
    if expiry < today:
        raise HTTPException(
            422, f"A {data.component} unit collected on that date has already expired"
        )
    last = db.scalar(
        select(func.max(cast(func.substr(BloodUnit.unit_id, func.length(BloodUnit.unit_id) - 6, 7), Integer)))
    )
    unit = BloodUnit(
        unit_id=f"BB01-{data.component}-{(last or 0) + 1:07d}",
        donor_id=data.donor_id,
        blood_group=data.blood_group,
        component=data.component,
        volume_ml=data.volume_ml or DEFAULT_VOLUME[data.component],
        collection_date=data.collection_date,
        expiry_date=expiry,
        storage_condition=STORAGE[data.component],
        status="In Stock",
    )
    db.add(unit)
    audit(db, request, "unit_added", user, f"{unit.unit_id} {unit.blood_group} {unit.component}")
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Another unit was added at the same moment. Please try again.")
    return unitOut(unit, today)


@router.patch("/units/{unit_id}")
def update_unit_status( unit_id: str,data: unitStatusUpdate,request: Request,user: User = Depends(get_current_user),db: Session = Depends(get_db),):
    today = as_of()
    unit = db.get(BloodUnit, unit_id)
    if not unit:
        raise HTTPException(404, "Unit not found")
    old, new = unit.status, data.status
    if old == new:
        return unitOut(unit, today)

    if new == "Issued" and unit.expiry_date < today:
        raise HTTPException(400, "This unit is past its expiry date and cannot be issued")
    if new == "Expired" and unit.expiry_date > today:
        raise HTTPException(400, "This unit has not reached its expiry date yet")

    unit.status = new
    if new == "In Stock":  # correcting a mistake
        unit.status_date = unit.issue_date = unit.request_id = unit.days_to_use = None
    else:
        unit.status_date = today
        if new == "Issued":
            unit.issue_date = today
            unit.days_to_use = (today - unit.collection_date).days
    audit(db, request, "unit_status_changed", user, f"{unit.unit_id}: {old} -> {new}")
    db.commit()
    return unitOut(unit, today)


@router.patch("/thresholds/{threshold_id}")
def update_thresholds(
    threshold_id: int,
    data: ThresholdUpdate,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not data.critical_level <= data.min_stock_level <= data.reorder_level:
        raise HTTPException(422, "Levels must satisfy: critical <= minimum <= reorder")
    row = db.get(InventoryThreshold, threshold_id)
    if not row:
        raise HTTPException(404, "Threshold not found")
    row.critical_level = data.critical_level
    row.min_stock_level = data.min_stock_level
    row.reorder_level = data.reorder_level
    audit(
        db, request, "thresholds_updated", user,
        f"{row.blood_group} {row.component}: {data.critical_level}/{data.min_stock_level}/{data.reorder_level}",
    )
    db.commit()
    return {"ok": True}


# ---------- admin only ----------
@router.delete("/units/{unit_id}", status_code=204)
def delete_unit(
    unit_id: str,
    request: Request,
    admin: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    unit = db.get(BloodUnit, unit_id)
    if not unit:
        raise HTTPException(404, "Unit not found")
    db.delete(unit)
    audit(db, request, "unit_deleted", admin, unit_id)
    db.commit()
