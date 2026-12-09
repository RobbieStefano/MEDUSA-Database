"""Generate mock data for the MEDUSA clinic database project.

All people, companies, addresses and identifiers are fictional.
Output: a pickle of {table_name: list_of_row_dicts} consumed by build_xlsx.py.
"""
import random, pickle, sys
from datetime import date, datetime, timedelta, time

random.seed(2026)
TODAY = date(2026, 11, 16)
YEAR_START = date(2026, 1, 5)
YEAR_END = date(2026, 12, 31)

T = {}  # table name -> list of dicts

FIRST_F = ["Olivia","Emma","Ava","Sophia","Isabella","Mia","Amelia","Harper","Evelyn","Abigail","Emily","Ella",
           "Elizabeth","Camila","Luna","Sofia","Avery","Mila","Aria","Scarlett","Penelope","Layla","Chloe","Victoria",
           "Madison","Eleanor","Grace","Nora","Riley","Zoey","Hannah","Hazel","Lily","Ellie","Violet","Lillian","Zoe",
           "Stella","Aurora","Natalie","Emilia","Everly","Leah","Aubrey","Willow","Addison","Lucy","Audrey","Bella",
           "Nova","Brooklyn","Paisley","Savannah","Claire","Skylar","Isla","Genesis","Naomi","Elena","Caroline",
           "Maria","Fatima","Aisha","Mariam","Leila","Yasmin","Rosa","Carmen","Diane","Patricia","Linda","Barbara",
           "Susan","Margaret","Dorothy","Karen","Nancy","Betty","Sandra","Donna","Carol","Ruth","Sharon","Janet"]
FIRST_M = ["Liam","Noah","Oliver","Elijah","James","William","Benjamin","Lucas","Henry","Theodore","Jack","Levi",
           "Alexander","Jackson","Mateo","Daniel","Michael","Mason","Sebastian","Ethan","Logan","Owen","Samuel",
           "Jacob","Asher","Aiden","John","Joseph","Wyatt","David","Leo","Luke","Julian","Hudson","Grayson",
           "Matthew","Ezra","Gabriel","Carter","Isaac","Jayden","Luca","Anthony","Dylan","Lincoln","Thomas",
           "Maverick","Elias","Josiah","Charles","Caleb","Christopher","Ezekiel","Miles","Jaxon","Isaiah","Andrew",
           "Joshua","Nathan","Nolan","Omar","Ahmed","Yusuf","Khalid","Carlos","Jose","Luis","Robert","Richard",
           "Gary","Kenneth","Ronald","Donald","Steven","Paul","Mark","George","Edward","Frank","Raymond","Dennis"]
LAST = ["Smith","Johnson","Williams","Brown","Jones","Garcia","Miller","Davis","Rodriguez","Martinez","Hernandez",
        "Lopez","Gonzalez","Wilson","Anderson","Thomas","Taylor","Moore","Jackson","Martin","Lee","Perez","Thompson",
        "White","Harris","Sanchez","Clark","Ramirez","Lewis","Robinson","Walker","Young","Allen","King","Wright",
        "Scott","Torres","Nguyen","Hill","Flores","Green","Adams","Nelson","Baker","Hall","Rivera","Campbell",
        "Mitchell","Carter","Roberts","Gomez","Phillips","Evans","Turner","Diaz","Parker","Cruz","Edwards","Collins",
        "Reyes","Stewart","Morris","Morales","Murphy","Cook","Rogers","Gutierrez","Ortiz","Morgan","Cooper",
        "Peterson","Bailey","Reed","Kelly","Howard","Ramos","Kim","Cox","Ward","Richardson","Watson","Brooks",
        "Chavez","Wood","James","Bennett","Gray","Mendoza","Ruiz","Hughes","Price","Alvarez","Castillo","Sanders",
        "Patel","Myers","Long","Ross","Foster","Haddad","Nasser","Saleh","Kowalski","Novak","O'Brien","Sullivan"]
STREETS = ["Maple","Oak","Cedar","Pine","Elm","Walnut","Birch","Willow","Chestnut","Hickory","Sycamore","Spruce",
           "Lakeview","Riverside","Hillcrest","Meadow","Sunset","Harbor","Orchard","Highland","Ridge","Brookside",
           "Prospect","Franklin","Lincoln","Washington","Jefferson","Madison","Monroe","Jackson","Park","Church"]
SUFFIX = ["St","Ave","Rd","Dr","Ln","Ct","Blvd","Way","Pl"]
CITIES = [("Riverbend","44812",0.40),("Oakmont","44815",0.22),("North Riverbend","44813",0.14),
          ("Cedar Falls","44818",0.12),("Millbrook","44820",0.12)]
STATE = "OH"

def rphone():
    return f"(330) 555-01{random.randint(0,99):02d}"

def raddr():
    return f"{random.randint(100,9899)} {random.choice(STREETS)} {random.choice(SUFFIX)}"

def rcity():
    r = random.random(); acc = 0
    for c, z, p in CITIES:
        acc += p
        if r <= acc:
            return c, z
    return CITIES[0][0], CITIES[0][1]

def wchoice(pairs):
    items, weights = zip(*pairs)
    return random.choices(items, weights=weights, k=1)[0]

def age_on(dob, d):
    return d.year - dob.year - ((d.month, d.day) < (dob.month, dob.day))

def money(x):
    return round(x + 1e-9, 2)

# ---------------------------------------------------------------- LOCATION
T["LOCATION"] = [
    dict(LocationID="L01", LocationName="MEDUSA Main Clinic", LocationType="Main", Street="1200 Harborview Pkwy",
         City="Riverbend", State=STATE, Zip="44812", Phone="(330) 555-0100", WeekdayHours="Mon-Fri 08:00-17:00",
         SaturdayHours="Closed", HasLab="Y", HasImaging="Y"),
    dict(LocationID="L02", LocationName="MEDUSA Westside Satellite", LocationType="Satellite",
         Street="455 Maple Grove Rd", City="Oakmont", State=STATE, Zip="44815", Phone="(330) 555-0150",
         WeekdayHours="Mon-Fri 10:00-20:00", SaturdayHours="Sat 09:00-13:00", HasLab="Y", HasImaging="N"),
]
LOC_HOURS = {"L01": {"wk": (8, 17), "sat": None}, "L02": {"wk": (10, 20), "sat": (9, 13)}}

# ---------------------------------------------------------------- DEPARTMENT
DEPTS = [("D10","Family Medicine","Primary Care"),("D20","Pediatrics","Primary Care"),
         ("D30","Internal Medicine","Primary Care"),("D40","Laboratory","Diagnostics"),
         ("D50","Imaging & Cardiology Diagnostics","Diagnostics"),("D60","Nursing & Clinical Support","Clinical Support"),
         ("D70","Front Office","Administrative"),("D80","Billing & Revenue Cycle","Administrative"),
         ("D90","Administration & Compliance","Administrative")]
T["DEPARTMENT"] = [dict(DeptID=a, DeptName=b, ServiceGroup=c, DeptHeadID=None) for a, b, c in DEPTS]

# ---------------------------------------------------------------- SYSTEM_ROLE
T["SYSTEM_ROLE"] = [
    dict(RoleID="R1", RoleName="Provider", Description="Physicians, NPs and PAs: full chart access for treatment",
         ViewClinical="Y", EditClinical="Y", ViewBilling="Y", EditBilling="N", ManageSchedule="Y", ManageUsers="N", ViewAuditLog="N"),
    dict(RoleID="R2", RoleName="Clinical Staff", Description="Nurses and medical assistants: vitals, orders support, results",
         ViewClinical="Y", EditClinical="Y", ViewBilling="N", EditBilling="N", ManageSchedule="Y", ManageUsers="N", ViewAuditLog="N"),
    dict(RoleID="R3", RoleName="Front Desk", Description="Scheduling, demographics, insurance verification; no clinical notes",
         ViewClinical="N", EditClinical="N", ViewBilling="Y", EditBilling="N", ManageSchedule="Y", ManageUsers="N", ViewAuditLog="N"),
    dict(RoleID="R4", RoleName="Billing & Coding", Description="Coding, claims, payment posting; read-only clinical for coding",
         ViewClinical="Y", EditClinical="N", ViewBilling="Y", EditBilling="Y", ManageSchedule="N", ManageUsers="N", ViewAuditLog="N"),
    dict(RoleID="R5", RoleName="Practice Administrator", Description="Operational reporting and staff management",
         ViewClinical="N", EditClinical="N", ViewBilling="Y", EditBilling="N", ManageSchedule="Y", ManageUsers="Y", ViewAuditLog="Y"),
    dict(RoleID="R6", RoleName="Privacy & IT Officer", Description="User accounts, access control and audit review",
         ViewClinical="N", EditClinical="N", ViewBilling="N", EditBilling="N", ManageSchedule="N", ManageUsers="Y", ViewAuditLog="Y"),
]

# ---------------------------------------------------------------- EMPLOYEES
used_names = set()
def person_name(sex=None):
    while True:
        s = sex or random.choice("FM")
        fn = random.choice(FIRST_F if s == "F" else FIRST_M)
        ln = random.choice(LAST)
        if (fn, ln) not in used_names:
            used_names.add((fn, ln))
            return fn, ln, s

# (job title, employee type, dept, location, role, subtype detail)
staff_plan = []
# Physicians (14)
phys = [("D10","L01"),("D10","L01"),("D10","L01"),("D10","L01"),("D10","L01"),("D10","L02"),
        ("D30","L01"),("D30","L01"),("D30","L01"),("D30","L02"),
        ("D20","L01"),("D20","L01"),("D20","L01"),("D20","L01")]
for i, (d, l) in enumerate(phys):
    spec = {"D10": "Family Medicine", "D30": "Internal Medicine", "D20": "Pediatrics"}[d]
    title = "Medical Director / Family Physician" if i == 0 else ({"D10": "Family Physician", "D30": "Internist", "D20": "Pediatrician"}[d])
    staff_plan.append(dict(kind="Provider", ptype="Physician", dept=d, loc=l, title=title, spec=spec))
# APPs (6)
apps = [("Nurse Practitioner","D10","L01"),("Nurse Practitioner","D10","L02"),("Nurse Practitioner","D20","L01"),
        ("Nurse Practitioner","D30","L01"),("Physician Assistant","D10","L01"),("Physician Assistant","D10","L02")]
for ptype, d, l in apps:
    spec = {"D10": "Family Medicine", "D30": "Internal Medicine", "D20": "Pediatrics"}[d]
    staff_plan.append(dict(kind="Provider", ptype=ptype, dept=d, loc=l, title=ptype, spec=spec))
# Clinical staff (18)
clin = ([("Registered Nurse","Nurse Manager","D60","L01")] +
        [("Registered Nurse","Registered Nurse","D60","L01")]*4 +
        [("Registered Nurse","Registered Nurse (ECG/Imaging)","D50","L01")] +
        [("Registered Nurse","Registered Nurse","D60","L02")] +
        [("Licensed Practical Nurse","Licensed Practical Nurse","D60","L01")]*2 +
        [("Medical Assistant","Medical Assistant","D60","L01")]*4 +
        [("Medical Assistant","Medical Assistant - Laboratory","D40","L01")]*2 +
        [("Medical Assistant","Medical Assistant","D60","L02")]*3)
for crole, title, d, l in clin:
    staff_plan.append(dict(kind="Clinical Staff", crole=crole, dept=d, loc=l, title=title))
# Administrative (12)
adm = [("Practice Manager","D90","L01","R5"),("Privacy & IT Officer","D90","L01","R6"),
       ("Front Desk Supervisor","D70","L01","R3"),("Front Desk Representative","D70","L01","R3"),
       ("Front Desk Representative","D70","L01","R3"),("Front Desk Representative","D70","L02","R3"),
       ("Front Desk Representative","D70","L02","R3"),
       ("Billing Supervisor","D80","L01","R4"),("Medical Coder","D80","L01","R4"),("Medical Coder","D80","L01","R4"),
       ("Billing Specialist","D80","L01","R4"),("Billing Specialist","D80","L01","R4")]
for title, d, l, r in adm:
    staff_plan.append(dict(kind="Administrative", arole=title, dept=d, loc=l, title=title, role=r))

EMP, PROV, CLIN, ADM = [], [], [], []
for i, s in enumerate(staff_plan):
    eid = f"E{1001 + i}"
    fn, ln, sex = person_name()
    if s.get("ptype") == "Physician":
        dob = date(random.randint(1962, 1990), random.randint(1, 12), random.randint(1, 28)); min_age = 30
    elif s["kind"] == "Provider":
        dob = date(random.randint(1970, 1994), random.randint(1, 12), random.randint(1, 28)); min_age = 27
    else:
        dob = date(random.randint(1966, 2001), random.randint(1, 12), random.randint(1, 28)); min_age = 21
    if s["title"] in ("Medical Director / Family Physician", "Practice Manager", "Nurse Manager", "Billing Supervisor"):
        dob = date(random.randint(1962, 1978), random.randint(1, 12), random.randint(1, 28))
    hire = date(random.randint(min(2025, max(2008, dob.year + min_age)), 2025), random.randint(1, 12), random.randint(1, 28))
    if s["title"] in ("Medical Director / Family Physician", "Practice Manager", "Nurse Manager", "Billing Supervisor"):
        hire = date(random.randint(2008, 2014), random.randint(1, 12), random.randint(1, 28))
    role = {"Provider": "R1", "Clinical Staff": "R2"}.get(s["kind"], s.get("role"))
    e = dict(EmployeeID=eid, FirstName=fn, LastName=ln, DateOfBirth=dob, Sex=sex, WorkPhone=rphone(),
             WorkEmail=f"{fn.lower()}.{ln.lower().replace(chr(39),'')}@medusa-clinic.example",
             HireDate=hire, EmploymentStatus="Active", EmployeeType=s["kind"],
             JobTitle=s["title"], DeptID=s["dept"], PrimaryLocationID=s["loc"], SupervisorID=None, RoleID=role)
    s["eid"] = eid
    EMP.append(e)

by_title = lambda t: [s for s in staff_plan if s["title"] == t]
med_dir = staff_plan[0]["eid"]
nurse_mgr = by_title("Nurse Manager")[0]["eid"]
pm = by_title("Practice Manager")[0]["eid"]
fd_sup = by_title("Front Desk Supervisor")[0]["eid"]
bill_sup = by_title("Billing Supervisor")[0]["eid"]
emp_by_id = {e["EmployeeID"]: e for e in EMP}

physicians = [s for s in staff_plan if s.get("ptype") == "Physician"]
for s in staff_plan:
    e = emp_by_id[s["eid"]]
    if s["eid"] in (med_dir, pm):
        continue
    if s.get("ptype") == "Physician":
        e["SupervisorID"] = med_dir
    elif s["kind"] == "Provider":
        sup = [p for p in physicians if p["dept"] == s["dept"] and p["eid"] != med_dir] or [physicians[0]]
        s["sup_phys"] = random.choice(sup)["eid"]
        e["SupervisorID"] = s["sup_phys"]
    elif s["kind"] == "Clinical Staff":
        e["SupervisorID"] = med_dir if s["eid"] == nurse_mgr else nurse_mgr
    elif s["title"] in ("Front Desk Representative",):
        e["SupervisorID"] = fd_sup
    elif s["title"] in ("Medical Coder", "Billing Specialist"):
        e["SupervisorID"] = bill_sup
    else:
        e["SupervisorID"] = pm

# one RN on leave from mid-September
ma_l01 = [s for s in staff_plan if s["title"] == "Medical Assistant" and s["loc"] == "L01"]
rn_l01 = [s for s in staff_plan if s["title"] == "Registered Nurse" and s["loc"] == "L01"]
emp_by_id[rn_l01[-1]["eid"]]["EmploymentStatus"] = "On Leave"
leave_rn = rn_l01[-1]["eid"]
LEAVE_START = date(2026, 9, 14)

used_npi = set()
for s in staff_plan:
    if s["kind"] == "Provider":
        while True:
            npi = "1" + "".join(random.choice("0123456789") for _ in range(9))
            if npi not in used_npi:
                used_npi.add(npi); break
        cred = {"Physician": random.choice(["MD", "MD", "MD", "DO"]), "Nurse Practitioner": "NP",
                "Physician Assistant": "PA-C"}[s["ptype"]]
        PROV.append(dict(EmployeeID=s["eid"], ProviderType=s["ptype"], Credential=cred, Specialty=s["spec"],
                         NPI=npi, StateLicenseNo=f"OH-{random.randint(30000, 99999)}",
                         BoardCertified="Y" if s["ptype"] == "Physician" else None,
                         SupervisingPhysicianID=s.get("sup_phys"),
                         AcceptingNewPatients="Y" if random.random() < 0.8 else "N"))
    elif s["kind"] == "Clinical Staff":
        lic = {"Registered Nurse": "RN", "Licensed Practical Nurse": "LPN", "Medical Assistant": "CMA"}[s["crole"]]
        CLIN.append(dict(EmployeeID=s["eid"], ClinicalRole=s["crole"], LicenseOrCertification=lic,
                         LicenseNo=f"{lic}-{random.randint(100000, 999999)}",
                         BLSCertExpires=date(2027, random.randint(1, 12), random.randint(1, 28)),
                         CanPerformPhlebotomy="Y" if "Laboratory" in s["title"] or s["crole"] != "Licensed Practical Nurse" else "N"))
    else:
        ADM.append(dict(EmployeeID=s["eid"], AdminRole=s["arole"],
                        CodingCertification="CPC" if s["arole"] == "Medical Coder" else None,
                        WorkstationID=f"{s['loc']}-{''.join(w[0] for w in s['arole'].split())}-{random.randint(1, 9):02d}"))
T["EMPLOYEE"], T["PROVIDER"], T["CLINICAL_STAFF"], T["ADMIN_STAFF"] = EMP, PROV, CLIN, ADM
heads = {"D10": med_dir, "D20": [s for s in physicians if s["dept"] == "D20"][0]["eid"],
         "D30": [s for s in physicians if s["dept"] == "D30"][0]["eid"], "D40": nurse_mgr, "D50": nurse_mgr,
         "D60": nurse_mgr, "D70": fd_sup, "D80": bill_sup, "D90": pm}
for d in T["DEPARTMENT"]:
    d["DeptHeadID"] = heads[d["DeptID"]]

providers = {p["EmployeeID"]: {**p, "loc": emp_by_id[p["EmployeeID"]]["PrimaryLocationID"],
                               "dept": emp_by_id[p["EmployeeID"]]["DeptID"]} for p in PROV}
def provs(dept=None, loc=None, ptypes=None):
    out = []
    for pid, p in providers.items():
        if dept and p["dept"] != dept: continue
        if loc and p["loc"] != loc: continue
        if ptypes and p["ProviderType"] not in ptypes: continue
        out.append(pid)
    return out

def clinical_staff_on(loc, d):
    out = []
    for c in CLIN:
        e = emp_by_id[c["EmployeeID"]]
        if e["PrimaryLocationID"] != loc: continue
        if e["EmployeeID"] == leave_rn and d >= LEAVE_START: continue
        if c["ClinicalRole"] in ("Medical Assistant", "Licensed Practical Nurse", "Registered Nurse"):
            out.append(e["EmployeeID"])
    return out
front_desk = {l: [s["eid"] for s in staff_plan if s["kind"] == "Administrative" and "Front Desk" in s["title"] and s["loc"] == l]
              for l in ("L01", "L02")}
coders = [s["eid"] for s in staff_plan if s["title"] == "Medical Coder"]
billers = [s["eid"] for s in staff_plan if s["title"] in ("Billing Specialist", "Billing Supervisor")]
lab_mas = [s["eid"] for s in staff_plan if s["title"] == "Medical Assistant - Laboratory"]
ecg_rn = [s["eid"] for s in staff_plan if "ECG" in s["title"]][0]
privacy_officer = by_title("Privacy & IT Officer")[0]["eid"]

# ---------------------------------------------------------------- PAYER / PLAN
T["PAYER"] = [
    dict(PayerID="PY01", PayerName="Medicare Part B", PayerType="Medicare", ElectronicPayerID="MCR01",
         ClaimsPhone="(800) 555-0111", ClaimsAddress="PO Box 1100, Columbus, OH 43201", AvgDaysToPay=16),
    dict(PayerID="PY02", PayerName="State Medicaid Program", PayerType="Medicaid", ElectronicPayerID="MCD02",
         ClaimsPhone="(800) 555-0122", ClaimsAddress="PO Box 2200, Columbus, OH 43202", AvgDaysToPay=30),
    dict(PayerID="PY03", PayerName="Keystone Health Plans", PayerType="Commercial", ElectronicPayerID="KHP33",
         ClaimsPhone="(800) 555-0133", ClaimsAddress="PO Box 3300, Cleveland, OH 44101", AvgDaysToPay=21),
    dict(PayerID="PY04", PayerName="Summit BlueCare", PayerType="Commercial", ElectronicPayerID="SBC44",
         ClaimsPhone="(800) 555-0144", ClaimsAddress="PO Box 4400, Akron, OH 44301", AvgDaysToPay=24),
    dict(PayerID="PY05", PayerName="Meridian Mutual Health", PayerType="Commercial", ElectronicPayerID="MMH55",
         ClaimsPhone="(800) 555-0155", ClaimsAddress="PO Box 5500, Toledo, OH 43601", AvgDaysToPay=28),
    dict(PayerID="PY06", PayerName="Northstar Health Alliance", PayerType="Commercial / Medicare Advantage",
         ElectronicPayerID="NHA66", ClaimsPhone="(800) 555-0166", ClaimsAddress="PO Box 6600, Dayton, OH 45401", AvgDaysToPay=19),
]
payer_by_id = {p["PayerID"]: p for p in T["PAYER"]}
T["INSURANCE_PLAN"] = [
    dict(PlanID="PL01", PayerID="PY01", PlanName="Original Medicare Part B", PlanType="Medicare FFS", PrimaryCareCopay=0, AnnualDeductible=257, CoinsuranceRate=0.20, RequiresReferral="N"),
    dict(PlanID="PL02", PayerID="PY02", PlanName="Medicaid Standard Plan", PlanType="Medicaid", PrimaryCareCopay=0, AnnualDeductible=0, CoinsuranceRate=0.0, RequiresReferral="N"),
    dict(PlanID="PL03", PayerID="PY03", PlanName="Keystone PPO Gold", PlanType="PPO", PrimaryCareCopay=25, AnnualDeductible=1000, CoinsuranceRate=0.20, RequiresReferral="N"),
    dict(PlanID="PL04", PayerID="PY03", PlanName="Keystone HMO Select", PlanType="HMO", PrimaryCareCopay=20, AnnualDeductible=500, CoinsuranceRate=0.10, RequiresReferral="Y"),
    dict(PlanID="PL05", PayerID="PY04", PlanName="Summit BlueCare PPO", PlanType="PPO", PrimaryCareCopay=30, AnnualDeductible=1500, CoinsuranceRate=0.20, RequiresReferral="N"),
    dict(PlanID="PL06", PayerID="PY04", PlanName="Summit BlueCare HSA 3200", PlanType="HDHP", PrimaryCareCopay=0, AnnualDeductible=3200, CoinsuranceRate=0.20, RequiresReferral="N"),
    dict(PlanID="PL07", PayerID="PY05", PlanName="Meridian Mutual EPO", PlanType="EPO", PrimaryCareCopay=35, AnnualDeductible=2000, CoinsuranceRate=0.25, RequiresReferral="N"),
    dict(PlanID="PL08", PayerID="PY06", PlanName="Northstar Medicare Advantage HMO", PlanType="Medicare Advantage HMO", PrimaryCareCopay=10, AnnualDeductible=0, CoinsuranceRate=0.0, RequiresReferral="Y"),
    dict(PlanID="PL09", PayerID="PY06", PlanName="Northstar Choice PPO", PlanType="PPO", PrimaryCareCopay=25, AnnualDeductible=1250, CoinsuranceRate=0.20, RequiresReferral="N"),
    dict(PlanID="PL10", PayerID="PY05", PlanName="Meridian Medicare Supplement Plan G", PlanType="Medicare Supplement", PrimaryCareCopay=0, AnnualDeductible=0, CoinsuranceRate=0.0, RequiresReferral="N"),
]
plan_by_id = {p["PlanID"]: p for p in T["INSURANCE_PLAN"]}
ALLOWED_FACTOR = {"PY01": 0.48, "PY02": 0.40, "PY03": 0.66, "PY04": 0.70, "PY05": 0.63, "PY06": 0.60}

# ---------------------------------------------------------------- CODE SETS
DX = [  # code, description, category, chronic
    ("Z00.00","Encounter for general adult medical exam without abnormal findings","Preventive","N"),
    ("Z00.129","Encounter for routine child health exam without abnormal findings","Preventive","N"),
    ("Z23","Encounter for immunization","Preventive","N"),
    ("I10","Essential (primary) hypertension","Chronic","Y"),
    ("E11.9","Type 2 diabetes mellitus without complications","Chronic","Y"),
    ("E11.65","Type 2 diabetes mellitus with hyperglycemia","Chronic","Y"),
    ("R73.03","Prediabetes","Chronic","Y"),
    ("E78.5","Hyperlipidemia, unspecified","Chronic","Y"),
    ("E03.9","Hypothyroidism, unspecified","Chronic","Y"),
    ("J45.909","Unspecified asthma, uncomplicated","Chronic","Y"),
    ("F41.1","Generalized anxiety disorder","Chronic","Y"),
    ("F32.A","Depression, unspecified","Chronic","Y"),
    ("K21.9","Gastro-esophageal reflux disease without esophagitis","Chronic","Y"),
    ("E66.9","Obesity, unspecified","Chronic","Y"),
    ("M17.11","Unilateral primary osteoarthritis, right knee","Chronic","Y"),
    ("J06.9","Acute upper respiratory infection, unspecified","Acute","N"),
    ("J02.9","Acute pharyngitis, unspecified","Acute","N"),
    ("J20.9","Acute bronchitis, unspecified","Acute","N"),
    ("H66.90","Otitis media, unspecified, unspecified ear","Acute","N"),
    ("N39.0","Urinary tract infection, site not specified","Acute","N"),
    ("M54.50","Low back pain, unspecified","Acute","N"),
    ("R51.9","Headache, unspecified","Acute","N"),
    ("S93.401A","Sprain of unspecified ligament of right ankle, initial encounter","Acute","N"),
    ("R10.9","Unspecified abdominal pain","Acute","N"),
    ("R07.9","Chest pain, unspecified","Acute","N"),
    ("L03.90","Cellulitis, unspecified","Acute","N"),
    ("J30.9","Allergic rhinitis, unspecified","Acute","N"),
    ("J18.9","Pneumonia, unspecified organism","Acute","N"),
    ("L02.91","Cutaneous abscess, unspecified","Procedural","N"),
    ("H61.23","Impacted cerumen, bilateral","Procedural","N"),
    ("B07.9","Viral wart, unspecified","Procedural","N"),
]
T["DIAGNOSIS_CODE"] = [dict(ICD10Code=c, Description=d, Category=cat, IsChronic=ch) for c, d, cat, ch in DX]

CPT = [  # code, description, category, fee
    ("99203","Office visit, new patient, low complexity","E/M - New Patient",165),
    ("99204","Office visit, new patient, moderate complexity","E/M - New Patient",245),
    ("99212","Office visit, established patient, straightforward","E/M - Established",95),
    ("99213","Office visit, established patient, low complexity","E/M - Established",150),
    ("99214","Office visit, established patient, moderate complexity","E/M - Established",220),
    ("99215","Office visit, established patient, high complexity","E/M - Established",300),
    ("99385","Preventive visit, new patient, age 18-39","Preventive",240),
    ("99386","Preventive visit, new patient, age 40-64","Preventive",270),
    ("99391","Preventive visit, established, infant under 1 year","Preventive",180),
    ("99392","Preventive visit, established, age 1-4","Preventive",190),
    ("99393","Preventive visit, established, age 5-11","Preventive",190),
    ("99394","Preventive visit, established, age 12-17","Preventive",205),
    ("99395","Preventive visit, established, age 18-39","Preventive",215),
    ("99396","Preventive visit, established, age 40-64","Preventive",230),
    ("99397","Preventive visit, established, age 65+","Preventive",245),
    ("90471","Immunization administration, first vaccine","Immunization",30),
    ("90686","Influenza vaccine, quadrivalent, preservative free","Immunization",42),
    ("90715","Tdap vaccine, age 7 and older","Immunization",65),
    ("36415","Routine venipuncture","Laboratory",18),
    ("83036","Hemoglobin A1c","Laboratory",40),
    ("85025","Complete blood count with automated differential","Laboratory",28),
    ("81002","Urinalysis, non-automated, without microscopy","Laboratory",15),
    ("87880","Rapid strep A antigen test","Laboratory",32),
    ("71046","Chest X-ray, 2 views","Imaging",120),
    ("73610","Ankle X-ray, 3 views","Imaging",110),
    ("73562","Knee X-ray, 3 views","Imaging",115),
    ("93000","Electrocardiogram, complete with interpretation","Cardiology",75),
    ("10060","Incision and drainage of abscess, simple","Procedure",260),
    ("69210","Removal of impacted cerumen, instrumentation","Procedure",95),
    ("17110","Destruction of benign lesions (warts), up to 14","Procedure",180),
    ("20610","Arthrocentesis/injection, major joint","Procedure",210),
]
T["PROCEDURE_CODE"] = [dict(CPTCode=c, Description=d, Category=cat, StandardFee=f) for c, d, cat, f in CPT]
fee = {c: f for c, d, cat, f in CPT}

TESTS = [  # id, name, category, cpt (in-house billable) , performed, ext lab, ref range
    ("T01","Hemoglobin A1c (point of care)","Laboratory","83036","In-House",None,"4.0-5.6 %"),
    ("T02","Complete Blood Count with Differential","Laboratory","85025","In-House",None,"WBC 4.5-11.0 K/uL"),
    ("T03","Urinalysis, dipstick","Laboratory","81002","In-House",None,"Negative"),
    ("T04","Rapid Strep A Antigen","Laboratory","87880","In-House",None,"Negative"),
    ("T05","Comprehensive Metabolic Panel","Laboratory","80053","External","Tri-County Reference Laboratory","Glucose 70-99 mg/dL"),
    ("T06","Lipid Panel","Laboratory","80061","External","Tri-County Reference Laboratory","LDL < 100 mg/dL"),
    ("T07","TSH","Laboratory","84443","External","Tri-County Reference Laboratory","0.4-4.5 mIU/L"),
    ("T08","Chest X-ray, 2 views","Imaging","71046","In-House",None,None),
    ("T09","Ankle X-ray, 3 views","Imaging","73610","In-House",None,None),
    ("T10","Knee X-ray, 3 views","Imaging","73562","In-House",None,None),
    ("T11","12-lead Electrocardiogram","Cardiology","93000","In-House",None,None),
]
T["TEST_CATALOG"] = [dict(TestID=a, TestName=b, OrderCategory=c, CPTCode=d, PerformedAt=e, ExternalLabName=f, ReferenceRange=g)
                     for a, b, c, d, e, f, g in TESTS]
test_by_id = {t[0]: t for t in TESTS}

MEDS = [  # id, generic, strength, form, class, sig, qty, refills
    ("M01","Lisinopril","10 mg","Tablet","ACE inhibitor","Take 1 tablet by mouth once daily",90,3),
    ("M02","Amlodipine","5 mg","Tablet","Calcium channel blocker","Take 1 tablet by mouth once daily",90,3),
    ("M03","Losartan","50 mg","Tablet","ARB","Take 1 tablet by mouth once daily",90,3),
    ("M04","Hydrochlorothiazide","25 mg","Tablet","Thiazide diuretic","Take 1 tablet by mouth every morning",90,3),
    ("M05","Metformin","500 mg","Tablet","Biguanide","Take 1 tablet by mouth twice daily with meals",180,3),
    ("M06","Insulin glargine","100 units/mL","Pen injector","Long-acting insulin","Inject as directed once daily",15,2),
    ("M07","Atorvastatin","20 mg","Tablet","Statin","Take 1 tablet by mouth at bedtime",90,3),
    ("M08","Levothyroxine","50 mcg","Tablet","Thyroid hormone","Take 1 tablet by mouth every morning on an empty stomach",90,3),
    ("M09","Albuterol HFA","90 mcg/actuation","Inhaler","Bronchodilator","Inhale 2 puffs every 4-6 hours as needed",1,2),
    ("M10","Fluticasone nasal","50 mcg/spray","Nasal spray","Nasal corticosteroid","Use 2 sprays in each nostril once daily",1,3),
    ("M11","Sertraline","50 mg","Tablet","SSRI","Take 1 tablet by mouth once daily",30,5),
    ("M12","Escitalopram","10 mg","Tablet","SSRI","Take 1 tablet by mouth once daily",30,5),
    ("M13","Omeprazole","20 mg","Capsule","Proton pump inhibitor","Take 1 capsule by mouth daily before breakfast",30,5),
    ("M14","Amoxicillin","500 mg","Capsule","Penicillin antibiotic","Take 1 capsule by mouth three times daily for 10 days",30,0),
    ("M15","Amoxicillin oral suspension","400 mg/5 mL","Suspension","Penicillin antibiotic","Weight-based dose as directed by prescriber",1,0),
    ("M16","Azithromycin","250 mg","Tablet","Macrolide antibiotic","Take as directed for 5 days",6,0),
    ("M17","Cephalexin","500 mg","Capsule","Cephalosporin antibiotic","Take 1 capsule by mouth four times daily for 7 days",28,0),
    ("M18","Nitrofurantoin","100 mg","Capsule","Urinary antibacterial","Take 1 capsule by mouth twice daily for 5 days",10,0),
    ("M19","Ibuprofen","600 mg","Tablet","NSAID","Take 1 tablet by mouth every 8 hours as needed with food",30,0),
    ("M20","Cyclobenzaprine","10 mg","Tablet","Muscle relaxant","Take 1 tablet by mouth at bedtime as needed",15,0),
    ("M21","Cetirizine","10 mg","Tablet","Antihistamine","Take 1 tablet by mouth once daily",30,2),
    ("M22","Benzonatate","100 mg","Capsule","Antitussive","Take 1 capsule by mouth three times daily as needed",21,0),
    ("M23","Mupirocin","2%","Ointment","Topical antibiotic","Apply to affected area three times daily",1,0),
    ("M24","Ondansetron ODT","4 mg","Orally disintegrating tablet","Antiemetic","Dissolve 1 tablet on tongue every 8 hours as needed",10,0),
]
T["MEDICATION"] = [dict(MedicationID=a, GenericName=b, Strength=c, DoseForm=d, DrugClass=e) for a, b, c, d, e, *_ in MEDS]
med_by_id = {m[0]: m for m in MEDS}

EXT = [
    ("X01","Riverbend Heart & Vascular","Dr. Helen Okafor","Cardiology","Y"),
    ("X02","Lakeshore Endocrine Associates","Dr. Martin Feld","Endocrinology","N"),
    ("X03","Valley Orthopedic Group","Dr. Samuel Ortega","Orthopedics","Y"),
    ("X04","Clearview Eye Center","Dr. Priya Raman","Ophthalmology","N"),
    ("X05","Harbor Behavioral Health","Dr. Lena Whitfield","Behavioral Health","Y"),
    ("X06","Northside Gastroenterology","Dr. Victor Abboud","Gastroenterology","N"),
    ("X07","Riverbend Children's Allergy & Asthma","Dr. Grace Kim","Pediatric Pulmonology","N"),
    ("X08","Summit Dermatology","Dr. Owen Petrakis","Dermatology","Y"),
]
T["EXTERNAL_PROVIDER"] = [dict(ExternalProviderID=a, PracticeName=b, PhysicianName=c, Specialty=d, Phone=rphone(),
                               Fax=rphone(), City=random.choice(["Riverbend", "Oakmont", "Cedar Falls"]),
                               AcceptsElectronicReferral=e) for a, b, c, d, e in EXT]
ext_by_spec = {e[3]: e[0] for e in EXT}
ext_elec = {e[0]: e[4] for e in EXT}

# ---------------------------------------------------------------- PATIENTS
N_PAT = 300
PAT, PINS, PPROB = [], [], []
pat_info = {}
langs = [("English", 0.88), ("Spanish", 0.08), ("Arabic", 0.03), ("Vietnamese", 0.01)]
pharmacies = ["Riverbend Community Pharmacy", "Oakmont Family Drug", "QuickCare Pharmacy #212", "Harbor Rx",
              "Millbrook Apothecary", "QuickCare Pharmacy #318"]
used_member = set()
pcp_count = {}
policy_seq = 1

for i in range(N_PAT):
    pid = f"P{10001 + i}"
    band = wchoice([("child", 0.22), ("young", 0.25), ("mid", 0.33), ("senior", 0.20)])
    lo, hi = {"child": (0, 17), "young": (18, 39), "mid": (40, 64), "senior": (65, 92)}[band]
    age = random.randint(lo, hi)
    dob = date(2026 - age, random.randint(1, 12), random.randint(1, 28))
    sex = random.choice("FM")
    fn, ln, _ = person_name(sex)
    city, zipc = rcity()
    pref_loc = "L02" if city in ("Oakmont", "Millbrook") and random.random() < 0.7 else ("L02" if random.random() < 0.12 else "L01")
    new_2026 = random.random() < 0.12 or dob.year >= 2026
    reg = (max(dob + timedelta(days=3), date(2026, random.randint(1, 10), random.randint(1, 28))) if new_2026
           else date(random.randint(max(2009, dob.year), 2025), random.randint(1, 12), random.randint(1, 28)))
    if reg < dob: reg = dob + timedelta(days=random.randint(5, 60))
    a26 = age_on(dob, date(2026, 7, 1))
    if a26 < 18:
        cands = provs(dept="D20") + provs(dept="D10", ptypes=["Physician", "Nurse Practitioner"])
        cands = [p for p in cands if providers[p]["dept"] == "D20"] if random.random() < 0.7 else cands
    elif a26 >= 50 and random.random() < 0.45:
        cands = provs(dept="D30")
    else:
        cands = provs(dept="D10")
    loc_c = [p for p in cands if providers[p]["loc"] == pref_loc] or cands
    loc_c = [p for p in loc_c if providers[p]["ProviderType"] == "Physician"] or loc_c if random.random() < 0.8 else loc_c
    pcp = random.choice(loc_c)
    portal = "Y" if (random.random() < (0.75 if 18 <= a26 < 65 else 0.45)) else "N"
    status = "Active" if random.random() > 0.03 else "Inactive"
    lang = wchoice(langs)
    emerg_fn, emerg_ln = random.choice(FIRST_F + FIRST_M), (ln if random.random() < 0.7 else random.choice(LAST))
    email = None
    if random.random() < 0.8 and a26 >= 18:
        email = f"{fn.lower()}.{ln.lower().replace(chr(39),'')}{random.randint(1, 99)}@example.com"
    elif a26 < 18:
        email = f"{emerg_fn.lower()}.{ln.lower().replace(chr(39),'')}{random.randint(1, 99)}@example.com"
    PAT.append(dict(PatientID=pid, FirstName=fn, LastName=ln, DateOfBirth=dob, Sex=sex, Phone=rphone(), Email=email,
                    Street=raddr(), City=city, State=STATE, Zip=zipc, PreferredLanguage=lang,
                    PreferredLocationID=pref_loc, PCPProviderID=pcp, PortalEnrolled=portal, RegistrationDate=reg,
                    PatientStatus=status, EmergencyContactName=f"{emerg_fn} {emerg_ln}", EmergencyContactPhone=rphone()))

    # ---- insurance
    def add_policy(plan, rank, eff, term=None, rel="Self", verified=None):
        global policy_seq
        while True:
            mem = f"{plan_by_id[plan]['PayerID'][2:]}{random.randint(10000000, 99999999)}"
            if mem not in used_member:
                used_member.add(mem); break
        grp = None if plan_by_id[plan]["PlanType"] in ("Medicare FFS", "Medicaid", "Medicare Supplement") else f"G{random.randint(1000, 9999)}"
        pol = dict(PolicyID=f"POL{policy_seq:04d}", PatientID=pid, PlanID=plan, MemberID=mem, GroupNumber=grp,
                   CoverageRank="Primary" if rank == 1 else "Secondary", SubscriberRelationship=rel,
                   EffectiveDate=eff, TerminationDate=term, LastVerifiedDate=verified)
        policy_seq += 1
        PINS.append(pol)
        return pol

    pols = []
    rel = "Self" if a26 >= 18 else random.choice(["Child of Subscriber"] * 3 + ["Self"])
    if a26 >= 65:
        r = random.random()
        if r < 0.55:
            pols.append(add_policy("PL01", 1, date(dob.year + 65, dob.month, 1) if dob.year + 65 >= 2012 else date(2012, 1, 1)))
            if random.random() < 0.6:
                pols.append(add_policy("PL10", 2, pols[-1]["EffectiveDate"]))
        elif r < 0.9:
            pols.append(add_policy("PL08", 1, date(random.randint(2019, 2025), 1, 1)))
        else:
            pols.append(add_policy("PL01", 1, date(2016, 1, 1)))
            pols.append(add_policy("PL02", 2, date(2020, 7, 1)))
    else:
        r = random.random()
        mcd = 0.35 if a26 < 18 else 0.14
        selfpay = 0.0 if a26 < 18 else 0.08
        if r < mcd:
            pols.append(add_policy("PL02", 1, date(random.randint(2018, 2025), random.randint(1, 12), 1), rel=rel))
        elif r < mcd + selfpay:
            pass  # self-pay, no coverage
        else:
            plan = wchoice([("PL03", 0.22), ("PL04", 0.15), ("PL05", 0.22), ("PL06", 0.14), ("PL07", 0.12), ("PL09", 0.15)])
            eff = date(random.randint(2019, 2026), 1, 1)
            term = None
            if random.random() < 0.07:  # coverage ended mid-year -> eligibility denials later
                term = date(2026, random.randint(4, 9), 1) - timedelta(days=1)
                eff = date(random.randint(2019, 2025), 1, 1)
            pols.append(add_policy(plan, 1, eff, term, rel=rel))
            if term and random.random() < 0.5:  # some picked up new coverage
                newplan = random.choice([p for p in ("PL03", "PL05", "PL07", "PL09") if p != plan])
                pols.append(add_policy(newplan, 1, term + timedelta(days=1 + 30 * random.randint(0, 2)), rel=rel))
    # ---- problems
    probs = []
    def addp(code, p):
        if random.random() < p: probs.append(code)
    if a26 >= 18:
        addp("I10", {"young": 0.06, "mid": 0.30, "senior": 0.55}[band])
        if random.random() < {"young": 0.02, "mid": 0.12, "senior": 0.22}[band]:
            probs.append(random.choice(["E11.9", "E11.9", "E11.65"]))
        elif random.random() < 0.10:
            probs.append("R73.03")
        addp("E78.5", {"young": 0.05, "mid": 0.25, "senior": 0.45}[band])
        addp("E03.9", 0.09 if sex == "F" else 0.03)
        addp("J45.909", 0.07)
        addp("F41.1", 0.10)
        addp("F32.A", 0.08)
        addp("K21.9", 0.08)
        addp("E66.9", 0.20)
        addp("M17.11", {"young": 0.0, "mid": 0.05, "senior": 0.15}[band])
    else:
        addp("J45.909", 0.10)
        addp("E66.9", 0.08 if a26 >= 6 else 0)
        addp("F41.1", 0.05 if a26 >= 12 else 0)
    for code in probs:
        lo_y = min(max(dob.year + (18 if a26 >= 18 else 2), 2005), 2025)
        onset = date(random.randint(lo_y, 2025), random.randint(1, 12), random.randint(1, 28))
        if onset <= dob: onset = min(dob + timedelta(days=400), reg)
        PPROB.append(dict(PatientID=pid, ICD10Code=code, OnsetDate=onset, ProblemStatus="Active",
                          RecordedByProviderID=pcp))
    pat_info[pid] = dict(dob=dob, sex=sex, band=band, pcp=pcp, loc=pref_loc, portal=portal, status=status,
                         reg=reg, new=new_2026, probs=probs, pols=pols, age=a26, chronic=[p for p in probs if p not in ("E66.9",)])
T["PATIENT"], T["PATIENT_INSURANCE"], T["PATIENT_PROBLEM"] = PAT, PINS, PPROB

def active_policies(pid, d):
    out = [p for p in pat_info[pid]["pols"] if p["EffectiveDate"] <= d and (p["TerminationDate"] is None or p["TerminationDate"] >= d)]
    return sorted(out, key=lambda p: p["CoverageRank"] != "Primary")

def stale_policy(pid, d):
    """Most recent policy even if terminated (front desk re-used old card -> eligibility error)."""
    pols = [p for p in pat_info[pid]["pols"] if p["CoverageRank"] == "Primary" and p["EffectiveDate"] <= d]
    return pols[-1] if pols else None

# ---------------------------------------------------------------- APPOINTMENTS
booked = set()  # (provider, datetime)
APPT = []
appt_seq = 1

def pick_slot(pid, prov, loc, d, mode):
    """Return a datetime on day d inside clinic hours that the provider has free."""
    if mode == "Telehealth":
        hours = (9, 17)
    else:
        h = LOC_HOURS[loc]
        hours = h["sat"] if d.weekday() == 5 else h["wk"]
        if hours is None:
            return None
    for _ in range(25):
        hr = random.randint(hours[0], hours[1] - 1)
        mn = random.choice([0, 20, 40])
        dt = datetime.combine(d, time(hr, mn))
        if (prov, dt) not in booked:
            booked.add((prov, dt))
            return dt
    return None

def next_business_day(d, loc, mode):
    while True:
        wd = d.weekday()
        if wd < 5: return d
        if wd == 5 and loc == "L02" and mode == "In-Person" and random.random() < 0.6: return d
        d += timedelta(days=1)

REASONS = {
    "Wellness": ["Annual physical", "Well-child check", "Annual wellness visit", "Sports physical and checkup"],
    "Chronic Care": ["Blood pressure follow-up", "Diabetes follow-up", "Cholesterol follow-up", "Medication review",
                     "Thyroid follow-up", "Asthma check", "Anxiety/depression follow-up", "Reflux follow-up", "Knee pain follow-up"],
    "New Patient": ["Establish care", "New patient visit - transfer of care"],
}
CHRONIC_REASON = {"I10": "Blood pressure follow-up", "E11.9": "Diabetes follow-up", "E11.65": "Diabetes follow-up",
                  "R73.03": "Prediabetes follow-up", "E78.5": "Cholesterol follow-up", "E03.9": "Thyroid follow-up",
                  "J45.909": "Asthma check", "F41.1": "Anxiety follow-up", "F32.A": "Depression follow-up",
                  "K21.9": "Reflux follow-up", "M17.11": "Knee pain follow-up"}
ACUTE_ADULT = [("J06.9", "Cold symptoms / congestion", 0.17), ("J02.9", "Sore throat", 0.10), ("J20.9", "Cough", 0.10),
               ("N39.0", "Painful urination", 0.08), ("M54.50", "Low back pain", 0.10), ("R51.9", "Headaches", 0.06),
               ("S93.401A", "Ankle injury", 0.05), ("R10.9", "Abdominal pain", 0.06), ("R07.9", "Chest discomfort", 0.04),
               ("L03.90", "Skin redness and swelling", 0.05), ("J30.9", "Seasonal allergies", 0.07), ("J18.9", "Fever and cough", 0.04),
               ("L02.91", "Painful boil", 0.03), ("H61.23", "Ear fullness / wax", 0.03), ("B07.9", "Wart removal", 0.02)]
ACUTE_CHILD = [("J06.9", "Cold symptoms / congestion", 0.30), ("J02.9", "Sore throat", 0.18), ("H66.90", "Ear pain", 0.20),
               ("J20.9", "Cough", 0.10), ("J30.9", "Seasonal allergies", 0.08), ("S93.401A", "Ankle injury", 0.04),
               ("R10.9", "Stomach ache", 0.05), ("B07.9", "Wart removal", 0.03), ("J18.9", "Fever and cough", 0.02)]
PROC_DX = {"L02.91", "H61.23", "B07.9"}

def mk_appt(pid, d, vtype, reason, dx_hint=None, mode="In-Person", prov=None):
    global appt_seq
    pi = pat_info[pid]
    if prov is None:
        prov = pi["pcp"]
        if vtype == "Acute" and random.random() < 0.45:
            same = [p for p in provs(dept=providers[pi["pcp"]]["dept"]) if providers[p]["loc"] == pi["loc"]]
            prov = random.choice(same or [pi["pcp"]])
    loc = None if mode == "Telehealth" else providers[prov]["loc"] if random.random() < 0.9 else pi["loc"]
    if loc == "L02" and dx_hint in ("S93.401A", "R07.9", "J18.9"):  # needs imaging/ECG -> main clinic
        loc = "L01"
    d = next_business_day(d, loc or "L01", mode)
    if d > YEAR_END or d < YEAR_START or d <= pi["reg"]:
        return None
    dt = pick_slot(pid, prov, loc, d, mode)
    if dt is None:
        return None
    dur = {"Wellness": 30, "New Patient": 40, "Chronic Care": 20, "Acute": 20, "Procedure": 30}[vtype]
    lead = {"Wellness": (14, 60), "New Patient": (7, 30), "Chronic Care": (7, 45), "Acute": (0, 3), "Procedure": (3, 21)}[vtype]
    bdate = d - timedelta(days=random.randint(*lead))
    if bdate < pi["reg"]: bdate = max(pi["reg"], d - timedelta(days=1)) if bdate < pi["reg"] else bdate
    chan_opts = [("Phone", 0.55), ("Front Desk", 0.10)] + ([("Patient Portal", 0.35)] if pi["portal"] == "Y" else [])
    chan = wchoice(chan_opts)
    booker = None if chan == "Patient Portal" else random.choice(front_desk[loc or pi["loc"]])
    if dt.date() >= TODAY:
        status = "Cancelled" if random.random() < 0.05 else "Scheduled"
    else:
        r = random.random()
        ns = 0.10 if vtype == "Chronic Care" else 0.06
        status = "No-Show" if r < ns else ("Cancelled" if r < ns + 0.09 else "Completed")
    cancel = None
    if status == "Cancelled":
        cancel = random.choice(["Patient request", "Patient illness", "Provider unavailable", "Weather", "Rescheduled by patient",
                                "Transportation issue"])
    a = dict(AppointmentID=f"A{appt_seq:05d}", PatientID=pid, ProviderID=prov, LocationID=loc,
             ScheduledStart=dt, DurationMin=dur, VisitType=vtype, VisitMode=mode, ReasonForVisit=reason,
             BookingChannel=chan, BookedByEmployeeID=booker, BookedDate=bdate, AppointmentStatus=status,
             CancellationReason=cancel)
    a["_dx"] = dx_hint
    appt_seq += 1
    APPT.append(a)
    return a

for pid, pi in pat_info.items():
    if pi["status"] == "Inactive":
        continue
    start = max(YEAR_START, pi["reg"] + timedelta(days=3))
    if pi["new"]:
        mk_appt(pid, start + timedelta(days=random.randint(5, 25)), "New Patient", random.choice(REASONS["New Patient"]))
        start = start + timedelta(days=40)
    # wellness (annual)
    if random.random() < (0.85 if pi["age"] < 18 else 0.68 if pi["age"] >= 65 else 0.6):
        wd = start + timedelta(days=random.randint(0, max(1, (YEAR_END - start).days - 1)))
        reason = "Well-child check" if pi["age"] < 18 else ("Annual wellness visit" if pi["age"] >= 65 else
                                                            random.choice(["Annual physical", "Annual physical", "Sports physical and checkup" if pi["age"] < 25 else "Annual physical"]))
        mk_appt(pid, wd, "Wellness", reason)
    # chronic follow-ups
    if pi["chronic"]:
        lapsed = random.random() < 0.25  # these patients stop coming back -> overdue for follow-up
        interval = random.choice([90, 105, 120])
        d = start + timedelta(days=random.randint(0, 80))
        stop = date(2026, random.randint(3, 6), 15) if lapsed else YEAR_END
        while d <= stop:
            focus = random.choice(pi["chronic"])
            mode = "Telehealth" if (focus in ("F41.1", "F32.A") and random.random() < 0.6) or random.random() < 0.15 else "In-Person"
            mk_appt(pid, d, "Chronic Care", CHRONIC_REASON[focus], dx_hint=focus, mode=mode)
            d += timedelta(days=interval + random.randint(-10, 20))
    # acute visits
    n_acute = min(6, int(round(random.expovariate(1 / (2.0 if pi["age"] < 18 else 1.2)))))
    for _ in range(n_acute):
        d = start + timedelta(days=random.randint(0, max(1, (YEAR_END - start).days - 1)))
        if pi["age"] < 18 and random.random() < 0.5 and d.month in (5, 6, 7, 8):
            d2 = d.replace(month=random.choice([1, 2, 3, 10, 11, 12]), day=min(d.day, 28))  # more sick visits in cold season
            d = d2 if d2 >= start else d
        pool = ACUTE_CHILD if pi["age"] < 18 else ACUTE_ADULT
        code, reason, _ = random.choices(pool, weights=[w for *_, w in pool], k=1)[0]
        if code == "N39.0" and pi["sex"] == "M" and random.random() < 0.7:
            code, reason = "J06.9", "Cold symptoms / congestion"
        vtype = "Procedure" if code in PROC_DX else "Acute"
        mode = "Telehealth" if vtype == "Acute" and code in ("J30.9", "J06.9", "R51.9") and random.random() < 0.3 else "In-Person"
        mk_appt(pid, d, vtype, reason, dx_hint=code, mode=mode)
    # knee OA injection
    if "M17.11" in pi["probs"] and random.random() < 0.4:
        mk_appt(pid, start + timedelta(days=random.randint(30, 300)), "Procedure", "Knee injection", dx_hint="M17.11")

APPT.sort(key=lambda a: (a["ScheduledStart"], a["AppointmentID"]))
for i, a in enumerate(APPT):
    a["AppointmentID"] = f"A{i + 1:05d}"
T["APPOINTMENT"] = APPT

# ---------------------------------------------------------------- ENCOUNTERS & CLINICAL DETAIL
ENC, EDX, ESVC, ORD, RX, REF = [], [], [], [], [], []
enc_meta = {}
seq = {"enc": 1, "ord": 1, "rx": 1, "ref": 1}

def vitals(pi, d, dx, mode):
    if mode == "Telehealth":
        return dict(HeightIn=None, WeightLb=None, BPSystolic=None, BPDiastolic=None, HeartRate=None, TempF=None)
    age = age_on(pi["dob"], d)
    if age < 1:
        h, w = round(random.uniform(22, 30), 1), round(random.uniform(9, 22), 1)
    elif age < 18:
        h = round(min(70, 30 + age * 2.4 + random.uniform(-2, 2)), 1)
        w = round(max(20, (age * 6.5 + 18) * random.uniform(0.85, 1.3)), 1)
    else:
        h = round(random.gauss(64 if pi["sex"] == "F" else 69.5, 2.6), 1)
        bmi = random.uniform(30, 38) if "E66.9" in pi["probs"] else random.uniform(20, 29.5)
        w = round(bmi * h * h / 703, 1)
    if age < 3:
        sbp = dbp = None
    elif "I10" in pi["probs"]:
        sbp, dbp = random.randint(128, 158), random.randint(78, 98)
    else:
        base = 100 if age < 13 else 112
        sbp, dbp = random.randint(base, base + 22), random.randint(62, 82)
    hr = random.randint(90, 130) if age < 3 else random.randint(64, 96)
    fever = dx in ("J02.9", "H66.90", "J18.9", "J20.9", "L03.90", "L02.91") and random.random() < 0.6
    t = round(random.uniform(100.4, 102.6) if fever else random.uniform(97.6, 99.1), 1)
    return dict(HeightIn=h, WeightLb=w, BPSystolic=sbp, BPDiastolic=dbp, HeartRate=hr, TempF=t)

def add_order(enc_id, tid, prov, odt, pid, collector, result_fn):
    oid = f"O{seq['ord']:05d}"; seq["ord"] += 1
    t = test_by_id[tid]
    external = t[4] == "External"
    rdt = odt + (timedelta(days=random.randint(1, 3), hours=random.randint(1, 8)) if external else timedelta(minutes=random.randint(15, 90)))
    status = "Resulted"
    if rdt.date() >= TODAY:
        status, rdt = "Pending", None
    value, flag, summary = result_fn() if status == "Resulted" else (None, None, None)
    ORD.append(dict(OrderID=oid, EncounterID=enc_id, TestID=tid, OrderingProviderID=prov, OrderDateTime=odt,
                    Priority="Routine" if random.random() < 0.9 else "STAT", OrderStatus=status,
                    CollectedByEmployeeID=collector, ResultDateTime=rdt, ResultValue=value, AbnormalFlag=flag,
                    ResultSummary=summary,
                    ResultReceivedVia=(None if status != "Resulted" else ("Fax - scanned to chart" if external and random.random() < 0.8
                                                                         else "Electronic interface" if external else "In-house entry"))))
    return oid

def r_a1c(pi):
    def f():
        if any(c in pi["probs"] for c in ("E11.9", "E11.65")):
            v = round(random.uniform(6.4, 9.9) if "E11.65" in pi["probs"] else random.uniform(6.2, 7.8), 1)
        elif "R73.03" in pi["probs"]:
            v = round(random.uniform(5.7, 6.4), 1)
        else:
            v = round(random.uniform(4.8, 5.6), 1)
        return f"{v} %", ("H" if v >= 5.7 else "N"), None
    return f
def r_cbc(infection):
    def f():
        w = round(random.uniform(11.5, 17.5), 1) if infection and random.random() < 0.6 else round(random.uniform(4.8, 10.5), 1)
        return f"WBC {w} K/uL", ("H" if w > 11 else "N"), ("Leukocytosis" if w > 11 else "Within normal limits")
    return f
def r_ua(uti):
    def f():
        if uti and random.random() < 0.85:
            return "Positive", "A", "Positive leukocyte esterase and nitrite"
        return "Negative", "N", "No abnormal findings"
    return f
def r_strep():
    pos = random.random() < 0.3
    return ("Positive", "A", "Group A strep detected") if pos else ("Negative", "N", "Negative for Group A strep")
def r_cmp(pi):
    def f():
        if any(c in pi["probs"] for c in ("E11.9", "E11.65")) and random.random() < 0.6:
            g = random.randint(130, 230); return f"Glucose {g} mg/dL", "H", "Elevated glucose; otherwise within normal limits"
        return f"Glucose {random.randint(74, 99)} mg/dL", "N", "Within normal limits"
    return f
def r_lipid(pi):
    def f():
        ldl = random.randint(110, 185) if "E78.5" in pi["probs"] else random.randint(65, 125)
        return f"LDL {ldl} mg/dL", ("H" if ldl >= 130 else "N"), ("Elevated LDL" if ldl >= 130 else "Acceptable lipid profile")
    return f
def r_tsh(pi):
    def f():
        v = round(random.uniform(4.6, 9.5), 2) if "E03.9" in pi["probs"] and random.random() < 0.35 else round(random.uniform(0.6, 4.2), 2)
        return f"{v} mIU/L", ("H" if v > 4.5 else "N"), None
    return f
def r_img(kind):
    def f():
        if kind == "chest":
            return None, *random.choice([("N", "No acute cardiopulmonary process"), ("A", "Right lower lobe infiltrate consistent with pneumonia"),
                                         ("N", "Clear lungs, normal heart size")])
        if kind == "ankle":
            return None, *random.choice([("N", "No acute fracture; lateral soft tissue swelling"), ("N", "No fracture or dislocation"),
                                         ("A", "Small avulsion fracture of distal fibula")])
        if kind == "knee":
            return None, "A", random.choice(["Moderate medial joint space narrowing", "Degenerative changes with osteophytes"])
        return None, *random.choice([("N", "Normal sinus rhythm"), ("N", "Normal sinus rhythm"), ("A", "Sinus rhythm with nonspecific ST-T changes")])
    return f

def add_rx(enc_id, mid, prov, d, pid):
    m = med_by_id[mid]
    rid = f"RX{seq['rx']:05d}"; seq["rx"] += 1
    status = "Active" if m[7] > 0 else ("Completed" if (TODAY - d).days > 14 else "Active")
    if m[7] > 0 and random.random() < 0.06: status = "Discontinued"
    RX.append(dict(PrescriptionID=rid, EncounterID=enc_id, MedicationID=mid, PrescriberID=prov, DatePrescribed=d,
                   Sig=m[5], Quantity=m[6], Refills=m[7], PharmacyName=random.choice(pharmacies),
                   TransmissionMethod=wchoice([("e-Prescribe", 0.88), ("Printed", 0.08), ("Phoned in", 0.04)]),
                   RxStatus=status))

CHRONIC_RX = {"I10": ["M01", "M02", "M03", "M04"], "E11.9": ["M05"], "E11.65": ["M05", "M06"], "E78.5": ["M07"],
              "E03.9": ["M08"], "J45.909": ["M09"], "F41.1": ["M12", "M11"], "F32.A": ["M11", "M12"], "K21.9": ["M13"]}
pat_chronic_meds = {}
def chronic_med(pid, code):
    key = (pid, code)
    if key not in pat_chronic_meds:
        opts = CHRONIC_RX[code]
        pat_chronic_meds[key] = random.choice(opts) if code != "E11.65" else "M05"
    return pat_chronic_meds[key]

REF_RULES = {"R07.9": ("Cardiology", 0.6), "M17.11": ("Orthopedics", 0.35), "S93.401A": ("Orthopedics", 0.2),
             "F32.A": ("Behavioral Health", 0.25), "F41.1": ("Behavioral Health", 0.2), "K21.9": ("Gastroenterology", 0.12),
             "R10.9": ("Gastroenterology", 0.15), "E11.65": ("Endocrinology", 0.35), "E11.9": ("Ophthalmology", 0.30),
             "B07.9": ("Dermatology", 0.15)}
referred = set()

def add_referral(enc_id, prov, d, code, pid, child):
    spec = REF_RULES[code][0]
    if child and spec in ("Behavioral Health",) and random.random() < 0.5:
        pass
    if code == "J45.909" and child:
        spec = "Pediatric Pulmonology"
    if (pid, spec) in referred:
        return
    referred.add((pid, spec))
    xid = ext_by_spec[spec]
    method = "Electronic" if ext_elec[xid] == "Y" and random.random() < 0.7 else "Paper form - faxed"
    age_days = (TODAY - d).days
    if age_days < 10: st, cn = "Sent", None
    else:
        st = wchoice([("Consult Note Received", 0.45), ("Appointment Scheduled", 0.25), ("Sent", 0.15), ("Closed - Patient Declined", 0.08),
                      ("Closed - No Response", 0.07)])
        cn = d + timedelta(days=random.randint(14, 45)) if st == "Consult Note Received" else None
        if cn and cn >= TODAY: st, cn = "Appointment Scheduled", None
    rid = f"RF{seq['ref']:04d}"; seq["ref"] += 1
    REF.append(dict(ReferralID=rid, EncounterID=enc_id, ReferringProviderID=prov, ExternalProviderID=xid,
                    ReasonICD10Code=code, ReferralDate=d, Priority="Urgent" if code == "R07.9" else "Routine",
                    SendMethod=method, ReferralStatus=st, ConsultNoteReceivedDate=cn))

line_no = {}
def add_svc(enc_id, cpt, dx, units=1, modifier=None):
    line_no[enc_id] = line_no.get(enc_id, 0) + 1
    ESVC.append(dict(EncounterID=enc_id, LineNumber=line_no[enc_id], CPTCode=cpt, Modifier=modifier, Units=units,
                     LinkedICD10Code=dx, ChargeAmount=None))

for a in APPT:
    if a["AppointmentStatus"] != "Completed":
        continue
    pid, prov = a["PatientID"], a["ProviderID"]
    pi = pat_info[pid]
    d = a["ScheduledStart"].date()
    loc = a["LocationID"] or "L01"
    age = age_on(pi["dob"], d)
    eid = f"ENC{seq['enc']:05d}"; seq["enc"] += 1
    chk = a["ScheduledStart"] - timedelta(minutes=random.randint(-10, 15))
    room = chk + timedelta(minutes=random.randint(3, 18)) if a["VisitMode"] == "In-Person" else chk
    out = room + timedelta(minutes=a["DurationMin"] + random.randint(0, 20))
    staff = clinical_staff_on(loc, d) if a["VisitMode"] == "In-Person" else []
    dxh = a["_dx"]
    vit = vitals(pi, d, dxh, a["VisitMode"])
    pols = active_policies(pid, d)
    verified = "Y" if random.random() < 0.94 else "N"
    if pols and verified == "Y":
        for p in pols: p["LastVerifiedDate"] = max(p["LastVerifiedDate"] or d, d)
    signed = "Signed" if (TODAY - d).days > 3 or random.random() < 0.5 else "Pending Signature"
    ENC.append(dict(EncounterID=eid, AppointmentID=a["AppointmentID"], CheckInTime=chk, RoomedTime=room, CheckOutTime=out,
                    InsuranceVerified=verified, VerifiedByEmployeeID=random.choice(front_desk[loc]),
                    VitalsTakenByID=random.choice(staff) if staff else None, **vit,
                    ChiefComplaint=a["ReasonForVisit"], EncounterStatus=signed,
                    FollowUpWeeks=random.choice([None, 2, 4, 12, 12, 26, 52]) if a["VisitType"] != "Wellness" else 52))
    enc_meta[eid] = dict(pid=pid, prov=prov, date=d, verified=verified, vtype=a["VisitType"], mode=a["VisitMode"], loc=loc)

    # ---- diagnoses
    dx_list = []
    vt = a["VisitType"]
    if vt in ("Wellness", "New Patient"):
        dx_list.append("Z00.129" if age < 18 else "Z00.00")
        dx_list += random.sample(pi["chronic"], k=min(len(pi["chronic"]), 2))
    elif vt == "Chronic Care":
        others = [c for c in pi["chronic"] if c != dxh]
        dx_list = [dxh] + random.sample(others, k=min(len(others), random.randint(0, 2)))
    else:
        dx_list = [dxh]
        if random.random() < 0.3 and pi["chronic"]:
            dx_list.append(random.choice(pi["chronic"]))
    flu = (d.month >= 9 and d.month <= 12 and random.random() < 0.45 and a["VisitMode"] == "In-Person"
           and vt in ("Wellness", "Chronic Care", "New Patient"))
    tdap = vt == "Wellness" and (age in (11, 12) or (age >= 19 and random.random() < 0.08))
    if (flu or tdap) and "Z23" not in dx_list:
        dx_list.append("Z23")
    dx_list = list(dict.fromkeys(dx_list))
    for rnk, code in enumerate(dx_list, 1):
        EDX.append(dict(EncounterID=eid, ICD10Code=code, DiagnosisRank=rnk))
    primary = dx_list[0]

    # ---- E/M or preventive service
    tele_mod = "95" if a["VisitMode"] == "Telehealth" else None
    if vt == "Wellness":
        if age < 1: cpt = "99391"
        elif age <= 4: cpt = "99392"
        elif age <= 11: cpt = "99393"
        elif age <= 17: cpt = "99394"
        elif age <= 39: cpt = "99395"
        elif age <= 64: cpt = "99396"
        else: cpt = "99397"
        add_svc(eid, cpt, primary)
    elif vt == "New Patient":
        if age >= 18 and random.random() < 0.5:
            add_svc(eid, "99385" if age <= 39 else "99386" if age <= 64 else "99204", primary)
        else:
            add_svc(eid, wchoice([("99203", 0.5), ("99204", 0.5)]), primary)
    elif vt == "Chronic Care":
        add_svc(eid, wchoice([("99213", 0.35), ("99214", 0.55), ("99215", 0.10)]), primary, modifier=tele_mod)
    elif vt == "Acute":
        add_svc(eid, wchoice([("99212", 0.12), ("99213", 0.58), ("99214", 0.30)]), primary, modifier=tele_mod)
    else:  # Procedure
        pcpt = {"L02.91": "10060", "H61.23": "69210", "B07.9": "17110", "M17.11": "20610"}[primary]
        if random.random() < 0.35:
            add_svc(eid, "99213", primary, modifier="25")
        add_svc(eid, pcpt, primary)
    if flu:
        add_svc(eid, "90471", "Z23"); add_svc(eid, "90686", "Z23")
    if tdap:
        if not flu: add_svc(eid, "90471", "Z23")
        add_svc(eid, "90715", "Z23")

    # ---- orders (in-person only)
    odt = room + timedelta(minutes=random.randint(10, 25))
    drew = False
    def collector():
        return random.choice(lab_mas) if loc == "L01" else (random.choice(staff) if staff else None)
    if a["VisitMode"] == "In-Person":
        diab = any(c in pi["probs"] for c in ("E11.9", "E11.65", "R73.03"))
        if diab and (vt in ("Chronic Care", "Wellness", "New Patient")) and random.random() < 0.8:
            add_order(eid, "T01", prov, odt, pid, collector(), r_a1c(pi)); add_svc(eid, "83036", next(c for c in pi["probs"] if c in ("E11.9", "E11.65", "R73.03")))
        if vt in ("Wellness", "New Patient") and age >= 18 and random.random() < 0.7:
            add_order(eid, "T05", prov, odt, pid, collector(), r_cmp(pi))
            add_order(eid, "T06", prov, odt, pid, collector(), r_lipid(pi)); drew = True
        if vt == "Chronic Care" and any(c in dx_list for c in ("I10", "E78.5", "E11.9", "E11.65")) and random.random() < 0.6:
            add_order(eid, "T05", prov, odt, pid, collector(), r_cmp(pi)); drew = True
            if "E78.5" in dx_list: add_order(eid, "T06", prov, odt, pid, collector(), r_lipid(pi))
        if "E03.9" in dx_list and random.random() < 0.7:
            add_order(eid, "T07", prov, odt, pid, collector(), r_tsh(pi)); drew = True
        if primary in ("J18.9", "J20.9", "L03.90") and random.random() < 0.5:
            add_order(eid, "T02", prov, odt, pid, collector(), r_cbc(True)); add_svc(eid, "85025", primary); drew = True
        if primary == "N39.0":
            add_order(eid, "T03", prov, odt, pid, collector(), r_ua(True)); add_svc(eid, "81002", primary)
        if primary == "J02.9":
            add_order(eid, "T04", prov, odt, pid, collector(), r_strep); add_svc(eid, "87880", primary)
        if loc == "L01" and (primary in ("J18.9",) or (primary == "J20.9" and random.random() < 0.25)):
            add_order(eid, "T08", prov, odt, pid, ecg_rn, r_img("chest")); add_svc(eid, "71046", primary)
        if loc == "L01" and primary == "S93.401A" and random.random() < 0.8:
            add_order(eid, "T09", prov, odt, pid, ecg_rn, r_img("ankle")); add_svc(eid, "73610", primary)
        if loc == "L01" and primary == "M17.11" and random.random() < 0.4:
            add_order(eid, "T10", prov, odt, pid, ecg_rn, r_img("knee")); add_svc(eid, "73562", primary)
        if loc == "L01" and primary == "R07.9":
            add_order(eid, "T11", prov, odt, pid, ecg_rn, r_img("ecg")); add_svc(eid, "93000", primary)
        if drew:
            add_svc(eid, "36415", primary)

    # ---- prescriptions
    if vt == "Chronic Care" or (vt in ("Wellness", "New Patient") and random.random() < 0.4):
        for c in dx_list:
            if c in CHRONIC_RX and random.random() < 0.7:
                add_rx(eid, chronic_med(pid, c), prov, d, pid)
        if "E11.65" in dx_list and random.random() < 0.5:
            add_rx(eid, "M06", prov, d, pid)
    acute_rx = {"J02.9": (["M14"] if age >= 12 else ["M15"], 0.5), "H66.90": (["M15"] if age < 12 else ["M14"], 0.7),
                "J18.9": (["M16"], 0.9), "J20.9": (["M22"], 0.5), "N39.0": (["M18"], 0.9), "M54.50": (["M19", "M20"], 0.7),
                "L03.90": (["M17"], 0.9), "J30.9": (["M21", "M10"], 0.8), "S93.401A": (["M19"], 0.6),
                "R10.9": (["M24"], 0.3), "L02.91": (["M23"], 0.6), "J45.909": (["M09"], 0.4)}
    if primary in acute_rx and vt in ("Acute", "Procedure"):
        opts, p = acute_rx[primary]
        if random.random() < p:
            add_rx(eid, random.choice(opts), prov, d, pid)

    # ---- referrals
    for c in dx_list:
        if c in REF_RULES and random.random() < REF_RULES[c][1]:
            add_referral(eid, prov, d, c, pid, age < 18)

T["ENCOUNTER"], T["ENCOUNTER_DIAGNOSIS"], T["ENCOUNTER_SERVICE"] = ENC, EDX, ESVC
T["CLINICAL_ORDER"], T["PRESCRIPTION"], T["REFERRAL"] = ORD, RX, REF
for a in APPT:
    a.pop("_dx", None)

# ---------------------------------------------------------------- BILLING
CLAIM, PAY, STMT = [], [], []
cseq = {"clm": 1, "pay": 1, "st": 1}
svc_by_enc = {}
for s in ESVC:
    svc_by_enc.setdefault(s["EncounterID"], []).append(s)

def billed_total(eid):
    return sum(fee[s["CPTCode"]] * s["Units"] for s in svc_by_enc[eid])

def add_pay(pid, d, amt, source, ptype, method, posted_by, claim=None, enc=None, stmt=None):
    pid_ = f"PAY{cseq['pay']:05d}"; cseq["pay"] += 1
    PAY.append(dict(PaymentID=pid_, PatientID=pid, ClaimID=claim, EncounterID=enc, StatementID=stmt, PaymentDate=d,
                    PostedDate=d + timedelta(days=random.randint(0, 3)) if source == "Insurance" else d,
                    PaymentSource=source, PaymentType=ptype, PaymentMethod=method, Amount=money(amt),
                    PostedByEmployeeID=posted_by))

def add_statement(pid, eid, d, amt):
    sid = f"ST{cseq['st']:05d}"; cseq["st"] += 1
    due = d + timedelta(days=30)
    st = dict(StatementID=sid, PatientID=pid, EncounterID=eid, StatementDate=d, AmountDue=money(amt), DueDate=due,
              StatementStatus="Sent")
    STMT.append(st)
    if due < TODAY:
        r = random.random()
        if r < 0.62:
            pd = d + timedelta(days=random.randint(5, 40))
            if pd < TODAY:
                add_pay(pid, pd, amt, "Patient", "Statement Payment",
                        wchoice([("Credit/Debit Card", 0.6), ("Patient Portal", 0.25), ("Check", 0.15)]),
                        random.choice(billers), stmt=sid)
                st["StatementStatus"] = "Paid"
        elif r < 0.75:
            pd = d + timedelta(days=random.randint(10, 35))
            if pd < TODAY:
                add_pay(pid, pd, money(amt * 0.5), "Patient", "Statement Payment", "Credit/Debit Card", random.choice(billers), stmt=sid)
                st["StatementStatus"] = "Partially Paid"
        if st["StatementStatus"] == "Sent":
            st["StatementStatus"] = "Overdue"
    return sid

DENIALS = ["Coverage terminated / eligibility", "Missing or invalid modifier", "Duplicate claim",
           "Diagnosis does not support service", "Prior authorization required"]

for e in ENC:
    eid = e["EncounterID"]
    m = enc_meta[eid]
    pid, d = m["pid"], m["date"]
    total = billed_total(eid)
    preventive_only = all(fee and s["CPTCode"].startswith(("993", "9047", "9068", "9071")) for s in svc_by_enc[eid])
    pols = active_policies(pid, d)
    stale = None
    old_terms = [p for p in pat_info[pid]["pols"] if p["CoverageRank"] == "Primary" and p["TerminationDate"] and p["TerminationDate"] < d]
    if old_terms and (not pols or random.random() < 0.35):
        stale = old_terms[-1]  # front desk re-entered old (terminated) coverage -> eligibility denial
        pols = [stale]
    coder = random.choice(coders)
    submit = d + timedelta(days=random.randint(1, 6) if random.random() < 0.85 else random.randint(8, 18))
    copay_paid = 0.0
    prim = pols[0] if pols else stale
    plan = plan_by_id[prim["PlanID"]] if prim else None
    # copay at checkout
    if plan and plan["PrimaryCareCopay"] > 0 and not preventive_only:
        if random.random() < 0.9:
            copay_paid = plan["PrimaryCareCopay"]
            add_pay(pid, d, copay_paid, "Patient", "Copay",
                    wchoice([("Credit/Debit Card", 0.7), ("Cash", 0.12), ("HSA/FSA Card", 0.18)]),
                    random.choice(front_desk[m["loc"]]), enc=eid)
    if not prim:
        # self-pay: 30% prompt-pay discount, pay part at checkout, statement for rest
        due = money(total * 0.70)
        upfront = money(min(due, random.choice([50, 75, 100, due])))
        add_pay(pid, d, upfront, "Patient", "Self-Pay", wchoice([("Credit/Debit Card", 0.7), ("Cash", 0.3)]),
                random.choice(front_desk[m["loc"]]), enc=eid)
        if due - upfront > 0.01:
            sd = d + timedelta(days=random.randint(3, 10))
            if sd < TODAY:
                add_statement(pid, eid, sd, due - upfront)
        continue
    if submit >= TODAY:
        submit = None
    cid = f"C{cseq['clm']:05d}"; cseq["clm"] += 1
    payer = payer_by_id[plan["PayerID"]]
    clm = dict(ClaimID=cid, EncounterID=eid, PolicyID=prim["PolicyID"], ClaimSequence="Primary",
               SubmittedByEmployeeID=coder if submit else None, SubmissionDate=submit, TotalBilled=None,
               AllowedAmount=None, InsurerPaidAmount=None, PatientResponsibility=None,
               ClaimStatus="Ready to Submit" if submit is None else "Submitted", DenialReason=None, AdjudicationDate=None)
    CLAIM.append(clm)
    if submit is None:
        continue
    adj = submit + timedelta(days=max(7, int(random.gauss(payer["AvgDaysToPay"], 5))))
    if adj >= TODAY:
        clm["ClaimStatus"] = "Pending"
        continue
    clm["AdjudicationDate"] = adj
    deny = None
    if stale is not None:
        deny = DENIALS[0]
    elif m["verified"] == "N" and random.random() < 0.4:
        deny = "Invalid member ID / eligibility not verified"
    elif random.random() < 0.06:
        cpts = {x["CPTCode"] for x in svc_by_enc[eid]}
        opts = ["Duplicate claim", "Diagnosis does not support service"]
        if cpts & {"71046", "73610", "73562"}: opts.append("Prior authorization required")
        if any(x["Modifier"] for x in svc_by_enc[eid]): opts.append("Missing or invalid modifier")
        deny = random.choice(opts)
    if deny:
        clm.update(ClaimStatus="Denied", DenialReason=deny, AllowedAmount=0, InsurerPaidAmount=0, PatientResponsibility=0)
        continue
    allowed = money(total * ALLOWED_FACTOR[plan["PayerID"]])
    if preventive_only:
        resp = 0.0
    elif plan["PlanType"] == "HDHP":
        resp = allowed if d.month <= 6 else money(allowed * plan["CoinsuranceRate"])
    elif plan["PlanType"] == "Medicare FFS":
        resp = money(allowed * 0.20)
    elif plan["PrimaryCareCopay"] > 0:
        resp = min(allowed, plan["PrimaryCareCopay"] + (money((allowed - plan["PrimaryCareCopay"]) * plan["CoinsuranceRate"])
                                                         if random.random() < 0.15 else 0))
    else:
        resp = 0.0
    resp = money(resp)
    paid = money(allowed - resp)
    clm.update(ClaimStatus="Paid", AllowedAmount=allowed, InsurerPaidAmount=paid, PatientResponsibility=resp)
    if paid > 0:
        add_pay(pid, adj, paid, "Insurance", "Insurance Payment", wchoice([("EFT", 0.85), ("Check", 0.15)]),
                random.choice(billers), claim=cid)
    remaining = resp - copay_paid
    # secondary claim (e.g., Medicare + Medigap / Medicaid) covers the remaining patient share
    sec = [p for p in pols if p["CoverageRank"] == "Secondary"]
    if sec and remaining > 0.01:
        s_sub = adj + timedelta(days=random.randint(1, 4))
        cid2 = f"C{cseq['clm']:05d}"; cseq["clm"] += 1
        s_plan = plan_by_id[sec[0]["PlanID"]]
        s_adj = s_sub + timedelta(days=max(7, int(random.gauss(payer_by_id[s_plan["PayerID"]]["AvgDaysToPay"], 4))))
        c2 = dict(ClaimID=cid2, EncounterID=eid, PolicyID=sec[0]["PolicyID"], ClaimSequence="Secondary",
                  SubmittedByEmployeeID=random.choice(billers), SubmissionDate=s_sub, TotalBilled=None,
                  AllowedAmount=money(remaining), InsurerPaidAmount=None, PatientResponsibility=None,
                  ClaimStatus="Pending", DenialReason=None, AdjudicationDate=None)
        if s_sub >= TODAY:
            c2.update(SubmissionDate=None, SubmittedByEmployeeID=None, ClaimStatus="Ready to Submit", AllowedAmount=None)
        elif s_adj < TODAY:
            c2.update(ClaimStatus="Paid", InsurerPaidAmount=money(remaining), PatientResponsibility=0, AdjudicationDate=s_adj)
            add_pay(pid, s_adj, remaining, "Insurance", "Insurance Payment", "EFT", random.choice(billers), claim=cid2)
        CLAIM.append(c2)
        remaining = 0
    if remaining > 0.01:
        sd = adj + timedelta(days=random.randint(3, 10))
        if sd < TODAY:
            add_statement(pid, eid, sd, remaining)

T["CLAIM"], T["PAYMENT"], T["PATIENT_STATEMENT"] = CLAIM, PAY, STMT

# ---------------------------------------------------------------- AUDIT LOG (Oct 1 - Nov 15, 2026 sample window)
AUD = []
WIN0, WIN1 = datetime(2026, 10, 1), datetime(2026, 11, 16)
ws = {a["EmployeeID"]: a["WorkstationID"] for a in ADM}
def wsid(emp, loc="L01"):
    return ws.get(emp) or f"{emp_by_id[emp]['PrimaryLocationID']}-EXAM-{random.randint(1, 12):02d}"
def log(ts, emp, pid, action, rtype, rid, result="Granted"):
    if WIN0 <= ts < WIN1 and emp:
        AUD.append(dict(EventTimestamp=ts, EmployeeID=emp, PatientID=pid, ActionType=action, RecordType=rtype,
                        RecordID=rid, Workstation=wsid(emp), AccessResult=result))

for a in APPT:
    bt = datetime.combine(a["BookedDate"], time(random.randint(8, 16), random.randint(0, 59)))
    if a["BookedByEmployeeID"]:
        log(bt, a["BookedByEmployeeID"], a["PatientID"], "Create", "Appointment", a["AppointmentID"])
appt_by_id = {a["AppointmentID"]: a for a in APPT}
for e in ENC:
    a = appt_by_id[e["AppointmentID"]]
    pid = a["PatientID"]
    log(e["CheckInTime"], e["VerifiedByEmployeeID"], pid, "View", "Demographics", pid)
    log(e["CheckInTime"] + timedelta(minutes=2), e["VerifiedByEmployeeID"], pid, "Update", "Insurance", pid)
    if e["VitalsTakenByID"]:
        log(e["RoomedTime"] + timedelta(minutes=3), e["VitalsTakenByID"], pid, "Create", "Vitals", e["EncounterID"])
    log(e["RoomedTime"] + timedelta(minutes=8), a["ProviderID"], pid, "View", "Chart", pid)
    log(e["CheckOutTime"] + timedelta(minutes=random.randint(5, 240)), a["ProviderID"], pid, "Update", "Encounter Note", e["EncounterID"])
    if random.random() < 0.03:  # front desk tries to open clinical note -> blocked by role
        log(e["CheckOutTime"] + timedelta(minutes=random.randint(1, 30)), e["VerifiedByEmployeeID"], pid, "View", "Encounter Note",
            e["EncounterID"], "Denied")
for o in ORD:
    m = enc_meta[o["EncounterID"]]
    log(o["OrderDateTime"], o["OrderingProviderID"], m["pid"], "Create", "Order", o["OrderID"])
    if o["ResultDateTime"]:
        log(o["ResultDateTime"] + timedelta(minutes=random.randint(30, 600)), o["OrderingProviderID"], m["pid"], "View", "Result", o["OrderID"])
for r in RX:
    m = enc_meta[r["EncounterID"]]
    log(datetime.combine(r["DatePrescribed"], time(random.randint(9, 17), random.randint(0, 59))), r["PrescriberID"], m["pid"],
        "Create", "Prescription", r["PrescriptionID"])
for r in REF:
    m = enc_meta[r["EncounterID"]]
    log(datetime.combine(r["ReferralDate"], time(random.randint(9, 17), random.randint(0, 59))), r["ReferringProviderID"], m["pid"],
        "Create", "Referral", r["ReferralID"])
for c in CLAIM:
    if c["SubmissionDate"]:
        m = enc_meta[c["EncounterID"]]
        t0 = datetime.combine(c["SubmissionDate"], time(random.randint(8, 16), random.randint(0, 59)))
        log(t0 - timedelta(minutes=20), c["SubmittedByEmployeeID"], m["pid"], "View", "Encounter Note", c["EncounterID"])
        log(t0, c["SubmittedByEmployeeID"], m["pid"], "Create", "Claim", c["ClaimID"])
for p in PAY:
    if p["PaymentSource"] == "Insurance":
        log(datetime.combine(p["PostedDate"], time(random.randint(8, 16), random.randint(0, 59))), p["PostedByEmployeeID"],
            p["PatientID"], "Create", "Payment", p["PaymentID"])
# privacy officer periodic audit-log reviews and an export
for dday in range(0, 46, 7):
    ts = WIN0 + timedelta(days=dday, hours=10)
    AUD.append(dict(EventTimestamp=ts, EmployeeID=privacy_officer, PatientID=None, ActionType="View", RecordType="Audit Log",
                    RecordID=None, Workstation=wsid(privacy_officer), AccessResult="Granted"))
AUD.sort(key=lambda r: r["EventTimestamp"])
for i, r in enumerate(AUD, 1):
    r_ = {"AuditID": f"AU{i:06d}"}; r_.update(r); AUD[i - 1] = r_
T["AUDIT_LOG"] = AUD

with open(sys.argv[1], "wb") as f:
    pickle.dump(T, f)
for k, v in T.items():
    print(f"{k:22s} {len(v):6d}")
