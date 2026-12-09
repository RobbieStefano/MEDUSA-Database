import pickle, collections as C
from datetime import date
T = pickle.load(open("v5.pkl", "rb")); TODAY = date(2026, 11, 16)
bad = C.defaultdict(list)
def chk(rule, cond, row): 
    if not cond: bad[rule].append(row)
P = {p["PatientID"]: p for p in T["PATIENT"]}; E = {e["EmployeeID"]: e for e in T["EMPLOYEE"]}
ENC = {e["EncounterID"]: e for e in T["ENCOUNTER"]}; DX = {d["ICD10Code"]: d for d in T["DIAGNOSIS_CODE"]}
POL = {p["PolicyID"]: p for p in T["PATIENT_INSURANCE"]}; PLAN = {p["PlanID"]: p for p in T["INSURANCE_PLAN"]}
CLM = {c["ClaimID"]: c for c in T["CLAIM"]}; STM = {s["StatementID"]: s for s in T["PATIENT_STATEMENT"]}
fee = {p["CPTCode"]: p["StandardFee"] for p in T["PROCEDURE_CODE"]}
charge = C.Counter()
for s in T["ENCOUNTER_SERVICE"]: charge[s["EncounterID"]] += s["Units"] * fee[s["CPTCode"]]
NEW = {n["PatientID"]: n for n in T["NEW_PATIENT"]}; CHR = {c["PatientID"]: c for c in T["CHRONIC_CARE_PATIENT"]}
# subtypes
for p in T["PATIENT"]:
    chk("flag new", (p["IsNewPatient"] == "Y") == (p["PatientID"] in NEW), p["PatientID"])
    chk("flag chronic", (p["IsChronicCare"] == "Y") == (p["PatientID"] in CHR), p["PatientID"])
for n in NEW.values():
    chk("new reg<=12mo", (TODAY - P[n["PatientID"]]["RegistrationDate"]).days <= 365, n)
    chk("first visit>=reg", n["FirstVisitDate"] is None or n["FirstVisitDate"] >= P[n["PatientID"]]["RegistrationDate"], n)
for c in CHR.values():
    chk("chronic code", DX[c["ICD10Code"]]["IsChronic"] == "Y", c)
    chk("careplan>=reg", c["CarePlanStartDate"] >= P[c["PatientID"]]["RegistrationDate"], c)
    chk("interval>0", c["FollowUpIntervalWeeks"] > 0, c)
for a in T["APPOINTMENT"]:
    if a["VisitType"] == "New Patient": chk("NP appt for NEW_PATIENT", a["PatientID"] in NEW, a["AppointmentID"])
    if a["VisitType"] == "Chronic Care": chk("CC appt for CHRONIC", a["PatientID"] in CHR, a["AppointmentID"])
    chk("channel", a["BookingChannel"] in ("Phone", "Patient Portal", "Front Desk"), a)
    chk("past not Scheduled / future only Scheduled or Cancelled", (a["AppointmentStatus"] in ("Scheduled","Cancelled")) if a["ScheduledStart"].date() >= TODAY else a["AppointmentStatus"] != "Scheduled", (a["AppointmentID"], a["ScheduledStart"], a["AppointmentStatus"]))
# patient overlap
by = C.defaultdict(list)
for a in T["APPOINTMENT"]:
    if a["AppointmentStatus"] != "Cancelled": by[a["PatientID"]].append(a)
from datetime import timedelta
for p, L in by.items():
    L.sort(key=lambda a: a["ScheduledStart"])
    for x, y in zip(L, L[1:]): chk("patient overlap", x["ScheduledStart"] + timedelta(minutes=x["DurationMin"]) <= y["ScheduledStart"], (x["AppointmentID"], y["AppointmentID"]))
# insurance
for r in T["PATIENT_INSURANCE"]:
    chk("plan fk", r["PlanID"] in PLAN, r); chk("eff<term", r["TerminationDate"] is None or r["EffectiveDate"] < r["TerminationDate"], r)
    chk("rank", r["CoverageRank"] in ("Primary", "Secondary"), r)
ranks = C.Counter((r["PatientID"], r["CoverageRank"]) for r in T["PATIENT_INSURANCE"] if r["TerminationDate"] is None)
chk("one active per rank", all(v == 1 for v in ranks.values()), ranks.most_common(3))
for (pid, rk) in ranks:
    if rk == "Secondary": chk("secondary needs primary", (pid, "Primary") in ranks, pid)
for r in T["INSURANCE_PLAN"]: chk("plan nums", r["PrimaryCareCopay"] >= 0 and r["AnnualDeductible"] >= 0 and 0 <= r["CoinsuranceRate"] <= 1, r)
# claims
seqs = C.defaultdict(set)
for c in T["CLAIM"]:
    st_ = c["ClaimStatus"]; e = ENC[c["EncounterID"]]; pol = POL[c["PolicyID"]]; d = e["CheckInTime"].date()
    seqs[c["EncounterID"]].add(c["ClaimSequence"])
    chk("claim policy = encounter patient", pol["PatientID"] == e["PatientID"], c["ClaimID"])
    chk("inactive policy => denied", (pol["EffectiveDate"] <= d and (pol["TerminationDate"] is None or d <= pol["TerminationDate"])) or st_ == "Denied", c["ClaimID"])
    chk("seq matches rank", c["ClaimSequence"] == pol["CoverageRank"], c["ClaimID"])
    st = c["ClaimStatus"]
    chk("status", st in ("Ready to Submit", "Submitted", "Pending", "Paid", "Denied"), st)
    if st == "Ready to Submit": chk("RTS no dates", c["SubmissionDate"] is None and c["AdjudicationDate"] is None and c["EmployeeID"] is None, c["ClaimID"])
    else:
        chk("submitter admin", c["EmployeeID"] and E[c["EmployeeID"]]["EmployeeType"] == "Administrative", c["ClaimID"])
        chk("submit>=visit", c["SubmissionDate"] >= d and c["SubmissionDate"] <= TODAY, c["ClaimID"])
    if st == "Pending": chk("pending no adj", c["AdjudicationDate"] is None, c["ClaimID"])
    if st in ("Paid", "Denied"): chk("adj>=submit", c["AdjudicationDate"] and c["AdjudicationDate"] >= c["SubmissionDate"], c["ClaimID"])
    chk("denial reason iff denied", (st == "Denied") == (c["DenialReason"] is not None), c["ClaimID"])
    if st == "Paid":
        chk("paid sums", round(c["InsurerPaidAmount"] + c["PatientResponsibility"], 2) == round(c["AllowedAmount"], 2), (c["ClaimID"], c["AllowedAmount"], c["InsurerPaidAmount"], c["PatientResponsibility"]))
        chk("allowed<=billed", c["AllowedAmount"] <= charge[c["EncounterID"]] + 0.005 or c["ClaimSequence"] == "Secondary", (c["ClaimID"], c["AllowedAmount"], charge[c["EncounterID"]]))
    if st in ("Pending", "Ready to Submit"): chk("open amounts null", c["AllowedAmount"] in (None,) and c["InsurerPaidAmount"] in (None,), (c["ClaimID"], c["AllowedAmount"], c["InsurerPaidAmount"]))
for eid, s in seqs.items(): chk("secondary needs primary claim", "Secondary" not in s or "Primary" in s, eid)
# statements
for s in T["PATIENT_STATEMENT"]:
    d = ENC[s["EncounterID"]]["CheckInTime"].date()
    chk("stmt amt>0", s["AmountDue"] > 0, s); chk("due>stmt", s["DueDate"] > s["StatementDate"], s); chk("stmt>=visit", s["StatementDate"] >= d and s["StatementDate"] <= TODAY, s)
paid_st = C.Counter()
for p in T["PAYMENT"]:
    chk("amt>0", p["Amount"] > 0, p); chk("date<=today", p["PaymentDate"] <= TODAY, p)
    chk("poster admin", E[p["EmployeeID"]]["EmployeeType"] == "Administrative", p)
    if p["PaymentSource"] == "Insurance":
        c = CLM.get(p["ClaimID"]); chk("ins pay has claim", c is not None and p["StatementID"] is None, p)
        if c:
            chk("ins pay = paid claim", c["ClaimStatus"] == "Paid" and round(p["Amount"], 2) == round(c["InsurerPaidAmount"], 2), (p["PaymentID"], c["ClaimStatus"], p["Amount"], c["InsurerPaidAmount"]))
            chk("ins pay enc", c["EncounterID"] == p["EncounterID"], p); chk("ins pay after adj", p["PaymentDate"] >= c["AdjudicationDate"], p)
    else:
        chk("patient pay no claim", p["ClaimID"] is None, p)
        if p["StatementID"]:
            s = STM[p["StatementID"]]; paid_st[p["StatementID"]] += p["Amount"]
            chk("stmt pay enc", s["EncounterID"] == p["EncounterID"], p); chk("stmt pay after stmt", p["PaymentDate"] >= s["StatementDate"], p)
for s in T["PATIENT_STATEMENT"]:
    got = round(paid_st[s["StatementID"]], 2)
    chk("stmt not overpaid", got <= s["AmountDue"] + 0.005, (s["StatementID"], got, s["AmountDue"]))
    exp = "Paid" if abs(got - s["AmountDue"]) < 0.005 else ("Partially Paid" if got > 0 else None)
    if exp: chk("stmt status", s["StatementStatus"] == exp, (s["StatementID"], s["StatementStatus"], got, s["AmountDue"]))
    else: chk("stmt status unpaid", s["StatementStatus"] in ("Sent", "Overdue") and ((s["StatementStatus"] == "Overdue") == (s["DueDate"] < TODAY)), (s["StatementID"], s["StatementStatus"], s["DueDate"]))
print({k: (len(v), v[:3]) for k, v in bad.items()} or "violations: none")
print(C.Counter(c["ClaimStatus"] for c in T["CLAIM"]))
