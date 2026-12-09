# SQL Server database project

Create the project here from Visual Studio: **File -> New -> Project -> SQL Server Database Project**, name it `MEDUSA`, location = this folder, and tick "Place solution and project in the same directory".

Planned layout inside the project:

| Folder | Contents |
|---|---|
| `Tables/` | One `CREATE TABLE` file per table, with PK, FK, NOT NULL and CHECK constraints |
| `Views/` | Derived attributes and reports (e.g. claim totals, overdue chronic-care follow-ups) |
| `Triggers/` | Rules a constraint cannot express (marked "Trigger" on the dataset's BUSINESS_RULES sheet) |
| `Indexes/` | Indexes on frequently searched foreign keys |
| `Scripts/` | Post-deployment data load from `../data/csv/` |

Build order for foreign keys: LOCATION, PAYER, DIAGNOSIS_CODE, PROCEDURE_CODE -> EMPLOYEE -> PROVIDER -> NURSE_PRACTITIONER, PHYSICIAN_ASSISTANT -> INSURANCE_PLAN -> PATIENT -> NEW_PATIENT, CHRONIC_CARE_PATIENT, PATIENT_INSURANCE -> APPOINTMENT -> ENCOUNTER -> ENCOUNTER_DIAGNOSIS, ENCOUNTER_SERVICE -> SERVICE_JUSTIFICATION -> CLAIM, PATIENT_STATEMENT -> PAYMENT.

See `../docs/Schema_Reference.md` for every column, type, key and rule.
