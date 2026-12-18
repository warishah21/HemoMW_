import numpy as np, pandas as pd, random, datetime as dt, math
rng = np.random.default_rng(77); random.seed(77)
OUT = '/home/claude/hemomw_mock_data'

# ------------------------------------------------ CBC (Module 1 proxy dataset)
N = 12000
sex = np.where(rng.random(N) < 0.55, 'F', 'M')
age = np.clip(np.where(rng.random(N) < .12, rng.integers(2, 17, N), np.clip(rng.normal(36, 15, N), 17, 85)), 2, 85).astype(int)
u = rng.random(N)
cond = np.empty(N, object)
for i in range(N):
    f = sex[i] == 'F'; r = u[i]
    pid = 0.38 if f else 0.14
    if r < 0.015: cond[i] = 'thal_major'
    elif r < 0.015 + 0.06: cond[i] = 'thal_trait'
    elif r < 0.075 + pid: cond[i] = 'iron_def'
    elif r < 0.075 + pid + 0.04: cond[i] = 'macrocytic'
    elif r < 0.075 + pid + 0.10: cond[i] = 'chronic'
    else: cond[i] = 'normal'
P = {'normal': ((14.5, 1.1), (12.9, 1.0), 86, 5, 13.2, .8), 'iron_def': ((11.0, 1.8), (10.0, 1.5), 72, 6, 16.5, 1.5),
     'thal_trait': ((12.6, 1.2), (11.5, 1.0), 64, 4, 14.0, .8), 'macrocytic': ((11.0, 1.8), (10.5, 1.6), 106, 6, 15, 1),
     'chronic': ((10.5, 1.6), (10.2, 1.5), 85, 6, 15, 1.5), 'thal_major': ((8.2, 1.2), (8.0, 1.2), 65, 5, 22, 3)}
rows = []; sid = 0
start = dt.datetime(2022, 1, 1); span_days = (dt.datetime(2026, 11, 30) - start).days
for i in range(N):
    c = cond[i]; m, f_, mcv0, mcvs, rdw0, rdws = P[c]
    hb0, hbs = (f_ if sex[i] == 'F' else m)
    if age[i] < 12 and c == 'normal': hb0 = 12.6
    hb0 = rng.normal(hb0, hbs); mcv0 = rng.normal(mcv0, mcvs); rdw0 = rng.normal(rdw0, rdws)
    n = 1 + min(14, rng.geometric(0.24) - 1) if c != 'thal_major' else rng.integers(8, 20)
    t = start + dt.timedelta(days=int(rng.integers(0, span_days - 30)))
    for k in range(n):
        if t > dt.datetime(2026, 11, 30): break
        hb = hb0 + rng.normal(0, 0.6)
        if c == 'thal_major': hb += rng.uniform(0, 3.5)            # post-transfusion rise
        hct = np.clip(hb * 3 * (1 + rng.normal(0, .02)), 18, 58)
        mcv = np.clip(mcv0 + rng.normal(0, 2), 50, 120)
        rbc = hct * 10 / mcv; mch = hb * 10 / rbc; mchc = hb / hct * 100
        wbc = float(np.clip(rng.lognormal(math.log(7.3), .28), 2.5, 25)); plt_ = float(np.clip(rng.normal(255, 60), 60, 600))
        if t.month in (9, 10, 11) and rng.random() < .03: wbc = rng.uniform(2, 4); plt_ = rng.uniform(15, 100)
        sid += 1
        rows.append((f'CBC-{sid:07d}', f'PT-{i+1:06d}', t.strftime('%Y-%m-%d %H:%M'), sex[i], int(age[i]), round(hb, 1), round(hct, 1), round(rbc, 2),
                     round(mcv, 1), round(mch, 1), round(mchc, 1), round(float(np.clip(rdw0 + rng.normal(0, .5), 11, 30)), 1), round(wbc, 1), int(plt_)))
        t += dt.timedelta(days=float(rng.exponential(21 if c == 'thal_major' else 70) + 1), hours=float(rng.normal(0, 3)))
cbc = pd.DataFrame(rows, columns=['sample_id', 'patient_id', 'sample_datetime', 'sex', 'age_years', 'hb_g_dl', 'hct_percent', 'rbc_million_ul', 'mcv_fl',
                                  'mch_pg', 'mchc_g_dl', 'rdw_percent', 'wbc_thousand_ul', 'platelets_thousand_ul'])
cbc = cbc.sort_values(['patient_id', 'sample_datetime']).reset_index(drop=True)
def who_low(r):
    if r.age_years < 5: return r.hb_g_dl < 11.0
    if r.age_years < 12: return r.hb_g_dl < 11.5
    if r.age_years < 15: return r.hb_g_dl < 12.0
    return r.hb_g_dl < (12.0 if r.sex == 'F' else 13.0)
cbc['low_hb_who_flag'] = cbc.apply(who_low, axis=1).astype(int)
cbc['below_donor_threshold_12_5'] = (cbc.hb_g_dl < 12.5).astype(int)
g = cbc.groupby('patient_id')
cbc['next_sample_low_hb_who'] = g['low_hb_who_flag'].shift(-1)
cbc['next_sample_below_12_5'] = g['below_donor_threshold_12_5'].shift(-1)
cbc['days_to_next_sample'] = (pd.to_datetime(g['sample_datetime'].shift(-1)) - pd.to_datetime(cbc.sample_datetime)).dt.days
cbc.to_csv(f'{OUT}/cbc_samples.csv', index=False)

# ------------------------------------------------ staff users + audit log
staff = [('U-001', 'Dr. Sumaira Qureshi', 'Admin'), ('U-002', 'Dr. Imran Siddiqui', 'Blood Bank Manager'), ('U-003', 'Dr. Nadia Hashmi', 'Medical Officer'),
         ('U-004', 'Dr. Farhan Memon', 'Medical Officer'), ('U-005', 'Kashif Ansari', 'Lab Technician'), ('U-006', 'Rubina Baloch', 'Lab Technician'),
         ('U-007', 'Shahzad Khoso', 'Phlebotomist'), ('U-008', 'Amina Rizvi', 'Phlebotomist'), ('U-009', 'Tahir Mehmood', 'Inventory Officer'),
         ('U-010', 'Sadia Naqvi', 'Data Analyst'), ('U-011', 'Mehak Younus', 'Admin'), ('U-012', 'Warishah Murtaza', 'Data Analyst')]
st = pd.DataFrame(staff, columns=['user_id', 'full_name', 'role'])
st['email'] = [f"{n.replace('Dr. ','').lower().replace(' ','.')}@hemomw.example" for n in st.full_name]
st['status'] = 'Active'; st['can_approve_outreach'] = st.role.isin(['Admin', 'Blood Bank Manager', 'Medical Officer']).astype(int)
st['password_hash'] = 'SET_BY_SEED_SCRIPT (use bcrypt; do not store plaintext)'
st.to_csv(f'{OUT}/staff_users.csv', index=False)

ACT = {'Admin': ['LOGIN', 'CREATE_USER', 'EXPORT_REPORT', 'VIEW_AUDIT_LOG'], 'Blood Bank Manager': ['LOGIN', 'APPROVE_OUTREACH', 'VIEW_FORECAST', 'RUN_WHATIF', 'EXPORT_REPORT'],
       'Medical Officer': ['LOGIN', 'APPROVE_OUTREACH', 'VIEW_DONOR_RISK', 'VIEW_SHAP', 'CHATBOT_QUERY'], 'Lab Technician': ['LOGIN', 'UPDATE_UNIT_STATUS', 'ADD_UNIT', 'ISSUE_UNIT'],
       'Phlebotomist': ['LOGIN', 'ADD_DONATION', 'RECORD_DEFERRAL'], 'Inventory Officer': ['LOGIN', 'VIEW_INVENTORY', 'ISSUE_UNIT', 'VIEW_EXPIRY_ALERTS', 'DISCARD_UNIT'],
       'Data Analyst': ['LOGIN', 'VIEW_FORECAST', 'VIEW_SHAP', 'RUN_WHATIF', 'CHATBOT_QUERY', 'EXPORT_REPORT']}
role = dict(zip(st.user_id, st.role)); aud = []
for i in range(5000):
    uid = random.choice(st.user_id.tolist()); a = random.choice(ACT[role[uid]])
    ts = dt.datetime(2026, 1, 1) + dt.timedelta(seconds=random.randint(0, 330 * 86400))
    if ts.hour < 7: ts = ts.replace(hour=random.randint(8, 20))
    ok = 1
    if a == 'LOGIN' and random.random() < .06: a = 'LOGIN_FAILED'; ok = 0
    ent = {'ISSUE_UNIT': f'BB01-PRBC-{random.randint(1,50000):07d}', 'APPROVE_OUTREACH': f'OUT-{random.randint(1,9000):06d}', 'RUN_WHATIF': f'scenario-{random.randint(1,400)}'}.get(a, '')
    aud.append((f'AUD-{i+1:06d}', ts.strftime('%Y-%m-%d %H:%M:%S'), uid, role[uid], a, ent, f'10.0.{random.randint(0,3)}.{random.randint(2,250)}', ok))
pd.DataFrame(aud, columns=['audit_id', 'timestamp', 'user_id', 'role', 'action', 'entity_ref', 'ip_address', 'success']).sort_values('timestamp').to_csv(f'{OUT}/audit_log.csv', index=False)

# ------------------------------------------------ reference tables
pd.DataFrame([('PRBC', 'Packed red blood cells', '2-6 C', 35, 'CPDA-1 bag; use FEFO'), ('PLT', 'Random-donor platelets', '20-24 C, continuous agitation', 5, 'Highest wastage risk'),
              ('FFP', 'Fresh frozen plasma', '<= -30 C', 365, 'Thaw before issue; use within 24 h of thawing')],
             columns=['component_code', 'component_name', 'storage_temperature', 'shelf_life_days', 'notes']).to_csv(f'{OUT}/storage_guidelines.csv', index=False)
PR = {'A+': ['A+', 'A-', 'O+', 'O-'], 'A-': ['A-', 'O-'], 'B+': ['B+', 'B-', 'O+', 'O-'], 'B-': ['B-', 'O-'], 'AB+': ['AB+', 'AB-', 'A+', 'A-', 'B+', 'B-', 'O+', 'O-'],
      'AB-': ['AB-', 'A-', 'B-', 'O-'], 'O+': ['O+', 'O-'], 'O-': ['O-']}
FA = {'O': 'O|A|B|AB', 'A': 'A|AB', 'B': 'B|AB', 'AB': 'AB'}
comp = [(r, 'PRBC', ' | '.join(v)) for r, v in PR.items()] + [(r, 'FFP', FA[r.rstrip('+-')] + ' (ABO plasma; Rh not considered)') for r in PR]
pd.DataFrame(comp, columns=['recipient_group', 'component', 'compatible_donor_groups']).to_csv(f'{OUT}/abo_rh_compatibility.csv', index=False)
pd.DataFrame([('T01', 'Urdu', 'Emergency request',
               'السلام علیکم! ہمارے بلڈ بینک میں {blood_group} گروپ کے خون کی فوری ضرورت ہے۔ اگر آپ آج عطیہ دے سکتے ہیں تو براہِ کرم YES لکھ کر جواب دیں۔ شکریہ۔ رکنے کے لیے STOP لکھیں۔'),
              ('T02', 'Roman Urdu', 'Emergency request', 'Assalam-o-Alaikum! Hamare blood bank mein {blood_group} blood ki fori zaroorat hai. Agar aap aaj donate kar saktay hain to YES likh kar reply karein. Shukriya. Rukne ke liye STOP likhein.'),
              ('T03', 'English', 'Emergency request', 'Assalam-o-Alaikum! Urgent need for {blood_group} blood at {blood_bank_name}. Reply YES if you can donate today. Reply STOP to opt out.'),
              ('T04', 'English', 'Donation reminder', 'Dear {donor_name}, you are eligible to donate again from {eligible_date}. Visit {blood_bank_name} (open 9am-8pm). Reply STOP to opt out.'),
              ('T05', 'Roman Urdu', 'Donation reminder', 'Mohtaram {donor_name}, aap {eligible_date} se dobara blood donate kar saktay hain. {blood_bank_name} subah 9 se raat 8 baje tak khula hai. Rukne ke liye STOP likhein.')],
             columns=['template_id', 'language', 'purpose', 'body']).to_csv(f'{OUT}/outreach_templates.csv', index=False, encoding='utf-8-sig')

docs = [('SOP-01', 'Donor eligibility criteria (mock)', 'Eligibility', 'Mock criteria for project use only; confirm with SBTA / hospital policy. Age 18-60 years. Weight at least 50 kg. Haemoglobin at least 12.5 g/dL. Minimum interval between whole-blood donations: 90 days for males, 120 days for females. Donors with a reactive TTI screening result are permanently deferred. Final eligibility is always decided by the medical officer.'),
        ('SOP-02', 'Mandatory TTI screening', 'Screening', 'Every donation is screened for HBsAg, Anti-HCV, HIV, syphilis and malaria parasite before components are released. Reactive units are quarantined and discarded; the donor is informed through the medical officer, never through automated messages.'),
        ('SOP-03', 'Component storage and shelf life', 'Storage', 'PRBC: 2-6 C, 35 days. Platelets (RDP): 20-24 C with agitation, 5 days. FFP: at or below -30 C, 365 days. Issue stock on a first-expiry-first-out (FEFO) basis.'),
        ('SOP-04', 'Emergency shortage protocol', 'Emergency', 'When projected shortage risk is HIGH (probability >= 70%), the manager reviews the ranked donor list, approves the message template, and the system sends only to donors with valid consent. Replacement donors are requested from the patient family in parallel.'),
        ('SOP-05', 'Outreach consent and opt-out', 'Outreach', 'Messages are sent only to donors with recorded SMS or WhatsApp consent. A STOP reply is honoured immediately and logged. No outreach is sent between 22:00 and 07:00 unless the request is an Emergency and a manager approves it.'),
        ('SOP-06', 'Expiry and wastage handling', 'Wastage', 'Units flagged HIGH wastage risk should be reviewed daily. Options: issue first, transfer to a partner hospital, or prioritise for scheduled procedures. Expired units are discarded and logged with a reason.'),
        ('SOP-07', 'Alert thresholds', 'Risk thresholds', 'Risk levels use editable thresholds: HIGH at probability >= 70%, MEDIUM at >= 40%, otherwise LOW. Low-stock notifications follow inventory_thresholds.csv.'),
        ('SOP-08', 'Seasonal demand notes (Pakistan)', 'Planning', 'Donations fall during Ramadan daytime hours, Eid holidays and Ashura. Platelet demand rises between September and November (dengue season). Thalassaemia patients need regular PRBC transfusions throughout the year. Road-traffic emergencies increase around Eid travel.')]
pd.DataFrame(docs, columns=['doc_id', 'title', 'category', 'text']).to_csv(f'{OUT}/rag_sop_documents.csv', index=False)
print(cbc.shape, cbc.below_donor_threshold_12_5.mean(), cbc.groupby('sex').hb_g_dl.mean().round(2).to_dict())
