from datetime import date as DateType,datetime
from sqlalchemy import Index, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped,mapped_column
from .db import Base

class Donor(Base):
    __tablename__ = "donors"

    donor_id: Mapped[str] = mapped_column(String(10), primary_key=True)
    full_name: Mapped[str] = mapped_column(String(80))
    sex: Mapped[str] = mapped_column(String(1))
    date_of_birth_year: Mapped[int]
    blood_group: Mapped[str] = mapped_column(String(3), index=True)
    weight_kg: Mapped[float]
    donor_type: Mapped[str] = mapped_column(String(40))
    city: Mapped[str] = mapped_column(String(30))
    area: Mapped[str] = mapped_column(String(40))
    distance_to_blood_bank_km: Mapped[float]
    phone_masked_mock: Mapped[str] = mapped_column(String(20))
    cnic_masked: Mapped[str] = mapped_column(String(20))
    registration_date: Mapped[DateType]
    preferred_language: Mapped[str] = mapped_column(String(20))
    consent_sms: Mapped[bool]
    consent_whatsapp: Mapped[bool]
    opted_out: Mapped[bool]
    opt_out_date: Mapped[DateType | None]
    permanently_deferred_tti: Mapped[bool]
    donations_before_dataset: Mapped[int]
    accepted_donations_in_dataset: Mapped[int]
    deferrals_in_dataset: Mapped[int]
    last_donation_date: Mapped[DateType | None]


class Donation(Base):
    __tablename__ = "donations"

    donation_id: Mapped[str] = mapped_column(String(12), primary_key=True)
    donor_id: Mapped[str] = mapped_column(String(10), index=True)
    donation_date: Mapped[DateType] = mapped_column(index=True)
    donation_time: Mapped[str] = mapped_column(String(5))
    donation_source: Mapped[str] = mapped_column(String(20))
    camp_name: Mapped[str | None] = mapped_column(String(80))
    hb_g_dl: Mapped[float]
    weight_kg: Mapped[float]
    bp_systolic: Mapped[int]
    bp_diastolic: Mapped[int]
    pulse_bpm: Mapped[int]
    temp_f: Mapped[float]
    days_since_last_donation: Mapped[float | None]
    outcome: Mapped[str] = mapped_column(String(12))
    deferral_reason: Mapped[str | None] = mapped_column(String(60))
    bag_volume_ml: Mapped[float | None]
    tti_screening: Mapped[str] = mapped_column(String(40))


class BloodRequest(Base):
    __tablename__ = "blood_requests"

    request_id: Mapped[str] = mapped_column(String(14), primary_key=True)
    request_datetime: Mapped[datetime] = mapped_column(index=True)
    patient_mrn: Mapped[str] = mapped_column(String(16))
    patient_age: Mapped[int]
    patient_sex: Mapped[str] = mapped_column(String(1))
    department: Mapped[str] = mapped_column(String(40))
    diagnosis: Mapped[str] = mapped_column(String(80))
    blood_group: Mapped[str] = mapped_column(String(3), index=True)
    component: Mapped[str] = mapped_column(String(4))
    units_requested: Mapped[int]
    urgency: Mapped[str] = mapped_column(String(12))
    requester_type: Mapped[str] = mapped_column(String(40))
    units_issued: Mapped[int]
    fulfilment_status: Mapped[str] = mapped_column(String(16))
    replacement_donors_requested: Mapped[int]


class BloodUnit(Base):
    __tablename__ = "blood_units"
    __table_args__ = (Index("ix_units_stock", "status", "blood_group", "component"),)
    unit_id: Mapped[str] = mapped_column(String(20), primary_key=True)
    donation_id: Mapped[str | None] = mapped_column(String(12), index=True)
    donor_id: Mapped[str | None] = mapped_column(String(10), index=True)
    blood_group: Mapped[str] = mapped_column(String(3))
    component: Mapped[str] = mapped_column(String(4))
    volume_ml: Mapped[int]
    collection_date: Mapped[DateType]
    expiry_date: Mapped[DateType] = mapped_column(index=True)
    storage_condition: Mapped[str] = mapped_column(String(40))
    status: Mapped[str] = mapped_column(String(40))
    status_date: Mapped[DateType | None]
    request_id: Mapped[str | None] = mapped_column(String(14))
    issue_date: Mapped[DateType | None]
    days_to_use: Mapped[float | None]


class InventoryThreshold(Base):
    __tablename__ = "inventory_thresholds"
    __table_args__ = (UniqueConstraint("blood_group", "component"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    blood_group: Mapped[str] = mapped_column(String(3))
    component: Mapped[str] = mapped_column(String(4))
    avg_daily_demand: Mapped[float]
    min_stock_level: Mapped[int]
    reorder_level: Mapped[int]
    critical_level: Mapped[int]


class StorageGuideline(Base):
    __tablename__ = "storage_guidelines"
    component_code: Mapped[str] = mapped_column(String(4), primary_key=True)
    component_name: Mapped[str] = mapped_column(String(40))
    storage_temperature: Mapped[str] = mapped_column(String(40))
    shelf_life_days: Mapped[int]
    notes: Mapped[str] = mapped_column(String(120))


class AboCompatibility(Base):
    __tablename__ = "abo_rh_compatibility"
    __table_args__ = (UniqueConstraint("recipient_group", "component"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    recipient_group: Mapped[str] = mapped_column(String(3))
    component: Mapped[str] = mapped_column(String(4))
    compatible_donor_groups: Mapped[str] = mapped_column(String(60))


class CalendarDay(Base):
    __tablename__ = "calendar_features"
    date: Mapped[DateType] = mapped_column(primary_key=True)
    day_of_week: Mapped[str] = mapped_column(String(10))
    month: Mapped[int]
    is_ramadan: Mapped[bool]
    is_eid_holiday: Mapped[bool]
    is_ashura: Mapped[bool]
    is_public_holiday: Mapped[bool]
    holiday_name: Mapped[str | None] = mapped_column(String(40))
    dengue_index: Mapped[float]
    dengue_season: Mapped[bool]
    avg_temp_c: Mapped[float]
    monsoon_rain: Mapped[bool]


class OutreachTemplate(Base):
    __tablename__ = "outreach_templates"
    template_id: Mapped[str] = mapped_column(String(4), primary_key=True)
    language: Mapped[str] = mapped_column(String(20))
    purpose: Mapped[str] = mapped_column(String(30))
    body: Mapped[str] = mapped_column(Text)


class OutreachLog(Base):
    __tablename__ = "outreach_log"
    outreach_id: Mapped[str] = mapped_column(String(12), primary_key=True)
    campaign_date: Mapped[DateType] = mapped_column(index=True)
    campaign_type: Mapped[str] = mapped_column(String(20))
    requested_group: Mapped[str] = mapped_column(String(3))
    urgency: Mapped[str] = mapped_column(String(12))
    units_needed: Mapped[int]
    donor_id: Mapped[str] = mapped_column(String(10), index=True)
    donor_group: Mapped[str] = mapped_column(String(3))
    channel: Mapped[str] = mapped_column(String(12))
    template_id: Mapped[str] = mapped_column(String(4))
    message_language: Mapped[str] = mapped_column(String(20))
    donor_pref_language: Mapped[str] = mapped_column(String(20))
    language_match: Mapped[bool]
    sent_hour: Mapped[int]
    approved_by: Mapped[str] = mapped_column(String(10))
    consent_valid: Mapped[bool]
    delivered: Mapped[bool]
    response: Mapped[str] = mapped_column(String(20))
    response_time_min: Mapped[float | None]
    donated_within_24h: Mapped[bool]
    opt_out_flag: Mapped[bool]
    donor_age: Mapped[int]
    donor_sex: Mapped[str] = mapped_column(String(1))
    days_since_last_donation: Mapped[int]
    lifetime_donations: Mapped[int]
    distance_km: Mapped[float]
    donor_type: Mapped[str] = mapped_column(String(40))
    prev_outreach_count: Mapped[int]
    prev_acceptances: Mapped[int]
    is_ramadan: Mapped[bool]


class SopDocument(Base):
    __tablename__ = "rag_sop_documents"

    doc_id: Mapped[str] = mapped_column(String(10), primary_key=True)
    title: Mapped[str] = mapped_column(String(80))
    category: Mapped[str] = mapped_column(String(30))
    text: Mapped[str] = mapped_column(Text)
