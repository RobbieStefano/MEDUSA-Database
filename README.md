# MEDUSA Clinic Database

Group project for Business Database Management Systems (textbook: *Modern Database Management*, 12th ed., Hoffer, Ramesh & Topi).
MEDUSA is an outpatient clinic database covering patients, appointment scheduling, the visit (encounter), diagnoses and services, insurance, claims, patient statements and payments.

## What's in this repository

| Folder | Contents |
|---|---|
| `docs/` | Current business rules (BR-01 to BR-94), the schema reference used for the SQL DDL, and the project log |
| `docs/history/` | Earlier submissions: Project 1 proposal, Check Point 1 rules and preliminary ER/EER, the BR-01 to BR-63 rules |
| `diagrams/` | Exports of the ER (relational) and EER (conceptual) diagrams from Lucidchart |
| `data/` | The mock dataset workbook (README, data dictionary, business-rules sheet and one sheet per table) |
| `data/csv/` | One CSV per table, in load order, for bulk-loading into SQL Server |
| `tools/dataset/` | Python scripts that generate and validate the mock dataset (reproducible end to end) |
| `database/` | SQL Server Database Project (Visual Studio / SSDT): DDL, constraints, triggers, views, load scripts |

Start with `docs/PROJECT_LOG.md` for the history of design decisions.

## Diagrams

The editable diagrams live in Lucidchart (document "MEDUSA Visit Cycle - ER Diagram", pages *ER Diagram* and *EER Diagram*). The PNGs in `diagrams/` are snapshots; re-export them when the diagrams change.

## Conventions

- Table names in UPPER_SNAKE_CASE; column names in CamelCase.
- A foreign key has the same name as the primary key it references (`PATIENT.LocationID -> LOCATION.LocationID`). A role prefix is added only when two names would clash in one table (`SupervisorEmployeeID`, `ProviderEmployeeID`, `SchedulerEmployeeID`, `CheckInEmployeeID`, `VitalsEmployeeID`, `PhysicianEmployeeID`).
- Derived attributes (`[ChargeAmount]`, `[TotalBilled]`) are calculated, never typed in.
- All data is simulated: names, addresses, phones (555-01xx), emails (example.com), IDs, member numbers and fees are fictional. ICD-10 and CPT code values are real codes.

## Tooling

- **VS Code** with Microsoft's **SQL Server (mssql)** extension and the **SQL Database Projects** extension (connect, run queries, build the `database/` project).
- **SQL Server Express LocalDB** (a local SQL Server for development) and the **.NET SDK** (used to build the SQL project).
- Git and the GitHub CLI for version control.
