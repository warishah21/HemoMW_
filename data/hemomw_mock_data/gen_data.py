import numpy as np, pandas as pd, datetime as dt, os, random, math, bisect
from collections import deque, defaultdict

SEED = 2026
random.seed(SEED); rng = np.random.default_rng(SEED)
OUT = '/home/claude/hemomw_mock_data'; os.makedirs(OUT, exist_ok=True)
D = dt.date
SIM_START = D(2021, 10, 1); END = D(2026, 11, 30)
BB_NAME = 'HemoMW Teaching Hospital Blood Bank (Karachi)'

GROUPS = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']
GW = np.array([21, 3.5, 32, 4, 8, 1.5, 26, 4]); GW = GW / GW.sum()          # Pakistan-like ABO/Rh mix
DW = GW * np.array([1, 1, 1, 1, 1, 0.8, 1, 1.6]); DW = DW / DW.sum()        # O- over-requested in emergencies
COMPS = ['PRBC', 'PLT', 'FFP']
SHELF = {'PRBC': 35, 'PLT': 5, 'FFP': 365}
STORAGE = {'PRBC': '2-6 C (blood bank refrigerator)', 'PLT': '20-24 C with continuous agitation', 'FFP': '<= -30 C (plasma freezer)'}
COMP_VOL = {'PRBC': (250, 300), 'PLT': (50, 70), 'FFP': (180, 250)}

def span(a, b):
    a = D.fromisoformat(a); b = D.fromisoformat(b)
    return {a + dt.timedelta(i) for i in range((b - a).days + 1)}
RAMADAN = (span('2022-04-03', '2022-05-01') | span('2023-03-24', '2023-04-21') | span('2024-03-12', '2024-04-09')
           | span('2025-03-02', '2025-03-30') | span('2026-02-19', '2026-03-19'))
EID = (span('2022-05-03', '2022-05-05') | span('2022-07-10', '2022-07-12') | span('2023-04-22', '2023-04-24')
       | span('2023-06-29', '2023-07-01') | span('2024-04-10', '2024-04-12') | span('2024-06-17', '2024-06-19')
       | span('2025-03-31', '2025-04-02') | span('2025-06-07', '2025-06-09') | span('2026-03-21', '2026-03-23')
       | span('2026-05-28', '2026-05-30'))
ASHURA = (span('2022-08-08', '2022-08-09') | span('2023-07-28', '2023-07-29') | span('2024-07-16', '2024-07-17')
          | span('2025-07-05', '2025-07-06') | span('2026-06-25', '2026-06-26'))
FIXED_HOL = {(2, 5): 'Kashmir Solidarity Day', (3, 23): 'Pakistan Day', (5, 1): 'Labour Day',
             (8, 14): 'Independence Day', (11, 9): 'Iqbal Day', (12, 25): "Quaid-e-Azam Day / Christmas"}
DENGUE_Y = {2021: 1.0, 2022: 1.0, 2023: 1.4, 2024: 0.9, 2025: 1.2, 2026: 1.1}
KHI_TEMP = [19, 21, 26, 30, 32, 33, 31, 30, 30, 29, 25, 20]

def cal(d):
    doy = d.timetuple().tm_yday
    dengue = 1 + DENGUE_Y[d.year] * 1.1 * math.exp(-0.5 * ((doy - 283) / 28) ** 2)
    return dict(date=d, day_of_week=d.strftime('%A'), dow=d.weekday(), month=d.month,
                is_ramadan=int(d in RAMADAN), is_eid_holiday=int(d in EID), is_ashura=int(d in ASHURA),
                is_public_holiday=int((d.month, d.day) in FIXED_HOL), holiday_name=FIXED_HOL.get((d.month, d.day), ''),
                dengue_index=round(dengue, 3), dengue_season=int(d.month in (9, 10, 11)),
                avg_temp_c=round(KHI_TEMP[d.month - 1] + random.gauss(0, 1.5), 1),
                monsoon_rain=int(d.month in (7, 8, 9) and random.random() < 0.15))
CAL = {}
d = SIM_START
while d <= END:
    CAL[d] = cal(d); d += dt.timedelta(1)
pd.DataFrame(CAL.values()).drop(columns=['dow']).to_csv(f'{OUT}/calendar_features.csv', index=False)

# ---------------------------------------------------------------- names / areas
MF = ['Muhammad', 'Ahmed', 'Ali', 'Hassan', 'Hussain', 'Usman', 'Bilal', 'Imran', 'Faisal', 'Kamran', 'Asad', 'Saad', 'Zain', 'Hamza', 'Fahad', 'Omar', 'Rizwan', 'Shahid', 'Tariq', 'Naveed', 'Adnan', 'Junaid', 'Danish', 'Sohail', 'Waqas', 'Arslan', 'Haris', 'Talha', 'Yasir', 'Zeeshan', 'Salman', 'Noman', 'Irfan', 'Rashid', 'Waseem', 'Farhan', 'Owais', 'Shahzaib', 'Daniyal', 'Abdullah', 'Mustafa', 'Ibrahim', 'Sarmad', 'Moiz', 'Huzaifa', 'Ammar']
FF = ['Ayesha', 'Fatima', 'Zainab', 'Maryam', 'Hira', 'Sana', 'Nimra', 'Iqra', 'Amna', 'Khadija', 'Mehwish', 'Rabia', 'Saima', 'Bushra', 'Sadia', 'Anum', 'Laiba', 'Areeba', 'Hina', 'Farah', 'Nida', 'Mahnoor', 'Sidra', 'Komal', 'Rida', 'Alina', 'Mariam', 'Samina', 'Uzma', 'Tahira']
SN = ['Khan', 'Ahmed', 'Ali', 'Hussain', 'Siddiqui', 'Qureshi', 'Memon', 'Baloch', 'Ansari', 'Malik', 'Chaudhry', 'Rizvi', 'Syed', 'Raza', 'Butt', 'Farooqui', 'Shaikh', 'Abbasi', 'Soomro', 'Mirza', 'Pathan', 'Jatoi', 'Lashari', 'Zaidi', 'Hashmi', 'Rajput', 'Bhatti', 'Kazmi', 'Naqvi', 'Usmani', 'Agha', 'Mughal', 'Jamali', 'Khoso', 'Panhwar', 'Gill', 'Niazi', 'Yousufzai', 'Awan', 'Ghori']
AREAS = {'Gulshan-e-Iqbal': 5, 'Gulistan-e-Jauhar': 7, 'North Nazimabad': 10, 'Nazimabad': 11, 'Federal B Area': 9, 'Liaquatabad': 12,
         'Korangi': 20, 'Landhi': 24, 'Malir': 18, 'Saddar': 16, 'Clifton': 22, 'DHA': 24, 'Lyari': 18, 'Orangi Town': 20,
         'Surjani Town': 22, 'Scheme 33': 12, 'Gadap Town': 30, 'Bahria Town Karachi': 35, 'Shah Faisal Colony': 15,
         'Baldia Town': 23, 'Kemari': 26, 'Johar Mor': 7, 'North Karachi': 14, 'New Karachi': 15}
OTHER_CITIES = {'Hyderabad': 150, 'Thatta': 100, 'Jamshoro': 140, 'Sukkur': 450, 'Lahore': 1200, 'Islamabad': 1400, 'Quetta': 690}

def mkname(sex):
    f = random.choice(MF if sex == 'M' else FF)
    if sex == 'M' and f != 'Muhammad' and random.random() < 0.15: f = 'Muhammad ' + f
    return f + ' ' + random.choice(SN)
def mkphone():
    return f"03{random.choice([0,1,2,3,4])}{random.randint(0,9)}-000{random.randint(0,9999):04d}"   # deliberately non-allocatable
def mkcnic(city_code):
    return f"{city_code}-*******-{random.randint(1,9)}"

donors = []
def new_donor(reg, source, seeded=False):
    sex = 'M' if random.random() < (0.80 if source == 'Camp' else 0.91) else 'F'
    typ = ('Camp / Institutional' if source == 'Camp' else random.choices(['Replacement (family/friend)', 'Voluntary'], [0.62, 0.38])[0])
    if seeded: typ = random.choices(['Replacement (family/friend)', 'Voluntary', 'Camp / Institutional'], [0.55, 0.30, 0.15])[0]
    age = int(np.clip(rng.normal(29, 8), 18, 58))
    local = random.random() < 0.93
    if local:
        area = random.choice(list(AREAS)); city = 'Karachi'; dist = max(1, round(random.gauss(AREAS[area], 3), 1)); cc = '42201'
    else:
        city = random.choice(list(OTHER_CITIES)); area = 'Other'; dist = float(OTHER_CITIES[city]); cc = '41301'
    dn = dict(id=f'D-{len(donors)+1:06d}', name=mkname(sex), sex=sex, group=random.choices(GROUPS, GW)[0],
              birth_year=reg.year - age, weight=float(np.clip(rng.normal(72, 12) if sex == 'M' else rng.normal(60, 9), 45, 130)),
              base_hb=float(np.clip(rng.normal(14.4, 1.1) if sex == 'M' else rng.normal(13.2, 0.9), 10.5, 18)),
              type=typ, area=area, city=city, dist=dist, lang=random.choices(['Urdu', 'Roman Urdu', 'English', 'Sindhi'], [52, 26, 14, 8])[0],
              c_sms=int(random.random() < (0.55 if typ.startswith('Repl') else 0.88)),
              c_wa=int(random.random() < (0.45 if typ.startswith('Repl') else 0.72)),
              reg=reg, last=None, n_acc=0, n_def=0, prior=0, perm_def=False, perm_def_date=None, opt_out=False, opt_out_date=None,
              phone=mkphone(), cnic=mkcnic(cc), dates=[])
    donors.append(dn); return dn

for _ in range(4000):                       # donors already in the registry before the dataset window
    reg = D(2015, 1, 1) + dt.timedelta(random.randint(0, 2300))
    dn = new_donor(reg, 'Walk-in', seeded=True)
    dn['prior'] = random.randint(1, 8)
    dn['last'] = D(2021, 3, 1) + dt.timedelta(random.randint(0, 200)); dn['dates'].append(dn['last'].toordinal())

# ---------------------------------------------------------------- simulation state
stock = {(g, c): deque() for g in GROUPS for c in COMPS}
units, donations_rows, req_rows, snap_rows, waste_snap = [], [], [], [], []
seq = dict(don=0, unit=0, req=0)
CAMPS = ['University Blood Drive - Karachi', 'Corporate CSR Camp - Korangi Industrial Area', 'Masjid Community Camp', 'Jamia Camp - Gulshan',
         'Rotary Club Camp', 'Ramadan Charity Camp', 'Thalassemia Awareness Camp', 'Police / Rangers Welfare Camp']
DON_W = [1.0, 1.0, 1.0, 1.0, 0.7, 0.9, 0.8]
REM_TTI = ['HBsAg reactive', 'Anti-HCV reactive', 'HIV reactive', 'Syphilis reactive', 'Malaria parasite positive']
DEPT = {
 'PRBC': [('Thalassemia Centre', .20, ['Beta-thalassaemia major'], (2, 25), 'any'),
          ('Emergency / Trauma', .17, ['Road traffic accident', 'Firearm injury', 'Polytrauma', 'Upper GI bleed'], (15, 60), 'M70'),
          ('Gynae & Obstetrics', .20, ['Postpartum haemorrhage', 'Severe anaemia in pregnancy', 'Antepartum haemorrhage', 'Caesarean section'], (18, 42), 'F'),
          ('General Surgery', .14, ['Elective surgery', 'Upper GI bleed', 'Colorectal surgery'], (20, 75), 'any'),
          ('Medicine', .15, ['Severe iron-deficiency anaemia', 'Chronic kidney disease', 'Liver cirrhosis', 'Dengue haemorrhagic fever'], (20, 80), 'any'),
          ('Oncology / Haematology', .08, ['Acute leukaemia', 'Aplastic anaemia', 'Chemotherapy-related anaemia'], (5, 70), 'any'),
          ('Paediatrics', .06, ['Neonatal anaemia', 'Malaria-related anaemia', 'Severe malnutrition anaemia'], (0, 12), 'any')],
 'PLT': [('Medicine', .38, ['Dengue fever with thrombocytopenia', 'Immune thrombocytopenia (ITP)'], (12, 70), 'any'),
         ('Oncology / Haematology', .25, ['Acute leukaemia', 'Chemotherapy-induced thrombocytopenia', 'Aplastic anaemia'], (5, 70), 'any'),
         ('Paediatrics', .08, ['Dengue fever with thrombocytopenia', 'Neonatal thrombocytopenia'], (0, 12), 'any'),
         ('Cardiac Surgery', .07, ['CABG / bypass surgery'], (35, 75), 'M70'),
         ('Emergency / Trauma', .09, ['Polytrauma', 'Massive transfusion'], (15, 60), 'M70'),
         ('Gynae & Obstetrics', .06, ['HELLP syndrome', 'Postpartum haemorrhage'], (18, 42), 'F'),
         ('General Surgery', .07, ['Major surgery with coagulopathy'], (20, 75), 'any')],
 'FFP': [('General Surgery', .25, ['Major surgery with coagulopathy', 'Obstructive jaundice'], (20, 75), 'any'),
         ('Medicine', .20, ['Liver cirrhosis with coagulopathy', 'Warfarin reversal', 'DIC'], (25, 80), 'any'),
         ('Emergency / Trauma', .25, ['Polytrauma', 'Massive transfusion'], (15, 60), 'M70'),
         ('Gynae & Obstetrics', .20, ['Postpartum haemorrhage', 'Abruptio placentae'], (18, 42), 'F'),
         ('Cardiac Surgery', .10, ['CABG / bypass surgery'], (35, 75), 'M70')]}
PRBC_COMPAT = {'A+': ['A+', 'A-', 'O+', 'O-'], 'A-': ['A-', 'O-'], 'B+': ['B+', 'B-', 'O+', 'O-'], 'B-': ['B-', 'O-'],
               'AB+': ['AB+', 'AB-', 'A+', 'A-', 'B+', 'B-', 'O+', 'O-'], 'AB-': ['AB-', 'A-', 'B-', 'O-'], 'O+': ['O+', 'O-'], 'O-': ['O-']}
FFP_ABO = {'O': ['O', 'A', 'B', 'AB'], 'A': ['A', 'AB'], 'B': ['B', 'AB'], 'AB': ['AB']}
BASE = {'PRBC': 17.4, 'PLT': 4.2, 'FFP': 3.4}
UPR = {'PRBC': ([1, 2, 3, 4], [.4, .3, .2, .1]), 'PLT': ([1, 2, 3], [.5, .3, .2]), 'FFP': ([1, 2, 3, 4], [.35, .3, .2, .15])}
HOUR_R = np.array([1, 1, 1, 1, 1, 1, 2, 4, 7, 9, 9, 9, 8, 7, 8, 8, 7, 6, 5, 4, 3, 2, 2, 1], float); HOUR_R /= HOUR_R.sum()
HOUR_E = np.array([3, 3, 3, 2, 2, 2, 3, 4, 5, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 5, 4, 3], float); HOUR_E /= HOUR_E.sum()

def fallback(g, c, urg):
    if urg == 'Routine' and random.random() > (0.85 if c == 'PLT' else 0.35): return []
    if c == 'PRBC':
        others = [x for x in PRBC_COMPAT[g] if x != g]
        pos = [x for x in others if x.endswith('+')]; neg = [x for x in others if x.endswith('-')]
        if g.endswith('+'): return pos if urg != 'Emergency' else pos + neg
        return neg
    if c == 'PLT':
        sameRh = [x for x in GROUPS if x != g and x[-1] == g[-1]]
        return sameRh if urg != 'Emergency' else sameRh + [x for x in GROUPS if x[-1] != g[-1]]
    abo = g.rstrip('+-'); out = []
    for a in FFP_ABO[abo]:
        for rh in ('+', '-'):
            if a + rh != g: out.append(a + rh)
    return out if urg != 'Routine' else [x for x in out if x.rstrip('+-') == abo]

def pick_dept(c, urg, dengue):
    lst = DEPT[c]; w = []
    for dep, wt, *_ in lst:
        if urg == 'Emergency':
            wt = wt * 3 if dep == 'Emergency / Trauma' else (0 if dep == 'Thalassemia Centre' else wt * 1.3 if dep.startswith('Gynae') else wt * .5)
        if c == 'PLT' and dep == 'Medicine': wt *= dengue
        w.append(wt)
    return random.choices(lst, w)[0]

def pick_donor_return(d):
    for _ in range(12):
        dn = donors[random.randrange(len(donors))]
        if dn['perm_def'] or dn['last'] is None: continue
        if d.year - dn['birth_year'] > 60: continue
        need = 90 if dn['sex'] == 'M' else 120
        if (d - dn['last']).days < need: continue
        w = {'Voluntary': 1.0, 'Camp / Institutional': 0.6}.get(dn['type'], 0.22)
        if random.random() < w: return dn
    return None

def do_visit(dn, d, source, camp=''):
    seq['don'] += 1; did = f"DN-{seq['don']:07d}"
    gap = None if dn['last'] is None else (d - dn['last']).days
    hb = dn['base_hb'] + rng.normal(0, 0.55)
    if gap is not None and gap < 150: hb -= 0.12 * (150 - gap) / 30
    hb = round(float(np.clip(hb, 8, 19)), 1)
    wt = round(dn['weight'] + rng.normal(0, 0.8), 1)
    sy = int(rng.normal(120, 13)); di = int(rng.normal(78, 9)); pu = int(rng.normal(76, 9)); tf = round(float(rng.normal(98.2, 0.4)), 1)
    r = random.random(); reason = ''
    if hb < 12.5: reason = 'Low haemoglobin'
    elif wt < 50: reason = 'Underweight (<50 kg)'
    elif sy >= 160 or di >= 100: reason = 'High blood pressure'
    elif sy < 90: reason = 'Low blood pressure'
    elif tf >= 99.5: reason = 'Fever'
    elif r < .012: reason = 'Recent illness / flu'
    elif r < .018: reason = 'Recent antibiotic / medication'
    elif r < .0205: reason = 'Recent dental procedure / surgery'
    elif r < .0225: reason = 'Tattoo / piercing in last 6 months'
    elif r < .0235: reason = 'Recent travel to malaria-endemic area'
    tti = 'Not tested'; accepted = reason == ''
    if accepted:
        tti = 'Non-reactive'
        if random.random() < 0.017: tti = random.choices(REM_TTI, [.35, .45, .03, .10, .07])[0]
    vol = random.choices([450, 350], [.7, .3])[0] if accepted else 0
    donations_rows.append(dict(donation_id=did, donor_id=dn['id'], donation_date=d, donation_time=f"{int(rng.choice(range(9,20)))}:{random.choice(['00','15','30','45'])}",
        donation_source=source, camp_name=camp, hb_g_dl=hb, weight_kg=wt, bp_systolic=sy, bp_diastolic=di, pulse_bpm=pu, temp_f=tf,
        days_since_last_donation=gap if gap is not None else '', outcome='Accepted' if accepted else 'Deferred', deferral_reason=reason,
        bag_volume_ml=vol or '', tti_screening=tti))
    if not accepted:
        dn['n_def'] += 1; return
    dn['n_acc'] += 1; dn['last'] = d; dn['dates'].append(d.toordinal())
    tti_bad = tti != 'Non-reactive'
    if tti_bad: dn['perm_def'] = True; dn['perm_def_date'] = d
    for c, p in (('PRBC', .97), ('PLT', .34), ('FFP', .24)):
        if random.random() > p: continue
        seq['unit'] += 1
        u = dict(unit_id=f"BB01-{c}-{seq['unit']:07d}", donation_id=did, donor_id=dn['id'], blood_group=dn['group'], component=c,
                 volume_ml=random.randint(*COMP_VOL[c]), collection_date=d, expiry_date=d + dt.timedelta(SHELF[c]),
                 storage_condition=STORAGE[c], status='In Stock', status_date=None, request_id='', issue_date=None)
        if tti_bad: u['status'] = 'Discarded - TTI reactive'; u['status_date'] = d + dt.timedelta(1)
        elif random.random() < 0.007: u['status'] = 'Discarded - damaged/lipaemic/leak'; u['status_date'] = d + dt.timedelta(1)
        else: stock[(dn['group'], c)].append(u)
        units.append(u)

# ---------------------------------------------------------------- daily loop
d = SIM_START
while d <= END:
    cf = CAL[d]
    # expiry
    for key, dq in stock.items():
        while dq and dq[0]['expiry_date'] < d:
            u = dq.popleft(); u['status'] = 'Expired'; u['status_date'] = d
    # donations
    f = DON_W[d.weekday()] * (0.75 if cf['is_ramadan'] else 1) * (0.35 if cf['is_eid_holiday'] else 1) * (0.5 if cf['is_ashura'] else 1) \
        * (0.6 if cf['is_public_holiday'] else 1) * (0.92 if d.month in (6, 7) else 1) * (1.1 if d.month in (11, 12, 1, 2) else 1)
    nvis = rng.poisson(21 * f)
    for _ in range(nvis):
        dn = pick_donor_return(d) if random.random() < 0.40 else None
        if dn is None:
            dn = new_donor(d, 'Walk-in'); src = dn['type'].split(' ')[0]
            src = 'Replacement' if src == 'Replacement' else 'Voluntary'
        else: src = 'Voluntary' if dn['type'] == 'Voluntary' else ('Replacement' if dn['type'].startswith('Repl') else 'Camp')
        do_visit(dn, d, src)
    if random.random() < 0.025 and d.weekday() < 6:
        camp = random.choice(CAMPS)
        for _ in range(rng.poisson(32)):
            dn = pick_donor_return(d) if random.random() < 0.25 else None
            if dn is None: dn = new_donor(d, 'Camp')
            do_visit(dn, d, 'Camp', camp)
    collected_today = defaultdict(int)
    for u in units[-400:]:
        pass
    # requests
    dowf = [1.05, 1.05, 1.05, 1.0, .8, .85, .75][d.weekday()]
    demf = dowf * (0.95 if cf['is_ramadan'] else 1) * (0.7 if cf['is_eid_holiday'] else 1) * (0.8 if cf['is_public_holiday'] else 1)
    efrac = 0.17 * (1.35 if cf['is_eid_holiday'] else 1)
    today_req = []
    for c in COMPS:
        mult = demf * (cf['dengue_index'] if c == 'PLT' else 1)
        for gi, g in enumerate(GROUPS):
            lam = BASE[c] * DW[gi] * mult
            mean_u = float(np.dot(*UPR[c]))
            for _ in range(rng.poisson(lam / mean_u)):
                urg = random.choices(['Emergency', 'Urgent', 'Routine'], [efrac, .25, 1 - efrac - .25])[0]
                dep, _, diags, (a0, a1), sx = pick_dept(c, urg, cf['dengue_index'])
                sex = 'F' if sx == 'F' else ('M' if (random.random() < (.7 if sx == 'M70' else .55)) else 'F')
                hr = int(rng.choice(24, p=HOUR_E if urg == 'Emergency' else HOUR_R))
                seq['req'] += 1
                today_req.append(dict(request_id=f"REQ-{seq['req']:07d}", request_datetime=dt.datetime.combine(d, dt.time(hr, random.randint(0, 59))),
                    patient_mrn=f"MRN-{random.randint(100000,999999)}", patient_age=random.randint(a0, a1), patient_sex=sex, department=dep,
                    diagnosis=random.choice(diags), blood_group=g, component=c, units_requested=int(random.choices(*UPR[c])[0]),
                    urgency=urg, requester_type=random.choices(['In-house ward', 'External hospital / clinic'], [.72, .28])[0]))
    today_req.sort(key=lambda r: r['request_datetime'])
    iss = defaultdict(int); reqd = defaultdict(int); unf = defaultdict(int); emg = defaultdict(int)
    for r in today_req:
        g, c = r['blood_group'], r['component']; need = r['units_requested']; got = 0
        for gg in [g] + fallback(g, c, r['urgency']):
            dq = stock[(gg, c)]
            while dq and got < need:
                u = dq.popleft(); u['status'] = 'Issued'; u['status_date'] = d; u['issue_date'] = d; u['request_id'] = r['request_id']
                got += 1; iss[(g, c)] += 1
            if got >= need: break
        r['units_issued'] = got
        r['fulfilment_status'] = 'Fulfilled' if got == need else ('Partial' if got else 'Unfulfilled')
        r['replacement_donors_requested'] = need - got
        reqd[(g, c)] += need; unf[(g, c)] += need - got
        if r['urgency'] == 'Emergency': emg[(g, c)] += need
        req_rows.append(r)
    # snapshots
    for (g, c), dq in stock.items():
        exp3 = exp7 = 0
        for pos, u in enumerate(dq):
            rem = (u['expiry_date'] - d).days
            if c != 'FFP':
                if rem <= 3: exp3 += 1
                if rem <= 7: exp7 += 1
            if (c == 'PRBC' and rem == 7) or (c == 'PLT' and rem == 2):
                waste_snap.append(dict(unit_id=u['unit_id'], snapshot_date=d, blood_group=g, component=c, days_to_expiry=rem,
                                       queue_position=pos, stock_same_group_component=len(dq), _u=u))
        snap_rows.append(dict(date=d, blood_group=g, component=c, stock_usable=len(dq), expiring_3d=exp3, expiring_7d=exp7,
                              requested_today=reqd[(g, c)], issued_today=iss[(g, c)], unfilled_today=unf[(g, c)],
                              emergency_requested_today=emg[(g, c)]))
    d += dt.timedelta(1)

# ---------------------------------------------------------------- outreach campaigns (needs unfilled info + donors)
snap = pd.DataFrame(snap_rows)
collected = defaultdict(int)
for u in units:
    collected[(u['collection_date'], u['blood_group'], u['component'])] += 1
snap['collected_today'] = [collected.get((r.date, r.blood_group, r.component), 0) for r in snap.itertuples()]
pairs = snap[(snap.component == 'PRBC') & (snap.unfilled_today > 0)][['date', 'blood_group', 'unfilled_today']].values.tolist()
random.shuffle(pairs)
camps = [(p[0], p[1], 'Shortage', p[2]) for p in pairs[:int(min(len(pairs), 650))]]
alld = [SIM_START + dt.timedelta(i) for i in range(60, (END - SIM_START).days)]
for _ in range(350): camps.append((random.choice(alld), random.choices(GROUPS, [1] * 8)[0], 'Pre-emptive', random.randint(2, 6)))
camps.sort(key=lambda x: x[0])
by_group = defaultdict(list)
for dn in donors: by_group[dn['group']].append(dn)
managers = ['U-002', 'U-003', 'U-004']
TPL = {'Urdu': 'T01', 'Roman Urdu': 'T02', 'English': 'T03'}
outreach = []; sent_cnt = defaultdict(int); acc_cnt = defaultdict(int); oid = 0
INTERCEPT = -1.55
for cd, g, kind, units_need in camps:
    pool = []
    for gg in PRBC_COMPAT[g]: pool += random.sample(by_group[gg], min(40, len(by_group[gg])))
    elig = []
    for dn in pool:
        if dn['reg'] > cd or dn['opt_out'] or (dn['perm_def'] and dn['perm_def_date'] <= cd): continue
        i = bisect.bisect_right(dn['dates'], cd.toordinal()) - 1
        if i < 0: continue
        gap = cd.toordinal() - dn['dates'][i]
        if gap < (90 if dn['sex'] == 'M' else 120): continue
        if d.year - dn['birth_year'] > 60: continue
        if not (dn['c_sms'] or dn['c_wa']): continue
        elig.append((dn, gap, i + 1))
    elig.sort(key=lambda x: (x[0]['group'] != g, random.random()))
    urg = 'Emergency' if kind == 'Shortage' and random.random() < .6 else 'Urgent'
    approver = random.choice(managers)
    for dn, gap, n_dates in elig[:random.randint(8, 18)]:
        oid += 1
        ch = 'WhatsApp' if (dn['c_wa'] and (not dn['c_sms'] or random.random() < .55)) else 'SMS'
        hr = random.randint(7, 22) if urg == 'Urgent' else random.randint(0, 23)
        lang = dn['lang'] if dn['lang'] != 'Sindhi' else 'Urdu'
        if random.random() < .12: lang = 'English'
        match = int(lang == dn['lang'])
        age = cd.year - dn['birth_year']; nacc_total = dn['prior'] + n_dates - 1
        ramz = cd in RAMADAN
        lg = (INTERCEPT + .5 * (dn['type'] == 'Voluntary') - .2 * dn['type'].startswith('Repl') + .38 * math.log1p(nacc_total)
              - .035 * min(dn['dist'], 60) - .012 * max(0, age - 45) + (.5 if 100 <= gap <= 365 else (-.6 if gap > 730 else 0))
              + (.4 if urg == 'Emergency' else 0) + (-.8 if (hr < 7 or hr >= 22) else 0) + (.3 if ch == 'WhatsApp' else 0) + .35 * match
              + .25 * min(acc_cnt[dn['id']], 3) - .15 * min(sent_cnt[dn['id']] - acc_cnt[dn['id']], 4)
              + ((-.3 if 8 <= hr <= 16 else .1) if ramz else 0) + rng.normal(0, .4))
        p = 1 / (1 + math.exp(-lg))
        delivered = random.random() < (.93 if ch == 'SMS' else .91)
        resp = 'No reply'; rmin = ''; arrived = 0; optout = 0
        if delivered:
            if random.random() < p: resp = 'Accepted'
            elif random.random() < .22: resp = 'Declined'
            if resp != 'Accepted' and random.random() < .012: resp = 'Opt-out (STOP)'; optout = 1
            if resp in ('Accepted', 'Declined'): rmin = int(np.clip(rng.lognormal(3.0, 1.0), 1, 1400))
            if resp == 'Accepted': arrived = int(random.random() < .68)
        sent_cnt[dn['id']] += 1
        if resp == 'Accepted': acc_cnt[dn['id']] += 1
        if optout: dn['opt_out'] = True; dn['opt_out_date'] = cd
        outreach.append(dict(outreach_id=f"OUT-{oid:06d}", campaign_date=cd, campaign_type=kind, requested_group=g, urgency=urg,
            units_needed=int(units_need), donor_id=dn['id'], donor_group=dn['group'], channel=ch,
            template_id=TPL[lang] if lang in TPL else 'T01', message_language=lang, donor_pref_language=dn['lang'], language_match=match,
            sent_hour=hr, approved_by=approver, consent_valid=1, delivered=int(delivered), response=resp,
            response_time_min=rmin, donated_within_24h=arrived, opt_out_flag=optout,
            donor_age=age, donor_sex=dn['sex'], days_since_last_donation=gap, lifetime_donations=nacc_total,
            distance_km=dn['dist'], donor_type=dn['type'], prev_outreach_count=sent_cnt[dn['id']] - 1,
            prev_acceptances=acc_cnt[dn['id']] - (1 if resp == 'Accepted' else 0), is_ramadan=int(ramz)))
outr = pd.DataFrame(outreach)
outr.to_csv(f'{OUT}/outreach_log.csv', index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- exports: donors / donations / units / requests
don_df = pd.DataFrame(donations_rows)
accepted_n = don_df[don_df.outcome == 'Accepted'].groupby('donor_id').size()
deferred_n = don_df[don_df.outcome == 'Deferred'].groupby('donor_id').size()
rows = []
for dn in donors:
    rows.append(dict(donor_id=dn['id'], full_name=dn['name'], sex=dn['sex'], date_of_birth_year=dn['birth_year'], blood_group=dn['group'],
        weight_kg=round(dn['weight'], 1), donor_type=dn['type'], city=dn['city'], area=dn['area'], distance_to_blood_bank_km=dn['dist'],
        phone_masked_mock=dn['phone'], cnic_masked=dn['cnic'], registration_date=dn['reg'], preferred_language=dn['lang'],
        consent_sms=dn['c_sms'], consent_whatsapp=dn['c_wa'], opted_out=int(dn['opt_out']), opt_out_date=dn['opt_out_date'] or '',
        permanently_deferred_tti=int(dn['perm_def']), donations_before_dataset=dn['prior'],
        accepted_donations_in_dataset=int(accepted_n.get(dn['id'], 0)), deferrals_in_dataset=int(deferred_n.get(dn['id'], 0)),
        last_donation_date=dn['last'] or ''))
pd.DataFrame(rows).to_csv(f'{OUT}/donors.csv', index=False, encoding='utf-8-sig')
don_df.to_csv(f'{OUT}/donations.csv', index=False)

u_df = pd.DataFrame(units)
u_df['days_to_use'] = [(r.issue_date - r.collection_date).days if r.issue_date else '' for r in u_df.itertuples()]
u_df.drop(columns=[]).to_csv(f'{OUT}/blood_units.csv', index=False)
r_df = pd.DataFrame(req_rows)
r_df.to_csv(f'{OUT}/blood_requests.csv', index=False)

# daily demand (full grid)
grid = snap[['date', 'blood_group', 'component', 'requested_today', 'issued_today', 'unfilled_today', 'emergency_requested_today', 'collected_today']].copy()
nreq = r_df.assign(date=pd.to_datetime(r_df.request_datetime).dt.date).groupby(['date', 'blood_group', 'component']).size().rename('num_requests').reset_index()
grid = grid.merge(nreq, how='left', on=['date', 'blood_group', 'component']).fillna({'num_requests': 0})
grid.columns = ['date', 'blood_group', 'component', 'units_requested', 'units_issued', 'units_unfilled', 'emergency_units_requested', 'units_collected_prepared', 'num_requests']
grid['num_requests'] = grid.num_requests.astype(int)
cal_df = pd.DataFrame(CAL.values())[['date', 'day_of_week', 'is_ramadan', 'is_eid_holiday', 'is_ashura', 'is_public_holiday', 'dengue_index', 'avg_temp_c']]
grid.merge(cal_df, on='date').to_csv(f'{OUT}/daily_demand_by_group.csv', index=False)

# ---------------------------------------------------------------- ML tables (Modules 4, 5)
snap = snap.sort_values(['blood_group', 'component', 'date']).reset_index(drop=True)
gk = snap.groupby(['blood_group', 'component'])
snap['demand_last7'] = gk['requested_today'].transform(lambda s: s.rolling(7, min_periods=1).sum())
snap['demand_mean28'] = gk['requested_today'].transform(lambda s: s.rolling(28, min_periods=1).mean()).round(3)
snap['forecast_demand_next7_naive'] = (snap.demand_mean28 * 7).round(1)
snap['emergency_units_last7'] = gk['emergency_requested_today'].transform(lambda s: s.rolling(7, min_periods=1).sum())
snap['collected_last7'] = gk['collected_today'].transform(lambda s: s.rolling(7, min_periods=1).sum())
snap['days_of_cover'] = (snap.stock_usable / snap.demand_mean28.clip(lower=0.05)).round(2)
fut = sum(gk['unfilled_today'].shift(-k) for k in range(1, 8))
snap['unfilled_units_next7d'] = fut
snap['shortage_next7d'] = (fut > 0).astype('float').where(fut.notna())
# donor response rate (last 30 days, by requested group) from outreach
oc = outr.assign(acc=(outr.response == 'Accepted').astype(int)).groupby(['campaign_date', 'requested_group']).agg(sent=('acc', 'size'), acc=('acc', 'sum')).reset_index()
allres = []
for g in GROUPS:
    s = oc[oc.requested_group == g].set_index('campaign_date')[['sent', 'acc']]
    s.index = pd.to_datetime(s.index)
    ix = pd.date_range(SIM_START, END); s = s.reindex(ix, fill_value=0)
    roll = s.rolling(30, min_periods=1).sum(); rate = (roll.acc / roll.sent.replace(0, np.nan)).fillna(outr.response.eq('Accepted').mean())
    allres.append(pd.DataFrame({'date': ix.date, 'blood_group': g, 'donor_response_rate_30d': rate.round(3).values}))
snap = snap.merge(pd.concat(allres), on=['date', 'blood_group'], how='left')
snap = snap.merge(cal_df[['date', 'is_ramadan', 'is_eid_holiday', 'dengue_index']], on='date')
snap['day_of_week'] = pd.to_datetime(snap.date).dt.dayofweek
snap_out = snap[snap.shortage_next7d.notna()].copy(); snap_out['shortage_next7d'] = snap_out.shortage_next7d.astype(int)
snap_out.to_csv(f'{OUT}/ml_shortage_dataset.csv', index=False)
snap.drop(columns=['unfilled_units_next7d', 'shortage_next7d']).to_csv(f'{OUT}/daily_inventory_snapshot.csv', index=False)

w = pd.DataFrame(waste_snap)
w['final_status'] = [x['status'] for x in w['_u']]
w['expired_before_use'] = (w.final_status == 'Expired').astype(int)
w = w[w.final_status.isin(['Expired', 'Issued'])].drop(columns=['_u', 'final_status'])
w = w.merge(snap[['date', 'blood_group', 'component', 'demand_last7', 'demand_mean28', 'forecast_demand_next7_naive', 'emergency_units_last7', 'days_of_cover', 'is_ramadan', 'dengue_index', 'day_of_week']]
            .rename(columns={'date': 'snapshot_date'}), on=['snapshot_date', 'blood_group', 'component'])
w.to_csv(f'{OUT}/ml_wastage_dataset.csv', index=False)

# thresholds (editable) from observed demand
avg = grid.groupby(['blood_group', 'component']).units_requested.mean()
th = [dict(blood_group=g, component=c, avg_daily_demand=round(avg[(g, c)], 2), min_stock_level=max(2, math.ceil(avg[(g, c)] * 2)),
           reorder_level=max(4, math.ceil(avg[(g, c)] * 4)), critical_level=max(1, math.ceil(avg[(g, c)] * 1))) for g in GROUPS for c in COMPS]
pd.DataFrame(th).to_csv(f'{OUT}/inventory_thresholds.csv', index=False)

print('donors', len(donors), 'donations', len(don_df), 'units', len(u_df), 'requests', len(r_df), 'outreach', len(outr))
print(u_df.groupby(['component', 'status']).size().unstack(fill_value=0))
print('shortage prevalence', snap_out.shortage_next7d.mean(), snap_out.groupby('blood_group').shortage_next7d.mean().round(3).to_dict())
print('waste label', w.groupby('component').expired_before_use.agg(['mean', 'size']))
print('req fulfil', r_df.groupby('component').fulfilment_status.value_counts(normalize=True).round(3))
print('outreach', outr.response.value_counts(normalize=True).round(3).to_dict(), 'arrived', outr.donated_within_24h.mean())
print('deferral rate', (don_df.outcome == 'Deferred').mean(), don_df.deferral_reason.value_counts().head(5).to_dict())
