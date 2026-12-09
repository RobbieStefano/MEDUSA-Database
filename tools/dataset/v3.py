"""Align the visit-cycle dataset with the 63 Business Rules (BR-01..BR-63)."""
import pickle, random, collections as C
from datetime import timedelta
random.seed(63)
T = pickle.load(open("small.pkl", "rb"))
pick = lambda r, cols, ren={}: {ren.get(c, c): r[c] for c in cols}
E = {e["EmployeeID"]: e for e in T["EMPLOYEE"]}
P = {p["EmployeeID"]: p for p in T["PROVIDER"]}

LOCATION = [pick(l, ["LocationID","LocationName","Street","City","State","Zip","Phone","WeekdayHours","SaturdayHours"]) for l in T["LOCATION"]]
for l in LOCATION:                       # BR-39: blank SaturdayHours = closed
    if l["SaturdayHours"] == "Closed": l["SaturdayHours"] = None
EMPLOYEE = [pick(e, ["EmployeeID","FirstName","LastName","JobTitle","EmployeeType","HireDate","PrimaryLocationID","SupervisorID"], {"PrimaryLocationID":"LocationID"}) for e in T["EMPLOYEE"]]
PROVIDER = [pick(p, ["EmployeeID","ProviderType","Specialty","NPI","AcceptingNewPatients"]) for p in T["PROVIDER"]]
NURSE_PRACTITIONER = [dict(EmployeeID=n["EmployeeID"], CollaboratingPhysicianID=P[n["EmployeeID"]]["SupervisingPhysicianID"],
                           **{k: n[k] for k in ["NPCertification","CertifyingBody","RNLicenseNo","CertExpirationDate"]}) for n in T["NURSE_PRACTITIONER"]]
PHYSICIAN_ASSISTANT = [dict(EmployeeID=a["EmployeeID"], CollaboratingPhysicianID=P[a["EmployeeID"]]["SupervisingPhysicianID"],
                            **{k: a[k] for k in ["NCCPACertNo","PALicenseNo","CertExpirationDate"]}) for a in T["PHYSICIAN_ASSISTANT"]]

# BR-09: every PCP must be a provider accepting new patients -> reassign within the same specialty
accepting = C.defaultdict(list)
for p in PROVIDER:
    if p["AcceptingNewPatients"] == "Y": accepting[p["Specialty"]].append(p["EmployeeID"])
PATIENT = []
rr = C.Counter()
for p in T["PATIENT"]:
    q = dict(p)
    if P[q["PCPProviderID"]]["AcceptingNewPatients"] == "N":
        pool = accepting[P[q["PCPProviderID"]]["Specialty"]]
        q["PCPProviderID"] = pool[rr[tuple(pool)] % len(pool)]; rr[tuple(pool)] += 1
    PATIENT.append(q)
pref = {p["PatientID"]: p["PreferredLocationID"] for p in PATIENT}

def in_hours(start, mins, loc):          # BR-16
    end = start + timedelta(minutes=mins); wd = start.weekday(); h = lambda d: d.hour + d.minute / 60
    if loc == "L01": return wd < 5 and h(start) >= 8 and h(end) <= 17
    return (wd < 5 and h(start) >= 10 and h(end) <= 20) or (wd == 5 and h(start) >= 9 and h(end) <= 13)
desk = C.defaultdict(list)
for e in EMPLOYEE:
    if e["EmployeeType"] == "Administrative" and e["JobTitle"].startswith("Front Desk"): desk[e["LocationID"]].append(e["EmployeeID"])
APPOINTMENT = []
moved = C.Counter()
shift = {}
for a in T["APPOINTMENT"]:
    q = pick(a, ["AppointmentID","PatientID","ProviderID","LocationID","BookedByEmployeeID","BookedDate","ScheduledStart","DurationMin","VisitType","ReasonForVisit","AppointmentStatus","CancellationReason"], {"BookedByEmployeeID":"ScheduledByID"})
    if q["LocationID"] is None:          # BR-11: every appointment has a hosting location (former telehealth)
        q["LocationID"] = pref[q["PatientID"]] if in_hours(q["ScheduledStart"], q["DurationMin"], pref[q["PatientID"]]) else ("L02" if pref[q["PatientID"]] == "L01" else "L01"); moved["telehealth->loc"] += 1
    if not in_hours(q["ScheduledStart"], q["DurationMin"], q["LocationID"]):
        other = "L02" if q["LocationID"] == "L01" else "L01"
        if in_hours(q["ScheduledStart"], q["DurationMin"], other): q["LocationID"] = other; moved["switched loc"] += 1
        else:
            st = q["ScheduledStart"]; close = st.replace(hour=13 if st.weekday() == 5 else (20 if q["LocationID"] == "L02" else 17), minute=0)
            shift[q["AppointmentID"]] = close - timedelta(minutes=q["DurationMin"]) - st
            q["ScheduledStart"] = st + shift[q["AppointmentID"]]; moved["retimed"] += 1
    if q["ScheduledByID"] is None:       # BR-12: scheduled by exactly one administrative staff member
        q["ScheduledByID"] = random.choice(desk[q["LocationID"]]); moved["booker added"] += 1
    APPOINTMENT.append(q)
appt = {a["AppointmentID"]: a for a in APPOINTMENT}

ENCOUNTER = []
for e in T["ENCOUNTER"]:
    a = appt[e["AppointmentID"]]
    q = dict(EncounterID=e["EncounterID"], AppointmentID=e["AppointmentID"], PatientID=a["PatientID"], ProviderID=a["ProviderID"],
             CheckedInByID=e["CheckedInByID"], VitalsTakenByID=e["VitalsTakenByID"], CheckInTime=e["CheckInTime"], RoomedTime=e["RoomedTime"],
             CheckOutTime=e["CheckOutTime"], HeightIn=e["HeightIn"], WeightLb=e["WeightLb"], BPSystolic=e["BPSystolic"], BPDiastolic=e["BPDiastolic"],
             HeartRate=e["HeartRate"], TempF=e["TempF"], ChiefComplaint=e["ChiefComplaint"], EncounterStatus="Complete", FollowUpWeeks=e["FollowUpWeeks"])
    d = shift.get(e["AppointmentID"])
    if d:
        for k in ("CheckInTime", "RoomedTime", "CheckOutTime"): q[k] = q[k] + d
    if not q["CheckInTime"] < q["RoomedTime"]: q["RoomedTime"] = q["CheckInTime"] + timedelta(minutes=random.randint(3, 8)); moved["roomed fixed"] += 1   # BR-34
    assert q["RoomedTime"] < q["CheckOutTime"]
    ENCOUNTER.append(q)

ENCOUNTER_DIAGNOSIS = T["ENCOUNTER_DIAGNOSIS"]
dx = C.defaultdict(list)
for d in sorted(ENCOUNTER_DIAGNOSIS, key=lambda d: d["DiagnosisRank"]): dx[d["EncounterID"]].append(d["ICD10Code"])
ENCOUNTER_SERVICE = [pick(s, ["EncounterID","LineNumber","CPTCode","Units","ChargeAmount"]) for s in T["ENCOUNTER_SERVICE"]]
SERVICE_JUSTIFICATION = []               # BR-62/63: M:N, code must be on the same encounter
for s in T["ENCOUNTER_SERVICE"]:
    code = s["LinkedICD10Code"] if s["LinkedICD10Code"] in dx[s["EncounterID"]] else dx[s["EncounterID"]][0]
    if code != s["LinkedICD10Code"]: moved["justification fixed"] += 1
    SERVICE_JUSTIFICATION.append(dict(EncounterID=s["EncounterID"], LineNumber=s["LineNumber"], ICD10Code=code))

OUT = dict(LOCATION=LOCATION, EMPLOYEE=EMPLOYEE, PROVIDER=PROVIDER, NURSE_PRACTITIONER=NURSE_PRACTITIONER, PHYSICIAN_ASSISTANT=PHYSICIAN_ASSISTANT,
           PATIENT=PATIENT, APPOINTMENT=APPOINTMENT, ENCOUNTER=ENCOUNTER, DIAGNOSIS_CODE=T["DIAGNOSIS_CODE"], ENCOUNTER_DIAGNOSIS=ENCOUNTER_DIAGNOSIS,
           PROCEDURE_CODE=T["PROCEDURE_CODE"], ENCOUNTER_SERVICE=ENCOUNTER_SERVICE, SERVICE_JUSTIFICATION=SERVICE_JUSTIFICATION, PAYMENT=T["PAYMENT"])
pickle.dump(OUT, open("v3.pkl", "wb"))
print({k: len(v) for k, v in OUT.items()}); print(dict(moved)); print("PCP reassigned:", sum(rr.values()))
