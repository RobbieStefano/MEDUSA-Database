# MEDUSA project log

A running record of what was built and why. Newest entries at the bottom. Add an entry whenever the design, rules, data or SQL change.

## 1. Project 1 proposal
- Scope: an outpatient clinic system covering patients, insurance, appointments, clinical encounters, orders, prescriptions, billing, access control and auditing (`docs/history/Project_1_Proposal.docx`).

## 2. Check Point 1: business rules and preliminary ER/EER
- Submitted a simpler design: PATIENT, VISIT, EMPLOYEE, ASSIGNED, PRESCRIPTION, MEDICATION.
- Subtypes: PATIENT -> NEW_PATIENT / CHRONIC_CARE_PATIENT; VISIT -> CHECKUP / EMERGENCY_VISIT (`docs/history/CP1_Business_Rules_and_Preliminary_ER_EER.docx`).

## 3. Mock dataset and first Lucid diagrams
- Generated a full simulated year (2026) of clinic data (`tools/dataset/gen_data.py` -> `data.pkl`), then reduced it to 100 patients for class use (`reduce.py`).
- Built the ER page in Lucid from the data, then an EER page in textbook notation (supertype/subtype circles, crow's foot, identifiers bold and underlined, composite `( )` and derived `[ ]` attributes).
- The group marked two areas in red as possibly unnecessary: the provider subtypes and the diagnosis/procedure tables.

## 4. Business rules BR-01 to BR-63 and alignment
- New rule set BR-01 to BR-63 (`docs/history/Business_Rules_BR-01_to_BR-63.docx`). Decision: **keep both red-boxed areas**, tightened to the rules.
- Dataset aligned to the rules (`v3.py`):
  - Removed LocationType, WorkPhone, Credential, VisitMode, BookingChannel, LinkedICD10Code; telehealth dropped because BR-11 requires a hosting location.
  - Added PatientID and ProviderID to ENCOUNTER; CollaboratingPhysicianID on NP and PA; new SERVICE_JUSTIFICATION table for the M:N "Justifies" rule (BR-62/63).
  - Data fixes: 38 PCPs reassigned to providers accepting new patients (BR-09), 44 appointments given a location, 5 retimed to end by closing (BR-16), 79 missing schedulers filled (BR-12), 27 rooming times corrected (BR-34), EncounterStatus "Signed" -> "Complete".
- Notes for SQL: PHYSICIAN, CLINICAL_STAFF and ADMINISTRATIVE_STAFF have no attributes of their own, so they are enforced through EmployeeType/ProviderType rather than separate tables. BR-49 "active" is treated as "certification not expired".

## 5. Foreign-key naming convention
- Foreign keys renamed to the referenced primary key's name; a role prefix only where names clash (`v4.py`). See README conventions.

## 6. Check Point 2 feedback (insurance, claims and billing, scheduling, patient subtypes)
- Professor's feedback: "The model does not yet cover what your proposal promised (insurance, claims and billing, appointment scheduling); add those entities and rules for Check Point #2, along with business rules for the NEW and CHRONIC CARE patient subtypes."
- Added BR-64 to BR-94 (`docs/Business_Rules.docx`) in five sections: Patient Types, Appointment Scheduling, Insurance, Claims, Statements and Payments.
- New tables (`v5.py`): NEW_PATIENT, CHRONIC_CARE_PATIENT, PAYER, INSURANCE_PLAN, PATIENT_INSURANCE, CLAIM, PATIENT_STATEMENT; PAYMENT rebuilt around claims and statements; BookingChannel and InsuranceVerified restored; PATIENT gets IsNewPatient / IsChronicCare.
- Insurance and billing data came from the original full design (`data.pkl`); the patient subtypes come from the Check Point 1 EER.
- BR-65 is marked [verify]: "new patient" = registered within the last 12 months (insurers often use 3 years).
- Decision: keep PAYER as its own entity (removing it would create a transitive dependency PlanID -> PayerID -> PayerName and break 3NF).
- `check_v5.py` validates every data-checkable rule: no violations.

## 7. Diagram layout
- Both Lucid pages re-laid out top-down: LOCATION and EMPLOYEE on top, staff hierarchy top right, visit cycle down the middle (APPOINTMENT -> ENCOUNTER -> CLAIM / PATIENT_STATEMENT -> PAYMENT), patients and insurance on the left, diagnosis/procedure codes to the right of ENCOUNTER.
- EER fixes: added the missing Books line (BR-14), restored Belongs to (BR-17) and Includes.

## 8. Next: SQL (logical and physical design)
- Tooling decision: VS Code (mssql + SQL Database Projects extensions) with SQL Server Express LocalDB, instead of full Visual Studio, to keep the install light.
- SDK-style SQL project in `database/`. Build order: reference tables -> EMPLOYEE and subtypes -> PATIENT, subtypes, insurance -> APPOINTMENT, ENCOUNTER -> coding tables -> CLAIM, PATIENT_STATEMENT -> PAYMENT.
- Rules marked "Trigger" on the dataset's BUSINESS_RULES sheet become triggers; derived attributes become computed columns or views.

## 9. SQL database built (2026-12-09)
- SQL project `database/MEDUSA.sqlproj` (SDK-style; builds with `dotnet build`, opens in VS Code or Visual Studio).
- 21 tables with PK, FK (including the composite FK for BR-63), UNIQUE and CHECK constraints; indexes on foreign keys; filtered unique indexes for BR-54 and BR-81.
- Derived attributes as views (`vw_ENCOUNTER_SERVICE_CHARGE`, `vw_CLAIM_TOTAL`); reports `vw_CHRONIC_CARE_FOLLOWUP` (BR-72) and `vw_RULE_EXCEPTIONS` (time-based rules).
- 10 triggers for cross-table rules (BR-03, 09, 12, 15, 17/20, 19, 21, 23, 42-48, 64-71, 74, 76, 84-85, 89, 92-93).
- Deployed to SQL Server 2022 Express; all 4,734 rows loaded with constraints and triggers on; `DBCC CHECKCONSTRAINTS` clean; 12/12 integrity tests rejected as expected.
- Tooling installed: VS Code mssql + SQL Database Projects extensions, SQL Server 2022 Express, .NET SDK 8, sqlcmd.
