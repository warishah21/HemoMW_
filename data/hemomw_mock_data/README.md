# HemoMW – Pakistan-style MOCK data pack

**All data is synthetic.** Names, phones (03xx-000xxxx, deliberately non-allocatable), CNICs (masked) and MRNs are fake. Never message these numbers. Not clinical or operational evidence – label results as *simulated*.

Setting: one Karachi hospital blood bank (BB01). Window: 2021-10-01 to 2026-11-30 (first 3 months = warm-up; the daily/ML files start 2022-01-01).
Pakistan-specific realism: ABO/Rh mix (B+ ~32%, O+ ~26%, A+ ~21%, AB+ ~8%, negatives ~13%), mostly male/replacement donors (family-donor culture), Hb cut-off 12.5 g/dL, 50 kg minimum, 90/120-day male/female interval, mandatory TTI screen (HBV, HCV, HIV, syphilis, malaria), Karachi areas, high anaemia in women, thalassaemia major patients, dengue peak Sep–Nov, Ramadan/Eid/Ashura effects, Urdu / Roman Urdu / English SMS-WhatsApp templates. Eligibility values are typical – confirm with SBTA / your supervisor.

| File | Rows (approx) | Used by |
|---|---|---|
| donors.csv | 26k | Modules 1, 2, outreach |
| donations.csv | 37k | Module 1 (target: outcome / deferral_reason = Low haemoglobin) |
| cbc_samples.csv | 45k | Module 1 proxy (targets: next_sample_low_hb_who, next_sample_below_12_5) |
| outreach_log.csv | 12k | Module 2 (target: response == Accepted, or donated_within_24h) |
| blood_units.csv | 50k | Inventory (status: Issued / Expired / In Stock / Discarded) |
| blood_requests.csv | 24k | Demand source (urgency, department, diagnosis, fulfilment) |
| daily_demand_by_group.csv | 40k | Module 3 forecasting (units_requested per day/group/component) |
| daily_inventory_snapshot.csv | 40k | Dashboard / features |
| ml_wastage_dataset.csv | 9.5k | Module 4 (target: expired_before_use; PRBC at 7 days left, PLT at 2 days left) |
| ml_shortage_dataset.csv | 40k | Module 5 (target: shortage_next7d) |
| calendar_features.csv | 1.9k | Exogenous features (Ramadan, Eid, Ashura, holidays, dengue index, temp) |
| inventory_thresholds.csv, storage_guidelines.csv, abo_rh_compatibility.csv | small | Rules / editable thresholds |
| outreach_templates.csv | 5 | Approved message templates (Urdu script, Roman Urdu, English) |
| staff_users.csv, audit_log.csv | 12 / 5k | RBAC + audit trail |
| rag_sop_documents.csv | 8 | RAG chatbot knowledge base |

Notes
- PLT = random-donor platelets (5-day shelf life), FFP = fresh frozen plasma, PRBC = packed red cells (35 days).
- Realised rates: PRBC expiry ~3%, platelet expiry ~21%, shortage_next7d ~10% (O- ~28%), donor deferral ~13%, outreach acceptance ~21%.
- Use time-aware splits for Modules 3–5 and group-aware splits (donor_id / patient_id) for Modules 1–2 to avoid leakage.
- cbc_samples.csv includes sex/age, which your real dataset lacks – drop them to mimic it.
- Reproduce: `python gen_data.py && python gen_data2.py` (seed 2026).
