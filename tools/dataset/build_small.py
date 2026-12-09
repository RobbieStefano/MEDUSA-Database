"""Build the MEDUSA mock dataset workbook from data.pkl."""
import pickle, sys
from datetime import date, datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

T = pickle.load(open(sys.argv[1], "rb"))
OUT = sys.argv[2]

# (type, key, references, description)  key: PK, FK, PK/FK, or ""
DD = {
"LOCATION": {
 "LocationID": ("Text", "PK", "", "Unique code for a clinic site"),
 "LocationName": ("Text", "", "", "Site name"),
 "LocationType": ("Text", "", "", "Main or Satellite"),
 "Street": ("Text", "", "", "Street address"), "City": ("Text", "", "", "City"), "State": ("Text", "", "", "State"),
 "Zip": ("Text", "", "", "ZIP code"), "Phone": ("Text", "", "", "Main phone number"),
 "WeekdayHours": ("Text", "", "", "Weekday opening hours"), "SaturdayHours": ("Text", "", "", "Saturday hours (satellite only)")},
"EMPLOYEE": {
 "EmployeeID": ("Text", "PK", "", "Unique employee number (supertype of PROVIDER)"),
 "FirstName": ("Text", "", "", "First name"), "LastName": ("Text", "", "", "Last name"),
 "JobTitle": ("Text", "", "", "Job title (front desk, medical assistant, nurse, physician, etc.)"),
 "EmployeeType": ("Text", "", "", "Provider, Clinical Staff or Administrative"),
 "HireDate": ("Date", "", "", "Date hired"), "WorkPhone": ("Text", "", "", "Work phone"),
 "PrimaryLocationID": ("Text", "FK", "LOCATION.LocationID", "Site where the employee normally works"),
 "SupervisorID": ("Text", "FK", "EMPLOYEE.EmployeeID", "Unary (recursive) link to the employee's supervisor")},
"PROVIDER": {
 "EmployeeID": ("Text", "PK/FK", "EMPLOYEE.EmployeeID", "Provider subtype of EMPLOYEE"),
 "ProviderType": ("Text", "", "", "Physician, Nurse Practitioner or Physician Assistant"),
 "Credential": ("Text", "", "", "MD, DO, NP or PA-C"), "Specialty": ("Text", "", "", "Clinical specialty"),
 "NPI": ("Text", "", "", "National Provider Identifier (mock 10-digit)"),
 "SupervisingPhysicianID": ("Text", "FK", "PROVIDER.EmployeeID", "NPs and PAs only: collaborating physician"),
 "AcceptingNewPatients": ("Y/N", "", "", "Open to new patients")},
"NURSE_PRACTITIONER": {
 "EmployeeID": ("Text", "PK/FK", "PROVIDER.EmployeeID", "Nurse practitioner subtype of PROVIDER"),
 "NPCertification": ("Text", "", "", "National NP board certification (FNP-BC, FNP-C, CPNP-PC, AGPCNP-BC)"),
 "CertifyingBody": ("Text", "", "", "Board that issued the certification (ANCC, AANPCB or PNCB)"),
 "RNLicenseNo": ("Text", "", "", "State registered nurse license number (mock)"),
 "CertExpirationDate": ("Date", "", "", "Date the NP board certification expires")},
"PHYSICIAN_ASSISTANT": {
 "EmployeeID": ("Text", "PK/FK", "PROVIDER.EmployeeID", "Physician assistant subtype of PROVIDER"),
 "NCCPACertNo": ("Text", "", "", "NCCPA certification number behind the PA-C credential (mock)"),
 "PALicenseNo": ("Text", "", "", "State physician assistant license number (mock)"),
 "CertExpirationDate": ("Date", "", "", "Date the NCCPA certification expires")},
"PATIENT": {
 "PatientID": ("Text", "PK", "", "Medical record number (MRN)"),
 "FirstName": ("Text", "", "", "First name"), "LastName": ("Text", "", "", "Last name"),
 "DateOfBirth": ("Date", "", "", "Date of birth"), "Sex": ("Text", "", "", "F or M"),
 "Phone": ("Text", "", "", "Primary phone (555-01xx fictional range)"),
 "Email": ("Text", "", "", "Email (example.com); for minors, the guardian's email"),
 "Street": ("Text", "", "", "Street address"), "City": ("Text", "", "", "City"),
 "State": ("Text", "", "", "State"), "Zip": ("Text", "", "", "ZIP code"),
 "PreferredLocationID": ("Text", "FK", "LOCATION.LocationID", "Site the patient usually visits"),
 "PCPProviderID": ("Text", "FK", "PROVIDER.EmployeeID", "Assigned primary care provider"),
 "RegistrationDate": ("Date", "", "", "Date the patient registered with MEDUSA")},
"APPOINTMENT": {
 "AppointmentID": ("Text", "PK", "", "Unique appointment (step 1: scheduling)"),
 "PatientID": ("Text", "FK", "PATIENT.PatientID", "Patient"), "ProviderID": ("Text", "FK", "PROVIDER.EmployeeID", "Scheduled provider"),
 "LocationID": ("Text", "FK", "LOCATION.LocationID", "Site; blank for telehealth (optional participation)"),
 "ScheduledStart": ("Date-time", "", "", "Scheduled start"), "DurationMin": ("Integer", "", "", "Booked length in minutes"),
 "VisitType": ("Text", "", "", "Wellness, Chronic Care, Acute, New Patient or Procedure"),
 "VisitMode": ("Text", "", "", "In-Person or Telehealth"),
 "ReasonForVisit": ("Text", "", "", "Reason given when booking"),
 "BookingChannel": ("Text", "", "", "Phone, Patient Portal or Front Desk"),
 "BookedByEmployeeID": ("Text", "FK", "EMPLOYEE.EmployeeID", "Front-desk employee; blank for portal self-booking"),
 "BookedDate": ("Date", "", "", "Date the appointment was made"),
 "AppointmentStatus": ("Text", "", "", "Completed, No-Show, Cancelled or Scheduled (future)"),
 "CancellationReason": ("Text", "", "", "Blank unless cancelled")},
"ENCOUNTER": {
 "EncounterID": ("Text", "PK", "", "One completed visit (steps 2-5: check-in to checkout)"),
 "AppointmentID": ("Text", "FK", "APPOINTMENT.AppointmentID", "Appointment the visit came from (1:1, completed only)"),
 "CheckInTime": ("Date-time", "", "", "Front-desk check-in"),
 "CheckedInByID": ("Text", "FK", "EMPLOYEE.EmployeeID", "Front-desk employee who checked the patient in"),
 "RoomedTime": ("Date-time", "", "", "Placed in exam room"),
 "VitalsTakenByID": ("Text", "FK", "EMPLOYEE.EmployeeID", "Nurse/MA who recorded vitals; blank for telehealth"),
 "HeightIn": ("Decimal", "", "", "Height (inches)"), "WeightLb": ("Decimal", "", "", "Weight (pounds)"),
 "BPSystolic": ("Integer", "", "", "Systolic blood pressure (blank under age 3)"),
 "BPDiastolic": ("Integer", "", "", "Diastolic blood pressure"), "HeartRate": ("Integer", "", "", "Beats per minute"),
 "TempF": ("Decimal", "", "", "Temperature (F)"), "ChiefComplaint": ("Text", "", "", "Reason recorded by the MA"),
 "CheckOutTime": ("Date-time", "", "", "Checkout"),
 "EncounterStatus": ("Text", "", "", "Signed or Pending Signature"),
 "FollowUpWeeks": ("Integer", "", "", "Recommended follow-up interval in weeks")},
"DIAGNOSIS_CODE": {
 "ICD10Code": ("Text", "PK", "", "ICD-10-CM diagnosis code"), "Description": ("Text", "", "", "Code description"),
 "Category": ("Text", "", "", "Preventive, Chronic, Acute or Procedural"),
 "IsChronic": ("Y/N", "", "", "Chronic condition that needs periodic follow-up")},
"ENCOUNTER_DIAGNOSIS": {
 "EncounterID": ("Text", "PK/FK", "ENCOUNTER.EncounterID", "Encounter (composite key part 1)"),
 "ICD10Code": ("Text", "PK/FK", "DIAGNOSIS_CODE.ICD10Code", "Diagnosis (composite key part 2)"),
 "DiagnosisRank": ("Integer", "", "", "1 = primary diagnosis")},
"PROCEDURE_CODE": {
 "CPTCode": ("Text", "PK", "", "CPT procedure/service code"), "Description": ("Text", "", "", "Description"),
 "Category": ("Text", "", "", "E/M, Preventive, Immunization, Laboratory, Imaging, Cardiology or Procedure"),
 "StandardFee": ("Currency", "", "", "Clinic charge per unit (mock fee schedule)")},
"ENCOUNTER_SERVICE": {
 "EncounterID": ("Text", "PK/FK", "ENCOUNTER.EncounterID", "Encounter (composite key part 1)"),
 "LineNumber": ("Integer", "PK", "", "Line within the encounter (composite key part 2)"),
 "CPTCode": ("Text", "FK", "PROCEDURE_CODE.CPTCode", "Service performed"),
 "Units": ("Integer", "", "", "Units performed"),
 "LinkedICD10Code": ("Text", "FK", "DIAGNOSIS_CODE.ICD10Code", "Diagnosis that supports the service"),
 "ChargeAmount": ("Currency", "", "", "Formula: Units x StandardFee (derived attribute)")},
"PAYMENT": {
 "PaymentID": ("Text", "PK", "", "Unique payment"),
 "EncounterID": ("Text", "FK", "ENCOUNTER.EncounterID", "Visit the payment applies to"),
 "PaymentDate": ("Date", "", "", "Date received"),
 "Amount": ("Currency", "", "", "Amount paid"),
 "PaymentMethod": ("Text", "", "", "Card, Cash, Check or Online"),
 "ReceivedByEmployeeID": ("Text", "FK", "EMPLOYEE.EmployeeID", "Front desk (at checkout) or billing (later/online)")},
}

GROUPS = [
 ("Practice", ["LOCATION", "EMPLOYEE", "PROVIDER", "NURSE_PRACTITIONER", "PHYSICIAN_ASSISTANT"]),
 ("Patients", ["PATIENT"]),
 ("Visit cycle", ["APPOINTMENT", "ENCOUNTER", "ENCOUNTER_DIAGNOSIS", "ENCOUNTER_SERVICE", "PAYMENT"]),
 ("Reference codes", ["DIAGNOSIS_CODE", "PROCEDURE_CODE"]),
]
TABLE_DESC = {
 "LOCATION": "The two clinic sites (main clinic and extended-hours satellite).",
 "EMPLOYEE": "All 50 current employees: providers, nurses/MAs, front desk, billing and management.",
 "PROVIDER": "Subtype of EMPLOYEE for physicians, NPs and PAs who see patients.",
 "NURSE_PRACTITIONER": "Subtype of PROVIDER: NP board certification and nursing license.",
 "PHYSICIAN_ASSISTANT": "Subtype of PROVIDER: NCCPA (PA-C) certification and PA license.",
 "PATIENT": "Registered patients and their assigned primary care provider.",
 "APPOINTMENT": "Step 1 - scheduling: every booking, including no-shows, cancellations and future visits.",
 "ENCOUNTER": "Steps 2-5 - check-in, rooming and vitals, provider visit, checkout (completed appointments only).",
 "ENCOUNTER_DIAGNOSIS": "Diagnoses the provider recorded for each visit (M:N between ENCOUNTER and DIAGNOSIS_CODE).",
 "ENCOUNTER_SERVICE": "Services performed and charged during each visit (M:N between ENCOUNTER and PROCEDURE_CODE).",
 "PAYMENT": "Step 6 - patient payments toward visit charges, at checkout or later.",
 "DIAGNOSIS_CODE": "ICD-10 diagnosis codes used in this sample.",
 "PROCEDURE_CODE": "CPT service codes used in this sample, with the clinic's standard fee.",
}

PKS = {t: ", ".join(c for c, v in DD[t].items() if v[1] in ("PK", "PK/FK")) for t in DD}
F = "Arial"
HDR_FILL = PatternFill("solid", start_color="1F4E5F")
HDR_FONT = Font(name=F, bold=True, color="FFFFFF", size=10)
BODY = Font(name=F, size=10)
TITLE = Font(name=F, bold=True, size=14)
SUB = Font(name=F, bold=True, size=11)
NOTE = Font(name=F, size=10, italic=True, color="555555")
thin = Side(style="thin", color="D0D7DC")
CURRENCY = '$#,##0.00'
DATE_FMT = 'yyyy-mm-dd'
DT_FMT = 'yyyy-mm-dd hh:mm'

wb = Workbook()
ws0 = wb.active
ws0.title = "README"
wsd = wb.create_sheet("DATA_DICTIONARY")

order = [t for _, ts in GROUPS for t in ts]
assert set(order) == set(T.keys()) == set(DD.keys()), (set(T) ^ set(DD))
col_letter = {}

for t in order:
    rows = T[t]
    cols = list(DD[t].keys())
    if rows:
        assert list(rows[0].keys()) == cols, (t, list(rows[0].keys()), cols)
    ws = wb.create_sheet(t)
    for j, c in enumerate(cols, 1):
        cell = ws.cell(row=1, column=j, value=c)
        cell.font, cell.fill = HDR_FONT, HDR_FILL
        cell.alignment = Alignment(vertical="center")
    col_letter[t] = {c: get_column_letter(j) for j, c in enumerate(cols, 1)}
    for i, r in enumerate(rows, 2):
        for j, c in enumerate(cols, 1):
            v = r[c]
            cell = ws.cell(row=i, column=j, value=v)
            cell.font = BODY
            typ = DD[t][c][0]
            if isinstance(v, datetime):
                cell.number_format = DT_FMT
            elif isinstance(v, date):
                cell.number_format = DATE_FMT
            elif typ == "Currency":
                cell.number_format = CURRENCY
            elif typ == "Percent":
                cell.number_format = '0%'
            elif typ == "Text" and v is not None:
                cell.number_format = '@'
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(cols))}{max(2, len(rows) + 1)}"
    for j, c in enumerate(cols, 1):
        sample = [len(str(r[c])) for r in rows[:200] if r[c] is not None]
        w = max([len(c)] + sample) + 2
        if DD[t][c][0] == "Date-time": w = max(w, 17)
        if DD[t][c][0] == "Date": w = max(w, 12)
        ws.column_dimensions[get_column_letter(j)].width = min(w, 48)
    ws.row_dimensions[1].height = 20

# ---------------------------------------------------------------- formulas for derived attributes
n_pc = len(T["PROCEDURE_CODE"]) + 1
es = wb["ENCOUNTER_SERVICE"]; L = col_letter["ENCOUNTER_SERVICE"]; P = col_letter["PROCEDURE_CODE"]
for i in range(2, len(T["ENCOUNTER_SERVICE"]) + 2):
    es[f"{L['ChargeAmount']}{i}"] = (f"={L['Units']}{i}*INDEX(PROCEDURE_CODE!${P['StandardFee']}$2:${P['StandardFee']}${n_pc},"
                                     f"MATCH({L['CPTCode']}{i},PROCEDURE_CODE!${P['CPTCode']}$2:${P['CPTCode']}${n_pc},0))")
    es[f"{L['ChargeAmount']}{i}"].number_format = CURRENCY

# ---------------------------------------------------------------- README
ws0["A1"] = "MEDUSA Clinic - Patient Visit Cycle Dataset"; ws0["A1"].font = TITLE
notes = [
 "Simulated 2026 data for the MEDUSA outpatient clinic, scoped to the patient visit cycle: schedule -> check in -> room and vitals -> provider visit (diagnoses and services) -> check out -> payment.",
 "Out of scope on purpose: insurance (payers, plans, claims), medications/prescriptions, lab and imaging orders, referrals and access auditing. Payments are patient payments toward visit charges.",
 "Sample size: 100 patients, their 373 appointments (264 completed visits) and the clinic's full staff of 50 current employees (all active: none terminated or on leave); Jan 5 - Dec 31, 2026. 'Today' in the data is Nov 16, 2026: later appointments are still Scheduled.",
 "Every name, address, phone (555-01xx range), email (example.com), NPI, license and certification number is made up. ICD-10 and CPT codes are real code values used as reference data; fees are mock.",
 "Keys: each sheet's first column(s) are the primary key; FK columns hold values that exist in the referenced table (checked with a script). Blank cells are NULLs.",
 "Derived attribute: ENCOUNTER_SERVICE.ChargeAmount is a formula (Units x StandardFee). Change a fee in PROCEDURE_CODE and the charges update. Some recent visits still have an open balance (no or partial payment).",
]
r = 3
for n in notes:
    ws0.cell(row=r, column=1, value=n).font = BODY
    ws0.cell(row=r, column=1).alignment = Alignment(wrap_text=True, vertical="top")
    ws0.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)
    ws0.row_dimensions[r].height = 44
    r += 1
r += 1
hdr = ["Group", "Table (sheet)", "Rows", "Primary key", "Foreign keys", "What it holds"]
for j, h in enumerate(hdr, 1):
    c = ws0.cell(row=r, column=j, value=h); c.font, c.fill = HDR_FONT, HDR_FILL
r += 1
for g, ts in GROUPS:
    for t in ts:
        fks = "; ".join(f"{c} -> {v[2]}" for c, v in DD[t].items() if v[1] in ("FK", "PK/FK"))
        vals = [g, t, f"=COUNTA({t}!$A:$A)-1", PKS[t], fks, TABLE_DESC[t]]
        for j, v in enumerate(vals, 1):
            c = ws0.cell(row=r, column=j, value=v); c.font = BODY
            c.alignment = Alignment(wrap_text=True, vertical="top")
        ws0.cell(row=r, column=3).number_format = '#,##0'
        r += 1
r += 1
ws0.cell(row=r, column=1, value="Hooks for the EER / logical design").font = SUB
r += 1
hooks = [
 "Supertype/subtype: EMPLOYEE -> PROVIDER (partial specialization; front desk and clinical staff stay in EMPLOYEE, told apart by EmployeeType). PROVIDER -> PHYSICIAN / NURSE_PRACTITIONER / PHYSICIAN_ASSISTANT (disjoint, total; discriminator ProviderType). NP and PA have their own tables; physicians have no extra attributes in this sample.",
 "Unary relationships: EMPLOYEE.SupervisorID -> EMPLOYEE; PROVIDER.SupervisingPhysicianID -> PROVIDER.",
 "Associative entities: ENCOUNTER_DIAGNOSIS and ENCOUNTER_SERVICE resolve M:N relationships between a visit and its codes.",
 "Optional participation: ENCOUNTER exists only for Completed appointments (1:0..1); APPOINTMENT.LocationID and ENCOUNTER.VitalsTakenByID are blank for telehealth; an encounter can have 0, 1 or 2 payments.",
 "Several relationships to one entity: EMPLOYEE books the appointment, checks the patient in, takes vitals and receives payment (different roles, different FKs).",
]
for h in hooks:
    c = ws0.cell(row=r, column=1, value=h); c.font = BODY; c.alignment = Alignment(wrap_text=True, vertical="top")
    ws0.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)
    ws0.row_dimensions[r].height = 44
    r += 1
for j, w in enumerate([22, 25, 8, 30, 60, 70], 1):
    ws0.column_dimensions[get_column_letter(j)].width = w

# ---------------------------------------------------------------- DATA_DICTIONARY
dhdr = ["Table", "Column", "Data type", "Key", "References", "Description", "Example value"]
for j, h in enumerate(dhdr, 1):
    c = wsd.cell(row=1, column=j, value=h); c.font, c.fill = HDR_FONT, HDR_FILL
r = 2
for t in order:
    for c, (typ, key, ref, desc) in DD[t].items():
        ex = next((row[c] for row in T[t] if row[c] is not None), None)
        if c == "ChargeAmount":
            ex = "(formula)"
        if isinstance(ex, datetime): ex = ex.strftime("%Y-%m-%d %H:%M")
        elif isinstance(ex, date): ex = ex.strftime("%Y-%m-%d")
        vals = [t, c, typ, key or None, ref or None, desc, str(ex) if ex is not None else None]
        for j, v in enumerate(vals, 1):
            cell = wsd.cell(row=r, column=j, value=v); cell.font = BODY
            cell.alignment = Alignment(wrap_text=(j == 6), vertical="top")
        r += 1
wsd.freeze_panes = "A2"
wsd.auto_filter.ref = f"A1:G{r - 1}"
for j, w in enumerate([22, 24, 11, 7, 32, 70, 34], 1):
    wsd.column_dimensions[get_column_letter(j)].width = w

wb.save(OUT)
print("saved", OUT)
