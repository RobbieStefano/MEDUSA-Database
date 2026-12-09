"""Add insurance, claims/billing, booking channel and NEW / CHRONIC CARE patient subtypes back to the dataset."""
import pickle, random, collections as C
from datetime import date, timedelta
from maps import maps
random.seed(64)
T, pats, amap, emap = maps()
V = pickle.load(open("v4.pkl", "rb"))
TODAY = date(2026, 11, 16)
inv_a = {v: k for k, v in amap.items()}
OA = {a["AppointmentID"]: a for a in T["APPOINTMENT"]}
OE = {e["EncounterID"]: e for e in T["ENCOUNTER"]}
DXA = {d["ICD10Code"]: d for d in T["DIAGNOSIS_CODE"]}
encs = set(emap)

# ---------------- APPOINTMENT: restore BookingChannel (proposal: booked by phone or portal)
APPOINTMENT = []
for a in V["APPOINTMENT"]:
    q = {}
    for k, v in a.items():
        q[k] = v
        if k == "BookedDate": q["BookingChannel"] = OA[inv_a[a["AppointmentID"]]]["BookingChannel"]
    APPOINTMENT.append(q)

# ---------------- ENCOUNTER: restore InsuranceVerified (front desk verifies coverage at check-in)
inv_e = {v: k for k, v in emap.items()}
ENCOUNTER = []
for e in V["ENCOUNTER"]:
    q = {}
    for k, v in e.items():
        q[k] = v
        if k == "VitalsEmployeeID": q["InsuranceVerified"] = OE[inv_e[e["EncounterID"]]]["InsuranceVerified"]
    ENCOUNTER.append(q)
enc = {e["EncounterID"]: e for e in ENCOUNTER}

# ---------------- patient subtypes
reg = {p["PatientID"]: p["RegistrationDate"] for p in V["PATIENT"]}
first_done = {}
for e in sorted(ENCOUNTER, key=lambda e: e["CheckInTime"]): first_done.setdefault(e["PatientID"], e["CheckInTime"].date())
new_ids = sorted(p for p in reg if (TODAY - reg[p]).days <= 365)
src = ["Physician referral", "Insurance directory", "Family or friend", "Clinic website", "Walk-in"]
NEW_PATIENT = [dict(PatientID=p, FirstVisitDate=first_done.get(p), ReferralSource=random.choice(src)) for p in new_ids]

interval = {"E11": 12, "I10": 12, "E66": 12, "R73": 26, "E78": 26, "J45": 26, "E03": 26, "K21": 26, "F41": 8, "F32": 8, "M17": 26}
prio = ["E11", "I10", "J45", "E78", "E03", "F32", "F41", "R73", "E66", "K21", "M17"]
probs = C.defaultdict(list)
for r in T["PATIENT_PROBLEM"]:
    if r["PatientID"] in pats and r["ProblemStatus"] == "Active" and DXA[r["ICD10Code"]]["IsChronic"] == "Y": probs[r["PatientID"]].append(r)
CHRONIC_CARE_PATIENT = []
for p in sorted(probs):
    r = sorted(probs[p], key=lambda r: (prio.index(r["ICD10Code"][:3]) if r["ICD10Code"][:3] in prio else 99, r["OnsetDate"]))[0]
    CHRONIC_CARE_PATIENT.append(dict(PatientID=p, ICD10Code=r["ICD10Code"], CarePlanStartDate=max(r["OnsetDate"], reg[p]),
                                     FollowUpIntervalWeeks=interval.get(r["ICD10Code"][:3], 26)))
new_set = set(new_ids); chr_set = {c["PatientID"] for c in CHRONIC_CARE_PATIENT}
PATIENT = []
for p in V["PATIENT"]:
    q = dict(p); q["IsNewPatient"] = "Y" if p["PatientID"] in new_set else "N"; q["IsChronicCare"] = "Y" if p["PatientID"] in chr_set else "N"
    PATIENT.append(q)
DIAGNOSIS_CODE = list(V["DIAGNOSIS_CODE"])
have = {d["ICD10Code"] for d in DIAGNOSIS_CODE}
for c in CHRONIC_CARE_PATIENT:
    if c["ICD10Code"] not in have: DIAGNOSIS_CODE.append(dict(DXA[c["ICD10Code"]])); have.add(c["ICD10Code"])
DIAGNOSIS_CODE.sort(key=lambda d: d["ICD10Code"])

# ---------------- insurance
PAYER = [dict(PayerID=p["PayerID"], PayerName=p["PayerName"], PayerType=p["PayerType"], ClaimsPhone=p["ClaimsPhone"]) for p in T["PAYER"]]
INSURANCE_PLAN = [{k: p[k] for k in ["PlanID","PayerID","PlanName","PlanType","PrimaryCareCopay","AnnualDeductible","CoinsuranceRate"]} for p in T["INSURANCE_PLAN"]]
PI = sorted([r for r in T["PATIENT_INSURANCE"] if r["PatientID"] in pats], key=lambda r: (r["PatientID"], r["CoverageRank"] != "Primary", r["EffectiveDate"]))
pol_map = {r["PolicyID"]: f"POL{i:03d}" for i, r in enumerate(PI, 1)}
PATIENT_INSURANCE = [dict(PolicyID=pol_map[r["PolicyID"]], PatientID=r["PatientID"], PlanID=r["PlanID"], MemberID=r["MemberID"], GroupNumber=r["GroupNumber"],
                          CoverageRank=r["CoverageRank"], SubscriberRelationship=r["SubscriberRelationship"], EffectiveDate=r["EffectiveDate"],
                          TerminationDate=r["TerminationDate"]) for r in PI]

# ---------------- claims, statements, payments
CL = sorted([r for r in T["CLAIM"] if r["EncounterID"] in encs], key=lambda c: (emap[c["EncounterID"]], c["ClaimSequence"] != "Primary"))
cl_map = {c["ClaimID"]: f"CLM{i:04d}" for i, c in enumerate(CL, 1)}
CLAIM = [dict(ClaimID=cl_map[c["ClaimID"]], EncounterID=emap[c["EncounterID"]], PolicyID=pol_map[c["PolicyID"]], EmployeeID=c["SubmittedByEmployeeID"],
              ClaimSequence=c["ClaimSequence"], SubmissionDate=c["SubmissionDate"], TotalBilled=None, AllowedAmount=c["AllowedAmount"],
              InsurerPaidAmount=c["InsurerPaidAmount"], PatientResponsibility=c["PatientResponsibility"], ClaimStatus=c["ClaimStatus"],
              DenialReason=c["DenialReason"], AdjudicationDate=c["AdjudicationDate"]) for c in CL]
STs = sorted([r for r in T["PATIENT_STATEMENT"] if r["EncounterID"] in encs], key=lambda s: (s["StatementDate"], emap[s["EncounterID"]]))
st_map = {s["StatementID"]: f"ST{i:03d}" for i, s in enumerate(STs, 1)}
PATIENT_STATEMENT = [dict(StatementID=st_map[s["StatementID"]], EncounterID=emap[s["EncounterID"]], StatementDate=s["StatementDate"], AmountDue=s["AmountDue"],
                          DueDate=s["DueDate"], StatementStatus=s["StatementStatus"]) for s in STs]
oc = {c["ClaimID"]: c for c in CL}; os_ = {s["StatementID"]: s for s in STs}
PY = [r for r in T["PAYMENT"] if r["EncounterID"] in encs or r["ClaimID"] in cl_map or r["StatementID"] in st_map]
PY.sort(key=lambda p: (p["PaymentDate"], p["PaymentID"]))
method = {"Credit/Debit Card": "Card", "HSA/FSA Card": "HSA/FSA Card", "Patient Portal": "Online", "EFT": "EFT", "Check": "Check", "Cash": "Cash"}
PAYMENT = []
for i, p in enumerate(PY, 1):
    oe = p["EncounterID"] or (oc[p["ClaimID"]]["EncounterID"] if p["ClaimID"] else os_[p["StatementID"]]["EncounterID"])
    PAYMENT.append(dict(PaymentID=f"PAY{i:04d}", EncounterID=emap[oe], ClaimID=cl_map.get(p["ClaimID"]), StatementID=st_map.get(p["StatementID"]),
                        PaymentDate=p["PaymentDate"], PaymentSource=p["PaymentSource"], PaymentMethod=method[p["PaymentMethod"]], Amount=p["Amount"],
                        EmployeeID=p["PostedByEmployeeID"]))

OUT = dict(V)
OUT.update(PATIENT=PATIENT, NEW_PATIENT=NEW_PATIENT, CHRONIC_CARE_PATIENT=CHRONIC_CARE_PATIENT, APPOINTMENT=APPOINTMENT, ENCOUNTER=ENCOUNTER,
           DIAGNOSIS_CODE=DIAGNOSIS_CODE, PAYER=PAYER, INSURANCE_PLAN=INSURANCE_PLAN, PATIENT_INSURANCE=PATIENT_INSURANCE, CLAIM=CLAIM,
           PATIENT_STATEMENT=PATIENT_STATEMENT, PAYMENT=PAYMENT)
pickle.dump(OUT, open("v5.pkl", "wb"))
for k, v in OUT.items(): print(f"{k:22}{len(v)}")
