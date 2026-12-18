import os
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["SECRET_KEY"] = "test-only-secret-key-0123456789abcdef"
from datetime import date
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.config import settings
from app.datamodels import BloodUnit, InventoryThreshold, StorageGuideline
from app.db import Base, get_db
from app.main import app
from app.models import User
from app.security import password_hasher

TODAY = date(2026, 11, 30)
PW = "Correct-pass-1"
def unit(n, group, comp, collected, expiry, status="In Stock"):
    return BloodUnit(
        unit_id=f"BB01-{comp}-{n:07d}", blood_group=group, component=comp, volume_ml=280,
        collection_date=collected, expiry_date=expiry, storage_condition="x", status=status,
    )


@pytest.fixture
def clients(monkeypatch):
    monkeypatch.setattr(settings, "inventory_as_of_date", TODAY)
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    with Session() as db:
        for email, role in (("admin@hemomw.com", "admin"), ("staff@hemomw.com", "staff")):
            db.add(User(full_name=role, email=email, role=role, password_hash=password_hasher.hash(PW)))
        db.add_all([
            InventoryThreshold(blood_group="O-", component="PRBC", avg_daily_demand=1,
                               min_stock_level=7, reorder_level=13, critical_level=4),
            InventoryThreshold(blood_group="A+", component="PRBC", avg_daily_demand=3,
                               min_stock_level=2, reorder_level=3, critical_level=1),
            StorageGuideline(component_code="PRBC", component_name="Packed red blood cells",
                             storage_temperature="2-6 C", shelf_life_days=35, notes="n"),
        ])
        db.add_all([
            unit(1, "O-", "PRBC", date(2026, 11, 20), date(2026, 12, 2)),   
            unit(2, "O-", "PRBC", date(2026, 11, 25), date(2026, 12, 29)),
            unit(3, "O-", "PRBC", date(2026, 11, 26), date(2026, 12, 30)),
            unit(4, "O-", "PRBC", date(2026, 10, 1), date(2026, 11, 5)),    
            unit(5, "O-", "PRBC", date(2026, 9, 1), date(2026, 10, 6), "Issued"),
        ])
        db.commit()

    def override():
        with Session() as db:
            yield db

    app.dependency_overrides[get_db] = override
    out = {}
    for name in ("admin", "staff"):
        c = TestClient(app)
        assert c.post("/api/auth/login", json={"email": f"{name}@hemomw.com", "password": PW}).status_code == 200
        out[name] = c
    out["anon"] = TestClient(app)
    yield out
    app.dependency_overrides.clear()


def test_requires_login(clients):
    assert clients["anon"].get("/api/inventory/summary").status_code == 401
    assert clients["anon"].get("/api/inventory/units").status_code == 401


def test_summary_counts_and_status(clients):
    data = clients["staff"].get("/api/inventory/summary").json()
    assert data["as_of"] == "2026-11-30"
    row = next(r for r in data["rows"] if r["blood_group"] == "O-")
    assert row["usable_units"] == 3 and row["overdue_units"] == 1
    assert row["expiring_3d"] == 1 and row["expiring_7d"] == 1
    assert row["nearest_expiry"] == "2026-12-02"
    assert row["status"] == "Critical"  # 3 <= critical level 4
    assert next(r for r in data["rows"] if r["blood_group"] == "A+")["status"] == "Critical"  # 0 units
    assert data["totals"]["overdue_units"] == 1


def test_units_list_is_first_expiry_first(clients):
    res = clients["staff"].get("/api/inventory/units", params={"status": "In Stock"}).json()
    assert res["total"] == 4
    assert [u["unit_id"][-1] for u in res["items"]] == ["4", "1", "2", "3"]
    assert res["items"][0]["days_left"] < 0


def test_staff_adds_unit_with_computed_expiry(clients):
    res = clients["staff"].post("/api/inventory/units", json={
        "blood_group": "A+", "component": "PRBC", "collection_date": "2026-11-28"})
    assert res.status_code == 201
    body = res.json()
    assert body["expiry_date"] == "2027-01-02"  
    assert body["unit_id"] == "BB01-PRBC-0000006" and body["status"] == "In Stock"
    future = clients["staff"].post("/api/inventory/units", json={
        "blood_group": "A+", "component": "PRBC", "collection_date": "2026-12-05"})
    assert future.status_code == 422
    old = clients["staff"].post("/api/inventory/units", json={
        "blood_group": "A+", "component": "PRBC", "collection_date": "2026-09-01"})
    assert old.status_code == 422  


def test_status_rules(clients):
    staff = clients["staff"]
    ok = staff.patch("/api/inventory/units/BB01-PRBC-0000002", json={"status": "Issued"})
    assert ok.status_code == 200 and ok.json()["status"] == "Issued"
    assert staff.patch("/api/inventory/units/BB01-PRBC-0000004", json={"status": "Issued"}).status_code == 400
    assert staff.patch("/api/inventory/units/BB01-PRBC-0000003", json={"status": "Expired"}).status_code == 400
    assert staff.patch("/api/inventory/units/BB01-PRBC-0000004", json={"status": "Expired"}).status_code == 200
    assert staff.patch("/api/inventory/units/BB01-PRBC-0000003", json={"status": "Nonsense"}).status_code == 422
    assert staff.patch("/api/inventory/units/NOPE", json={"status": "Issued"}).status_code == 404
    data = staff.get("/api/inventory/summary").json()
    assert next(r for r in data["rows"] if r["blood_group"] == "O-")["usable_units"] == 2


def test_thresholds_editable_by_staff_with_validation(clients):
    rows = clients["staff"].get("/api/inventory/summary").json()["rows"]
    tid = next(r for r in rows if r["blood_group"] == "O-")["threshold_id"]
    bad = clients["staff"].patch(f"/api/inventory/thresholds/{tid}",
                                 json={"critical_level": 9, "min_stock_level": 5, "reorder_level": 8})
    assert bad.status_code == 422
    good = clients["staff"].patch(f"/api/inventory/thresholds/{tid}",
                                  json={"critical_level": 1, "min_stock_level": 2, "reorder_level": 3})
    assert good.status_code == 200
    row = next(r for r in clients["staff"].get("/api/inventory/summary").json()["rows"] if r["blood_group"] == "O-")
    assert row["status"] == "Reorder Soon"  # 3 units, reorder level 3


def test_only_admin_can_delete(clients):
    assert clients["staff"].delete("/api/inventory/units/BB01-PRBC-0000005").status_code == 403
    assert clients["admin"].delete("/api/inventory/units/BB01-PRBC-0000005").status_code == 204
    assert clients["admin"].delete("/api/inventory/units/BB01-PRBC-0000005").status_code == 404


def test_guidelines(clients):
    assert clients["staff"].get("/api/inventory/guidelines").json()[0]["shelf_life_days"] == 35
