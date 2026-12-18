import argparse
from pathlib import Path
from sqlalchemy import Boolean, Date, DateTime, Float, Integer, delete, func, insert, select

from app import models
from app.datamodels import (AboCompatibility, BloodRequest, BloodUnit, CalendarDay, Donation, Donor,InventoryThreshold, OutreachLog, OutreachTemplate, SopDocument, StorageGuideline,)
from app.db import Base, SessionLocal, engine
import pandas as pd

SOURCES = [
    ("donors.csv", Donor),
    ("donations.csv", Donation),
    ("blood_requests.csv", BloodRequest),
    ("blood_units.csv", BloodUnit),
    ("inventory_thresholds.csv", InventoryThreshold),
    ("storage_guidelines.csv", StorageGuideline),
    ("abo_rh_compatibility.csv", AboCompatibility),
    ("calendar_features.csv", CalendarDay),
    ("outreach_templates.csv", OutreachTemplate),
    ("outreach_log.csv", OutreachLog),
    ("rag_sop_documents.csv", SopDocument),
]
CHUNK = 5000


def to_records(df: pd.DataFrame, model) -> list[dict]:
    """Keep the model's columns and convert them to the right Python types."""
    columns = {c.name: c for c in model.__table__.columns if c.name in df.columns}
    df = df[list(columns)].copy()
    for name, column in columns.items():
        kind = column.type
        if isinstance(kind, DateTime):
            df[name] = pd.to_datetime(df[name])
        elif isinstance(kind, Date):
            df[name] = pd.to_datetime(df[name]).dt.date
        elif isinstance(kind, Boolean):
            df[name] = df[name].astype(bool)
        elif isinstance(kind, Integer) and not df[name].isna().any():
            df[name] = df[name].astype("int64")
        elif isinstance(kind, Float):
            df[name] = df[name].astype("float64")
    df = df.astype(object).where(df.notna(), None)  # NaN/NaT -> NULL
    return df.to_dict("records")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("data_dir", type=Path)
    parser.add_argument("--reset", action="store_true", help="empty the data tables first")
    args = parser.parse_args()

    missing = [f for f, _ in SOURCES if not (args.data_dir / f).exists()]
    if missing:
        raise SystemExit(f"Missing files in {args.data_dir}: {', '.join(missing)}")

    Base.metadata.create_all(engine)

    with SessionLocal() as db:
        if args.reset:
            for _, model in reversed(SOURCES):
                db.execute(delete(model))
            db.commit()
            print("Existing data tables emptied.")

        for filename, model in SOURCES:
            if db.scalar(select(func.count()).select_from(model)):
                print(f"skip   {model.__tablename__:<24} already has rows (use --reset to reload)")
                continue
            df = pd.read_csv(args.data_dir / filename, encoding="utf-8-sig")
            records = to_records(df, model)
            for start in range(0, len(records), CHUNK):
                db.execute(insert(model), records[start:start + CHUNK])
            db.commit()
            print(f"loaded {model.__tablename__:<24} {len(records):>6} rows")


if __name__ == "__main__":
    main()
