# MEDUSA: process outline

## Phase 1. Scope and requirements

1. **Proposal (Project 1).** Defined the clinic's information needs: patients, insurance, appointments, clinical encounters, orders, prescriptions, billing, access control and auditing (`docs/history/Project_1_Proposal.docx`).
2. **Check Point 1.** Wrote the first business rules and preliminary ER/EER diagrams: PATIENT, VISIT, EMPLOYEE, ASSIGNED, PRESCRIPTION, MEDICATION, with PATIENT subtypes NEW_PATIENT and CHRONIC_CARE_PATIENT (`docs/history/CP1_Business_Rules_and_Preliminary_ER_EER.docx`).

## Phase 2. Mock dataset

3. **Generate a realistic year of clinic activity (2026).** `tools/dataset/gen_data.py` simulated locations, staff, patients, insurance, appointments, encounters, diagnoses, services, claims, statements and payments, with real ICD-10 and CPT codes and fictional people and IDs.
4. **Reduce to a class-sized sample.** `reduce.py` kept 100 patients and every appointment, encounter and billing record that belongs to them.

## Phase 3. Conceptual and logical design

5. **EER diagram (conceptual).** Redrawn in textbook notation (Ch. 2-3): supertype/subtype circles (`d` disjoint, `o` overlapping), double line for total specialization, discriminators, identifiers bold and underlined, composite `( )` and derived `[ ]` attributes, associative entities with rounded corners.
6. **Logical design: EER mapped to relations (Ch. 4, pp. 202-213).** Each EER construct was mapped with the textbook's seven steps:

| EER construct | Relational result in MEDUSA |
|---|---|
| Strong entity | Table; identifier becomes the PRIMARY KEY |
| 1:M relationship | Foreign key on the "many" side (22 relationships; NOT NULL where the "one" end is mandatory) |
| 1:1 relationship (APPOINTMENT results in ENCOUNTER) | Foreign key AppointmentID in ENCOUNTER, the side that must participate |
| Weak-entity key pattern | ENCOUNTER_SERVICE keyed by its owner's key plus a partial identifier (EncounterID, LineNumber) |
| M:N relationship / associative entity | Table with a composite key: ENCOUNTER_DIAGNOSIS, ENCOUNTER_SERVICE, SERVICE_JUSTIFICATION, PATIENT_INSURANCE (own PolicyID because CLAIM references it) |
| Supertype/subtype | Subtype table shares the supertype key as PK and FK (PROVIDER, NURSE_PRACTITIONER, PHYSICIAN_ASSISTANT, NEW_PATIENT, CHRONIC_CARE_PATIENT); discriminator stored as a column (EmployeeType, ProviderType, IsNewPatient / IsChronicCare). Subtypes with no attributes (PHYSICIAN, CLINICAL_STAFF, ADMINISTRATIVE_STAFF) are enforced through the discriminator |
| Unary relationship (Supervises) | Self-referencing foreign key EMPLOYEE.SupervisorEmployeeID |
| Composite attribute | One column per component |
| Derived attribute | Not stored; calculated in a view |

7. **Normalization to 3NF (Ch. 4, pp. 215-224).** Functional dependencies were listed for every relation and checked against 1NF (atomic values, a primary key), 2NF (no partial dependencies; only the composite-key relations could fail) and 3NF (no transitive dependencies). PAYER was separated from INSURANCE_PLAN and the procedure fee kept in PROCEDURE_CODE for this reason. Five dependencies are kept on purpose (ENCOUNTER patient and provider, CLAIM ClaimSequence, the PATIENT subtype flags, NEW_PATIENT FirstVisitDate, Zip -> City, State), each documented with the constraint or trigger that keeps it consistent.
8. **Relational schema diagram** (`diagrams/Logical_Design.png`, Lucidchart page "Logical Design"): all 21 relations in textbook notation, one row of attributes per relation, primary keys bold and underlined, foreign keys italic, with the referenced table listed under each relation. The full mapping and normalization write-up is in `docs/Logical_Design.md`.
9. **ER diagram (logical, with keys and data types).** The same relations drawn in Lucidchart as a crow's-foot ERD, one entity per table with PK/FK markers and data types; this is the blueprint for the DDL. `docs/Schema_Reference.md` lists every column, data type, key and rule.
10. **Business rules BR-01 to BR-63.** Rewrote the rules around the visit cycle. Kept the provider subtypes (Physician, Nurse Practitioner, Physician Assistant) and the diagnosis/procedure entities.
11. **Aligned the dataset to the rules** (`v3.py`): removed out-of-scope attributes, added ENCOUNTER's patient and provider, added SERVICE_JUSTIFICATION for the M:N "Justifies" rule, and corrected rows that broke a rule (PCPs not accepting new patients, appointments without a location or past closing time, missing schedulers, rooming times).
12. **Foreign-key naming convention** (`v4.py`): a foreign key takes the name of the primary key it references; a role prefix is added only when two names would clash in one table (SupervisorEmployeeID, ProviderEmployeeID, SchedulerEmployeeID, CheckInEmployeeID, VitalsEmployeeID, PhysicianEmployeeID).

## Phase 4. Check Point 2 additions

13. **Feedback:** add insurance, claims and billing, appointment scheduling, and rules for the NEW and CHRONIC CARE patient subtypes.
14. **Business rules BR-64 to BR-94** (`docs/Business_Rules.docx`): Patient Types, Appointment Scheduling, Insurance, Claims, Statements and Payments.
15. **New entities** (`v5.py`): PAYER, INSURANCE_PLAN, PATIENT_INSURANCE, CLAIM, PATIENT_STATEMENT, NEW_PATIENT, CHRONIC_CARE_PATIENT; PAYMENT rebuilt around claims and statements; BookingChannel and InsuranceVerified added. PAYER kept as its own entity to avoid the transitive dependency PlanID -> PayerID -> PayerName (3NF).
16. **Validation.** `check_v5.py` tests every data-checkable rule against the dataset (result: no violations). `build_v5.py` produces the workbook with formulas for the derived attributes.
17. **Diagram layout.** The EER and ER diagrams were arranged top-down: LOCATION and EMPLOYEE at the top, staff hierarchy top right, visit cycle down the center (APPOINTMENT -> ENCOUNTER -> CLAIM / PATIENT_STATEMENT -> PAYMENT), patients and insurance on the left, diagnosis and procedure codes beside ENCOUNTER. The relational schema diagram covers the full 21-relation model, grouped by area: practice and staff, patients, scheduling and visits, insurance/claims/billing, reference codes.

## Phase 5. Repository structure

18. **Folders were defined by role in the project:**

| Folder | Why it exists | What goes in it |
|---|---|---|
| `docs/` | Requirements and design documentation that is graded | Business rules, logical design write-up (`Logical_Design.md`), schema reference, this outline, `MEDUSA_Presentation.pptx` (project presentation) |
| `docs/history/` | Earlier submissions, kept to show how the design evolved | Proposal, Check Point 1, BR-01 to BR-63 |
| `diagrams/` | Exported images of the design | `EER_Diagram.png` (conceptual), `Logical_Design.png` (relational schema in 3NF), `ER_Diagram.png` (logical, with keys and data types) |
| `data/` | The dataset in its readable form | `MEDUSA_Dataset.xlsx`: data dictionary, business-rules sheet, one sheet per table |
| `data/csv/` | The dataset in a load-ready form, one file per table, column names matching the tables | 21 CSV files |
| `tools/dataset/` | Scripts that create and check the dataset, so it can be regenerated | `gen_data.py` -> `reduce.py` -> `v3.py` -> `v4.py` -> `v5.py`, `check_v5.py`, `build_v5.py`, data dictionary (`dd_v3`-`dd_v5`) |
| `tools/sql/` | Single source for the table definitions | `ddl_tables.py` (CREATE TABLE bodies), `gen_ddl.py` (writes the table and load scripts) |
| `database/` | The physical database, as a SQL Server database project | See below |

| `database/` subfolder | Contents |
|---|---|
| `Tables/` | One `CREATE TABLE` per table |
| `Indexes/` | Indexes on foreign keys and search columns |
| `Views/` | Derived attributes and reports |
| `Triggers/` | Business rules that span tables |
| `Scripts/Load/` | INSERT scripts generated from `data/csv`, numbered in foreign-key order |
| `Scripts/` | `Deploy.ps1` (build and load) and `Verify.sql` (post-load checks) |
| `Tests/` | Integrity tests |

## Phase 6. Physical design and DDL (Ch. 5-7)

19. **Tables** (`database/Tables/`): data types sized to the data, `NOT NULL` for required attributes, `PRIMARY KEY`, `FOREIGN KEY` (including the composite key that enforces BR-63), `UNIQUE` (NPI, one rank per encounter, one claim per sequence) and `CHECK` constraints for single-row rules (e.g. BR-29 phone or email, BR-31 cancellation reason, BR-34 time order, BR-88 claim balances).
20. **Indexes** (`database/Indexes/`): nonclustered indexes on foreign keys and common search columns; filtered unique indexes for BR-54 (one primary diagnosis per encounter) and BR-81 (one active policy per coverage rank).
21. **Views** (`database/Views/`): `vw_ENCOUNTER_SERVICE_CHARGE` ([ChargeAmount], BR-61), `vw_CLAIM_TOTAL` ([TotalBilled], BR-87), `vw_CHRONIC_CARE_FOLLOWUP` (overdue follow-ups, BR-72), `vw_RULE_EXCEPTIONS` (time-based rules BR-54, 65, 75, 91).
22. **Triggers** (`database/Triggers/`): rules that need data from another table: subtype and collaboration rules (BR-03, 42-48, 64-71), PCP accepting new patients (BR-09), scheduling (BR-12, 15, 67, 71, 74), encounters (BR-17, 19-21, 76), claims (BR-84, 85, 89) and payments (BR-23, 92, 93).

## Phase 7. Loading the dataset

23. `data/csv/*.csv` -> `tools/sql/gen_ddl.py` -> `database/Scripts/Load/NN_TABLE.sql` (INSERT statements, parents before children; employees ordered so supervisors load first). Derived columns are skipped because the views calculate them.
24. `database/Scripts/Deploy.ps1` creates the MEDUSA database and runs, in order: tables, indexes, views, triggers, load scripts, `Verify.sql`. Every constraint and trigger is active during the load, so any row that breaks a rule stops the load with the rule number.

## Phase 8. Verification

25. **Results:**
- Project build: 0 errors, 0 warnings.
- 21 tables, 4,734 rows; every count matches its CSV.
- `DBCC CHECKCONSTRAINTS`: no violations; no untrusted constraints.
- `Tests/Integrity_Tests.sql`: 12 of 12 invalid inserts, updates and deletes rejected (foreign keys, delete of a referenced row, duplicate key, BR-09, 12, 15, 29, 31, 46, 54, 63, 92).
- `vw_RULE_EXCEPTIONS`: 18 appointments past their start time still Scheduled (BR-75) and 5 past-due statements still Sent (BR-91), because the dataset is dated 2026-11-16.

## Rules enforced outside the database

- BR-16 (appointment within location hours): hours are stored as text, so the scheduling application checks this.
- BR-44 / BR-49 (expired NP/PA certification): reported by query on CertExpirationDate.
