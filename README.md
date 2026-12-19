# MEDUSA Clinic Database

Business Database Management Systems group project.
MEDUSA is an outpatient clinic database covering patients, appointment scheduling, clinical encounters, diagnoses and services, insurance, claims, patient statements and payments. 

**ALL DATA IS RANDOMLY SIMULATED AND CREATED FROM THE GROUND UP, FAKE NAMES AND FAKE IDENTITIES USED FOR THE PURPOSE OF A CLASS PROJECT ON DATABASE DESIGN, INFRASTRUCTURE AND SQL QUERYING**

See [`docs/Process_Outline.md`](docs/Process_Outline.md) for the step-by-step process from proposal to tested database.

| Folder | Contents |
|---|---|
| `docs/` | Business rules (BR-01 to BR-94), logical design (EER to relations, 1NF-3NF), schema reference, process outline, project presentation |
| `docs/history/` | Earlier submissions (proposal, Check Point 1, BR-01 to BR-63) |
| `diagrams/` | EER (conceptual), relational schema (logical design in 3NF) and ER (keys and data types) diagrams |
| `data/` | Mock dataset workbook (data dictionary, business-rules sheet, one sheet per table) |
| `data/csv/` | One CSV per table, used to load the database |
| `tools/dataset/` | Scripts that generate and validate the mock dataset |
| `tools/sql/` | Table definitions and the generator for the DDL and load scripts |
| `database/` | SQL Server database project: tables, indexes, views, triggers, load scripts, tests |

All data is simulated. Names, contact details, IDs and fees are fictional; ICD-10 and CPT code values are real codes.
