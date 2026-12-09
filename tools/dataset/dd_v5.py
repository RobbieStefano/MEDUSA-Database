import dd_v4
DD = {t: dict(c) for t, c in dd_v4.DD.items()}
def insert_after(t, after, name, spec):
    new = {}
    for k, v in DD[t].items():
        new[k] = v
        if k == after: new[name] = spec
    DD[t] = new
DD["PATIENT"]["IsNewPatient"] = ("Y/N", "", "", "Subtype flag: Y when the patient is a NEW_PATIENT (BR-64, BR-65)")
DD["PATIENT"]["IsChronicCare"] = ("Y/N", "", "", "Subtype flag: Y when the patient is a CHRONIC_CARE_PATIENT (BR-64, BR-68)")
insert_after("APPOINTMENT", "BookedDate", "BookingChannel", ("Text", "", "", "Required: Phone, Patient Portal or Front Desk (BR-73)"))
insert_after("ENCOUNTER", "VitalsEmployeeID", "InsuranceVerified", ("Y/N", "", "", "Required: coverage confirmed at check-in (BR-82)"))
DD["APPOINTMENT"]["AppointmentStatus"] = ("Text", "", "", "Required: Scheduled, Completed, No-Show or Cancelled (BR-30, BR-75, BR-76)")
DD["NEW_PATIENT"] = {
 "PatientID": ("Text", "PK/FK", "PATIENT.PatientID", "Subtype of PATIENT: registered within the last 12 months (BR-65)"),
 "FirstVisitDate": ("Date", "", "", "Date of the first completed encounter; blank until it happens (BR-66)"),
 "ReferralSource": ("Text", "", "", "Required: how the patient found MEDUSA (BR-66)")}
DD["CHRONIC_CARE_PATIENT"] = {
 "PatientID": ("Text", "PK/FK", "PATIENT.PatientID", "Subtype of PATIENT on a chronic-care plan (BR-68)"),
 "ICD10Code": ("Text", "FK", "DIAGNOSIS_CODE.ICD10Code", "Required primary chronic condition; code must have IsChronic = Y (BR-69)"),
 "CarePlanStartDate": ("Date", "", "", "Required; not before RegistrationDate (BR-70)"),
 "FollowUpIntervalWeeks": ("Integer", "", "", "Required positive whole number; drives the overdue follow-up check (BR-70, BR-72)")}
DD["PAYER"] = {
 "PayerID": ("Text", "PK", "", "Unique, required (BR-78)"), "PayerName": ("Text", "", "", "Required"),
 "PayerType": ("Text", "", "", "Required: Medicare, Medicaid, Commercial, ..."), "ClaimsPhone": ("Text", "", "", "Claims phone (555 fictional range)")}
DD["INSURANCE_PLAN"] = {
 "PlanID": ("Text", "PK", "", "Unique, required (BR-78)"),
 "PayerID": ("Text", "FK", "PAYER.PayerID", "Required: offered by exactly one payer (BR-77)"),
 "PlanName": ("Text", "", "", "Required"), "PlanType": ("Text", "", "", "Required: PPO, HMO, EPO, HDHP, Medicare FFS, ..."),
 "PrimaryCareCopay": ("Currency", "", "", "Not negative (BR-78)"), "AnnualDeductible": ("Currency", "", "", "Not negative (BR-78)"),
 "CoinsuranceRate": ("Percent", "", "", "Between 0% and 100% (BR-78)")}
DD["PATIENT_INSURANCE"] = {
 "PolicyID": ("Text", "PK", "", "Unique, required"),
 "PatientID": ("Text", "FK", "PATIENT.PatientID", "Required: the insured patient (BR-79)"),
 "PlanID": ("Text", "FK", "INSURANCE_PLAN.PlanID", "Required: the plan (BR-79)"),
 "MemberID": ("Text", "", "", "Required member number, mock (BR-80)"), "GroupNumber": ("Text", "", "", "Optional group number"),
 "CoverageRank": ("Text", "", "", "Required: Primary or Secondary; one active per rank (BR-80, BR-81)"),
 "SubscriberRelationship": ("Text", "", "", "Required: Self, Spouse or Child of Subscriber (BR-80)"),
 "EffectiveDate": ("Date", "", "", "Required (BR-80)"), "TerminationDate": ("Date", "", "", "Optional; after EffectiveDate; blank = active (BR-80)")}
DD["CLAIM"] = {
 "ClaimID": ("Text", "PK", "", "Unique, required"),
 "EncounterID": ("Text", "FK", "ENCOUNTER.EncounterID", "Required: the encounter billed (BR-83)"),
 "PolicyID": ("Text", "FK", "PATIENT_INSURANCE.PolicyID", "Required: policy billed; same patient as the encounter (BR-83, BR-84)"),
 "EmployeeID": ("Text", "FK", "EMPLOYEE.EmployeeID", "Administrative staff member who submitted it; blank while Ready to Submit (BR-85)"),
 "ClaimSequence": ("Text", "", "", "Primary or Secondary; matches the policy's CoverageRank (BR-84)"),
 "SubmissionDate": ("Date", "", "", "On or after the encounter date (BR-86)"),
 "TotalBilled": ("Currency", "", "", "Derived: sum of the encounter's ChargeAmount (BR-87)"),
 "AllowedAmount": ("Currency", "", "", "Set at adjudication; = InsurerPaidAmount + PatientResponsibility when Paid (BR-88)"),
 "InsurerPaidAmount": ("Currency", "", "", "Set at adjudication (BR-88)"), "PatientResponsibility": ("Currency", "", "", "Set at adjudication (BR-88)"),
 "ClaimStatus": ("Text", "", "", "Required: Ready to Submit, Pending, Paid or Denied (BR-86)"),
 "DenialReason": ("Text", "", "", "Required when Denied, blank otherwise (BR-89)"),
 "AdjudicationDate": ("Date", "", "", "Required when Paid or Denied; on or after SubmissionDate (BR-86)")}
DD["PATIENT_STATEMENT"] = {
 "StatementID": ("Text", "PK", "", "Unique, required"),
 "EncounterID": ("Text", "FK", "ENCOUNTER.EncounterID", "Required: the encounter billed to the patient (BR-90)"),
 "StatementDate": ("Date", "", "", "On or after the encounter date (BR-91)"), "AmountDue": ("Currency", "", "", "Greater than zero (BR-91)"),
 "DueDate": ("Date", "", "", "After StatementDate (BR-91)"),
 "StatementStatus": ("Text", "", "", "Sent, Partially Paid, Paid or Overdue (BR-91)")}
DD["PAYMENT"] = {
 "PaymentID": ("Text", "PK", "", "Unique, required (BR-24)"),
 "EncounterID": ("Text", "FK", "ENCOUNTER.EncounterID", "Required: the encounter paid against (BR-22)"),
 "ClaimID": ("Text", "FK", "CLAIM.ClaimID", "Required for Insurance payments, blank for Patient payments (BR-92)"),
 "StatementID": ("Text", "FK", "PATIENT_STATEMENT.StatementID", "Optional: the statement a Patient payment applies to (BR-93)"),
 "PaymentDate": ("Date", "", "", "Not in the future (BR-38)"),
 "PaymentSource": ("Text", "", "", "Required: Patient or Insurance (BR-92)"),
 "PaymentMethod": ("Text", "", "", "Required: Card, HSA/FSA Card, Cash, Check, Online or EFT (BR-94)"),
 "Amount": ("Currency", "", "", "Greater than zero (BR-38)"),
 "EmployeeID": ("Text", "FK", "EMPLOYEE.EmployeeID", "Required administrative staff member who received or posted it (BR-23)")}
GROUPS = [
 ("Practice", ["LOCATION", "EMPLOYEE", "PROVIDER", "NURSE_PRACTITIONER", "PHYSICIAN_ASSISTANT"]),
 ("Patients", ["PATIENT", "NEW_PATIENT", "CHRONIC_CARE_PATIENT"]),
 ("Scheduling and visits", ["APPOINTMENT", "ENCOUNTER", "ENCOUNTER_DIAGNOSIS", "ENCOUNTER_SERVICE", "SERVICE_JUSTIFICATION"]),
 ("Insurance", ["PAYER", "INSURANCE_PLAN", "PATIENT_INSURANCE"]),
 ("Claims and billing", ["CLAIM", "PATIENT_STATEMENT", "PAYMENT"]),
 ("Reference codes", ["DIAGNOSIS_CODE", "PROCEDURE_CODE"]),
]
TABLE_DESC = dict(dd_v4.TABLE_DESC)
TABLE_DESC.update({
 "NEW_PATIENT": "Subtype of PATIENT: registered within the last 12 months (BR-64 to BR-67).",
 "CHRONIC_CARE_PATIENT": "Subtype of PATIENT with a chronic-care plan and follow-up interval (BR-68 to BR-72).",
 "PAYER": "Insurance companies and government payers MEDUSA bills (BR-77, BR-78).",
 "INSURANCE_PLAN": "Plans offered by each payer, with copay, deductible and coinsurance (BR-77, BR-78).",
 "PATIENT_INSURANCE": "Each patient's policies: which plan, member ID, primary/secondary, dates (BR-79 to BR-81).",
 "CLAIM": "Claims submitted to insurers for an encounter, and how they were adjudicated (BR-83 to BR-89).",
 "PATIENT_STATEMENT": "Bills sent to the patient for the balance left after insurance (BR-90, BR-91).",
 "PAYMENT": "Copays, self-pay, statement and insurance payments against an encounter (BR-22, BR-23, BR-92 to BR-94).",
 "APPOINTMENT": "Every booking: channel, status, no-shows, cancellations and future visits (BR-11 to BR-16, BR-30 to BR-33, BR-73 to BR-76)."})
NOTES = [n for n in dd_v4.NOTES if not n.startswith("Out of scope")]
NOTES[0] = "Simulated 2026 data for the MEDUSA outpatient clinic, aligned with the group's Business Rules (BR-01 to BR-94): locations and employees, patients and patient types, appointment scheduling, encounters, diagnoses and services, insurance, claims, statements and payments."
NOTES.insert(1, "Out of scope: medications/prescriptions, orders, referrals and access auditing.")
NOTES = [n.replace("BR-61).", "BR-61). CLAIM.TotalBilled is a formula too: the sum of the encounter's ChargeAmount (BR-87).") for n in NOTES]
HOOKS = list(dd_v4.HOOKS)
HOOKS.insert(2, "Supertype/subtype 3: PATIENT -> NEW_PATIENT / CHRONIC_CARE_PATIENT, overlapping and partial (a patient can be one, both or neither). Composite discriminator PatientType (IsNewPatient, IsChronicCare) (BR-64).")
HOOKS[3 if False else HOOKS.index(next(h for h in HOOKS if h.startswith("Associative")))] = "Associative entities: ENCOUNTER_DIAGNOSIS (ENCOUNTER x DIAGNOSIS_CODE), ENCOUNTER_SERVICE (ENCOUNTER x PROCEDURE_CODE), SERVICE_JUSTIFICATION (ENCOUNTER_SERVICE x DIAGNOSIS_CODE) and PATIENT_INSURANCE (PATIENT x INSURANCE_PLAN, with its own PolicyID because CLAIMs refer to it)."
HOOKS = [h.replace("BR-49, BR-54)", "BR-49, BR-54, BR-65, BR-67, BR-71, BR-74, BR-81, BR-84, BR-85, BR-89, BR-92, BR-93)") for h in HOOKS]
BR = list(dd_v4.BR) + [
 ("BR-64", "A PATIENT may be a NEW_PATIENT, a CHRONIC_CARE_PATIENT, both, or neither (overlapping, partial)", "PATIENT.IsNewPatient, IsChronicCare", "CHECK (Y/N) + subtype tables"),
 ("BR-65", "NEW_PATIENT = registered within the last 12 months", "NEW_PATIENT", "Trigger / scheduled job"),
 ("BR-66", "FirstVisitDate = first completed encounter, not before RegistrationDate; ReferralSource required", "NEW_PATIENT", "CHECK, NOT NULL"),
 ("BR-67", "A New Patient appointment may be booked only for a NEW_PATIENT", "APPOINTMENT.VisitType", "Trigger"),
 ("BR-68", "CHRONIC_CARE_PATIENT = patient on a chronic-care plan", "CHRONIC_CARE_PATIENT", "Subtype table"),
 ("BR-69", "Exactly one primary chronic condition, a code with IsChronic = Y; a code may be the condition for 0..N patients", "CHRONIC_CARE_PATIENT.ICD10Code", "FK, NOT NULL + Trigger (IsChronic)"),
 ("BR-70", "CarePlanStartDate required, not before RegistrationDate; FollowUpIntervalWeeks > 0", "CHRONIC_CARE_PATIENT", "NOT NULL, CHECK"),
 ("BR-71", "A Chronic Care appointment may be booked only for a CHRONIC_CARE_PATIENT", "APPOINTMENT.VisitType", "Trigger"),
 ("BR-72", "Overdue when more than FollowUpIntervalWeeks have passed since the last completed encounter and nothing is Scheduled", "CHRONIC_CARE_PATIENT, ENCOUNTER", "View / query"),
 ("BR-73", "BookingChannel required: Phone, Patient Portal or Front Desk; portal requests are scheduled by admin staff", "APPOINTMENT.BookingChannel", "NOT NULL, CHECK"),
 ("BR-74", "A patient may not have two overlapping appointments unless one is Cancelled", "APPOINTMENT", "Trigger"),
 ("BR-75", "Future appointments are Scheduled or Cancelled; past ones may not stay Scheduled", "APPOINTMENT.AppointmentStatus", "CHECK + scheduled job"),
 ("BR-76", "Status is Scheduled, Completed, No-Show or Cancelled; only Completed appointments result in encounters", "APPOINTMENT, ENCOUNTER", "CHECK + Trigger"),
 ("BR-77", "A PAYER offers 1..N plans; each plan is offered by exactly one payer", "INSURANCE_PLAN.PayerID", "FK, NOT NULL"),
 ("BR-78", "Payer and plan fields required; copay and deductible >= 0; coinsurance 0 to 1", "PAYER, INSURANCE_PLAN", "PRIMARY KEY, NOT NULL, CHECK"),
 ("BR-79", "A patient holds 0..N policies; each policy is for one patient and one plan", "PATIENT_INSURANCE", "FK, NOT NULL"),
 ("BR-80", "MemberID, CoverageRank, SubscriberRelationship, EffectiveDate required; TerminationDate after EffectiveDate", "PATIENT_INSURANCE", "NOT NULL, CHECK"),
 ("BR-81", "At most one active Primary and one active Secondary policy; Secondary needs an active Primary", "PATIENT_INSURANCE", "Trigger"),
 ("BR-82", "InsuranceVerified recorded at every check-in", "ENCOUNTER.InsuranceVerified", "NOT NULL, CHECK (Y/N)"),
 ("BR-83", "An encounter generates 0..N claims; each claim is for one encounter and one policy", "CLAIM.EncounterID, PolicyID", "FK, NOT NULL"),
 ("BR-84", "Policy belongs to the encounter's patient; ClaimSequence = CoverageRank; Secondary only after Primary", "CLAIM", "Trigger"),
 ("BR-85", "Submitted by exactly one administrative staff member", "CLAIM.EmployeeID", "FK + Trigger (type)"),
 ("BR-86", "Status values; submission and adjudication dates in order", "CLAIM", "CHECK"),
 ("BR-87", "TotalBilled derived = sum of the encounter's ChargeAmount", "CLAIM.TotalBilled", "View / computed"),
 ("BR-88", "Paid: Allowed = InsurerPaid + PatientResponsibility; Primary Allowed <= TotalBilled", "CLAIM", "CHECK + Trigger"),
 ("BR-89", "DenialReason only when Denied; claim on an inactive policy must be Denied", "CLAIM", "CHECK + Trigger"),
 ("BR-90", "An encounter has 0..N statements; each statement is for one encounter", "PATIENT_STATEMENT.EncounterID", "FK, NOT NULL"),
 ("BR-91", "AmountDue > 0; dates in order; status values; Overdue when past due and unpaid", "PATIENT_STATEMENT", "CHECK"),
 ("BR-92", "Insurance payment needs one Paid claim on the same encounter, for InsurerPaidAmount; patient payment has no claim", "PAYMENT.ClaimID, PaymentSource", "CHECK + Trigger"),
 ("BR-93", "A statement is paid by 0..N payments; payments may not exceed AmountDue", "PAYMENT.StatementID", "FK + Trigger"),
 ("BR-94", "PaymentMethod is Card, HSA/FSA Card, Cash, Check, Online or EFT", "PAYMENT.PaymentMethod", "CHECK"),
]
BR = [(a, b.replace("BR-22", "BR-22"), c, d) for a, b, c, d in BR]
