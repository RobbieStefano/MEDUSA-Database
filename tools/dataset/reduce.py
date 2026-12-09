"""Scale MEDUSA down to the patient visit cycle (no insurance, meds, orders, referrals, audit)."""
import pickle, random, sys
from datetime import date, datetime, timedelta
random.seed(536)
T = pickle.load(open("data.pkl", "rb"))
TODAY = date(2026, 11, 16)
N_PAT = 100

def pick(row, cols, rename=None):
    rename = rename or {}
    return {rename.get(c, c): row[c] for c in cols}

# --- patients: sample 100 who had at least one appointment
appt_pats = sorted({a["PatientID"] for a in T["APPOINTMENT"]})
pats = set(random.sample(appt_pats, N_PAT))
APPT = [a for a in T["APPOINTMENT"] if a["PatientID"] in pats]
appt_ids = {a["AppointmentID"] for a in APPT}
ENC = [e for e in T["ENCOUNTER"] if e["AppointmentID"] in appt_ids]
enc_ids = {e["EncounterID"] for e in ENC}
EDX = [x for x in T["ENCOUNTER_DIAGNOSIS"] if x["EncounterID"] in enc_ids]
ESV = [x for x in T["ENCOUNTER_SERVICE"] if x["EncounterID"] in enc_ids]

# renumber IDs so they run without gaps
amap = {a["AppointmentID"]: f"A{i:04d}" for i, a in enumerate(sorted(APPT, key=lambda a: a["ScheduledStart"]), 1)}
emap = {}
appt_of = {e["AppointmentID"]: e for e in ENC}
for a in sorted(APPT, key=lambda a: a["ScheduledStart"]):
    if a["AppointmentID"] in appt_of:
        emap[appt_of[a["AppointmentID"]]["EncounterID"]] = f"ENC{len(emap)+1:04d}"

admin = {r["EmployeeID"]: r["AdminRole"] for r in T["ADMIN_STAFF"]}
emp = {e["EmployeeID"]: e for e in T["EMPLOYEE"]}
front = [e for e, r in admin.items() if r.startswith("Front Desk")]
billing = [e for e, r in admin.items() if r.startswith("Billing")]

# --- tables
PATIENT = [pick(p, ["PatientID","FirstName","LastName","DateOfBirth","Sex","Phone","Email","Street","City","State","Zip",
                    "PreferredLocationID","PCPProviderID","RegistrationDate"]) for p in T["PATIENT"] if p["PatientID"] in pats]

APPOINTMENT = []
for a in sorted(APPT, key=lambda a: a["ScheduledStart"]):
    r = pick(a, ["AppointmentID","PatientID","ProviderID","LocationID","ScheduledStart","DurationMin","VisitType","VisitMode",
                 "ReasonForVisit","BookingChannel","BookedByEmployeeID","BookedDate","AppointmentStatus","CancellationReason"])
    r["AppointmentID"] = amap[r["AppointmentID"]]
    APPOINTMENT.append(r)
appt_by = {a["AppointmentID"]: a for a in APPT}

ENCOUNTER = []
for e in sorted(ENC, key=lambda e: emap[e["EncounterID"]]):
    a = appt_by[e["AppointmentID"]]
    r = {"EncounterID": emap[e["EncounterID"]], "AppointmentID": amap[e["AppointmentID"]],
         "CheckedInByID": e["VerifiedByEmployeeID"]}
    r.update(pick(e, ["CheckInTime","RoomedTime","CheckOutTime","VitalsTakenByID","HeightIn","WeightLb","BPSystolic","BPDiastolic",
                      "HeartRate","TempF","ChiefComplaint","EncounterStatus","FollowUpWeeks"]))
    # move CheckedInByID after CheckInTime
    r = {k: r[k] for k in ["EncounterID","AppointmentID","CheckInTime","CheckedInByID","RoomedTime","VitalsTakenByID","HeightIn","WeightLb",
                          "BPSystolic","BPDiastolic","HeartRate","TempF","ChiefComplaint","CheckOutTime","EncounterStatus","FollowUpWeeks"]}
    ENCOUNTER.append(r)

ENCOUNTER_DIAGNOSIS = sorted([dict(EncounterID=emap[x["EncounterID"]], ICD10Code=x["ICD10Code"], DiagnosisRank=x["DiagnosisRank"]) for x in EDX],
                             key=lambda r: (r["EncounterID"], r["DiagnosisRank"]))
ENCOUNTER_SERVICE = sorted([dict(EncounterID=emap[x["EncounterID"]], LineNumber=x["LineNumber"], CPTCode=x["CPTCode"], Units=x["Units"],
                                 LinkedICD10Code=x["LinkedICD10Code"], ChargeAmount=None) for x in ESV],
                           key=lambda r: (r["EncounterID"], r["LineNumber"]))

used_dx = {r["ICD10Code"] for r in ENCOUNTER_DIAGNOSIS} | {r["LinkedICD10Code"] for r in ENCOUNTER_SERVICE if r["LinkedICD10Code"]}
used_cpt = {r["CPTCode"] for r in ENCOUNTER_SERVICE}
DIAGNOSIS_CODE = [r for r in T["DIAGNOSIS_CODE"] if r["ICD10Code"] in used_dx]
PROCEDURE_CODE = [r for r in T["PROCEDURE_CODE"] if r["CPTCode"] in used_cpt]
fee = {r["CPTCode"]: r["StandardFee"] for r in PROCEDURE_CODE}

# --- payments: patient pays at checkout (no insurance in scope)
PAYMENT = []
enc_rows = {r["EncounterID"]: r for r in ENCOUNTER}
new_appt = {a["AppointmentID"]: a for a in APPOINTMENT}
totals = {}
for s in ENCOUNTER_SERVICE:
    totals[s["EncounterID"]] = totals.get(s["EncounterID"], 0) + fee[s["CPTCode"]] * s["Units"]
def add_pay(eid, when, amt, method, by):
    PAYMENT.append(dict(PaymentID=f"PAY{len(PAYMENT)+1:04d}", EncounterID=eid, PaymentDate=when, Amount=round(amt, 2),
                        PaymentMethod=method, ReceivedByEmployeeID=by))
for eid in sorted(totals):
    e = enc_rows[eid]; a = new_appt[e["AppointmentID"]]; tot = totals[eid]
    d = e["CheckOutTime"].date()
    tele = a["VisitMode"] == "Telehealth"
    desk = e["CheckedInByID"] if e["CheckedInByID"] in front else random.choice(front)
    r = random.random()
    recent = (TODAY - d).days <= 30
    if r < 0.72:          # paid in full at checkout
        if tele: add_pay(eid, d + timedelta(days=random.randint(0, 3)), tot, "Online", random.choice(billing))
        else: add_pay(eid, d, tot, random.choice(["Card"]*6 + ["Cash"]*2 + ["Check"]), desk)
    elif r < 0.90:        # partial at checkout, balance later
        part = round(tot * random.choice([0.25, 0.4, 0.5]), 2)
        add_pay(eid, d, part, "Card" if not tele else "Online", desk if not tele else random.choice(billing))
        later = d + timedelta(days=random.randint(14, 45))
        if later <= TODAY and not recent:
            add_pay(eid, later, tot - part, random.choice(["Online", "Check", "Card"]), random.choice(billing))
    # else: nothing paid yet (open balance)

# --- staff actually involved in the visit cycle (+ supervisors)
need = set()
for p in PATIENT: need.add(p["PCPProviderID"])
for a in APPOINTMENT: need |= {a["ProviderID"], a["BookedByEmployeeID"]}
for e in ENCOUNTER: need |= {e["CheckedInByID"], e["VitalsTakenByID"]}
for p in PAYMENT: need.add(p["ReceivedByEmployeeID"])
need.discard(None)
prov = {r["EmployeeID"]: r for r in T["PROVIDER"]}
changed = True
while changed:
    changed = False
    for x in list(need):
        for s in (emp[x]["SupervisorID"], prov.get(x, {}).get("SupervisingPhysicianID")):
            if s and s not in need: need.add(s); changed = True
EMPLOYEE = [pick(emp[x], ["EmployeeID","FirstName","LastName","JobTitle","EmployeeType","HireDate","WorkPhone","PrimaryLocationID","SupervisorID"])
            for x in sorted(emp)]
PROVIDER = [pick(prov[x], ["EmployeeID","ProviderType","Credential","Specialty","NPI","SupervisingPhysicianID","AcceptingNewPatients"])
            for x in sorted(prov)]

# --- provider second-level subtypes (NP / PA specific attributes, mock values)
rng = random.Random(7)
cert = {"Family Medicine": ("FNP-BC", "ANCC"), "Pediatrics": ("CPNP-PC", "PNCB"), "Internal Medicine": ("AGPCNP-BC", "ANCC")}
NURSE_PRACTITIONER, PHYSICIAN_ASSISTANT = [], []
for p in PROVIDER:
    exp = date(rng.choice([2027, 2028, 2029, 2030]), rng.randint(1, 12), 28)
    if p["ProviderType"] == "Nurse Practitioner":
        c, body = cert[p["Specialty"]]
        if c == "FNP-BC" and rng.random() < 0.5: c, body = "FNP-C", "AANPCB"
        NURSE_PRACTITIONER.append(dict(EmployeeID=p["EmployeeID"], NPCertification=c, CertifyingBody=body,
                                       RNLicenseNo=f"RN.{rng.randint(300000, 499999)}", CertExpirationDate=exp))
    elif p["ProviderType"] == "Physician Assistant":
        PHYSICIAN_ASSISTANT.append(dict(EmployeeID=p["EmployeeID"], NCCPACertNo=str(rng.randint(1100000, 1199999)),
                                        PALicenseNo=f"PA.{rng.randint(10000, 19999)}", CertExpirationDate=exp))
LOCATION = [pick(l, ["LocationID","LocationName","LocationType","Street","City","State","Zip","Phone","WeekdayHours","SaturdayHours"]) for l in T["LOCATION"]]

OUT = dict(LOCATION=LOCATION, EMPLOYEE=EMPLOYEE, PROVIDER=PROVIDER, NURSE_PRACTITIONER=NURSE_PRACTITIONER, PHYSICIAN_ASSISTANT=PHYSICIAN_ASSISTANT, PATIENT=PATIENT, APPOINTMENT=APPOINTMENT, ENCOUNTER=ENCOUNTER,
           DIAGNOSIS_CODE=DIAGNOSIS_CODE, ENCOUNTER_DIAGNOSIS=ENCOUNTER_DIAGNOSIS, PROCEDURE_CODE=PROCEDURE_CODE,
           ENCOUNTER_SERVICE=ENCOUNTER_SERVICE, PAYMENT=PAYMENT)
pickle.dump(OUT, open("small.pkl", "wb"))
for k, v in OUT.items(): print(f"{k:22}{len(v)}")
import collections
print(collections.Counter(a["AppointmentStatus"] for a in APPOINTMENT))
print(collections.Counter(e["EmployeeType"] for e in EMPLOYEE))
print("open balances:", sum(1 for e in totals if round(sum(p["Amount"] for p in PAYMENT if p["EncounterID"]==e),2) < round(totals[e],2)))
