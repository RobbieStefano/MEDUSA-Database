# MEDUSA Clinic Database

Business Database Management Systems group project (*Modern Database Management*, 12th ed., Hoffer, Ramesh & Topi).
MEDUSA is an outpatient clinic database covering patients, appointment scheduling, clinical encounters, diagnoses and services, insurance, claims, patient statements and payments.

See [`docs/Process_Outline.md`](docs/Process_Outline.md) for the step-by-step process from proposal to tested database.

| Folder | Contents |
|---|---|
| `docs/` | Business rules (BR-01 to BR-94), schema reference, process outline |
| `docs/history/` | Earlier submissions (proposal, Check Point 1, BR-01 to BR-63) |
| `diagrams/` | ER (logical) and EER (conceptual) diagrams |
| `data/` | Mock dataset workbook (data dictionary, business-rules sheet, one sheet per table) |
| `data/csv/` | One CSV per table, used to load the database |
| `tools/dataset/` | Scripts that generate and validate the mock dataset |
| `tools/sql/` | Table definitions and the generator for the DDL and load scripts |
| `database/` | SQL Server database project: tables, indexes, views, triggers, load scripts, tests |

All data is simulated. Names, contact details, IDs and fees are fictional; ICD-10 and CPT code values are real codes.
