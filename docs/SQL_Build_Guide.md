# From dataset to SQL Server: how the MEDUSA database is built

This is the path from the design documents to a running database, and how to rebuild it.

## 1. Conceptual design -> logical design (Lucid EER -> ER)

| Conceptual (EER, Ch. 2-3) | Logical (ER / relations, Ch. 4) |
|---|---|
| Strong entity (LOCATION, PATIENT, ...) | One table; identifier becomes the PRIMARY KEY |
| 1:M relationship | Foreign key on the "many" side, named after the referenced primary key (Ch. 4, Step 2) |
| M:N relationship / associative entity | Its own table with a composite key: ENCOUNTER_DIAGNOSIS, ENCOUNTER_SERVICE, SERVICE_JUSTIFICATION, PATIENT_INSURANCE (Steps 3-4) |
| Supertype/subtype (EMPLOYEE, PROVIDER, PATIENT) | Subtype table shares the supertype's key as PK and FK; the discriminator becomes a column (EmployeeType, ProviderType, IsNewPatient / IsChronicCare). Subtypes with no attributes (PHYSICIAN, CLINICAL_STAFF, ADMINISTRATIVE_STAFF) are enforced through the discriminator instead of a table |
| Unary relationship (Supervises) | Self-referencing FK: EMPLOYEE.SupervisorEmployeeID |
| Composite attribute (Address, Vitals, PatientType) | One column per component |
| Derived attribute ([ChargeAmount], [TotalBilled]) | Not stored; calculated in a view |

`docs/Schema_Reference.md` lists every column, type, key and rule.

## 2. Logical design -> physical design (DDL, Ch. 5-6)

All SQL lives in the SQL project `database/MEDUSA.sqlproj`:

| Folder | What it does | Textbook link |
|---|---|---|
| `Tables/` | `CREATE TABLE` with data types, `NOT NULL`, `PRIMARY KEY`, `FOREIGN KEY`, `UNIQUE`, `CHECK` | Ch. 5 field design, Ch. 6 DDL |
| `Indexes/` | Indexes on foreign keys and search columns; filtered unique indexes for BR-54 and BR-81 | Ch. 5 indexes |
| `Views/` | Derived attributes (`vw_ENCOUNTER_SERVICE_CHARGE`, `vw_CLAIM_TOTAL`), follow-up report (`vw_CHRONIC_CARE_FOLLOWUP`), time-based rule checks (`vw_RULE_EXCEPTIONS`) | Ch. 6 views |
| `Triggers/` | Rules that span tables and cannot be a CHECK (marked "Trigger" on the dataset's BUSINESS_RULES sheet) | Ch. 7 triggers |
| `Scripts/Load/` | INSERT scripts generated from `data/csv`, one per table, in foreign-key order | |
| `Tests/` | Integrity tests: each tries something the design must reject | |

`database/Tables/*.sql` and `database/Scripts/Load/*.sql` are generated: edit `tools/sql/ddl_tables.py` (table DDL) or the CSVs, then run `python tools/sql/gen_ddl.py`.

## 3. Connecting the dataset to the database

```
data/MEDUSA_Dataset.xlsx  --(tools/dataset pipeline)-->  data/csv/*.csv
data/csv/*.csv            --(tools/sql/gen_ddl.py)----->  database/Scripts/Load/NN_TABLE.sql  (INSERT ... VALUES)
Deploy.ps1                --(sqlcmd)------------------->  SQL Server: create DB -> tables -> indexes/views/triggers -> load -> verify
```

The data loads with every constraint and trigger switched on, so a row that breaks a key or rule stops the load with the rule number in the error. Derived columns in the CSVs (ChargeAmount, TotalBilled) are skipped because the views calculate them.

## 4. Rebuild it

Requires SQL Server (Express or LocalDB), `sqlcmd`, and the .NET SDK (to build the project).

```powershell
cd database
dotnet build                                      # checks every object and reference compiles
.\Scripts\Deploy.ps1                              # drops and recreates MEDUSA on .\SQLEXPRESS, loads data, verifies
.\Scripts\Deploy.ps1 -Server "(localdb)\MSSQLLocalDB"   # teammates using LocalDB
sqlcmd -S "lpc:.\SQLEXPRESS" -E -C -I -d MEDUSA -i Tests\Integrity_Tests.sql
```

In VS Code (mssql extension): connect to server `.\SQLEXPRESS`, Windows Authentication, Trust server certificate on, database `MEDUSA`.

## 5. Results of the first build (2026-12-09)

- `dotnet build`: 0 errors, 0 warnings.
- 21 tables, 4,734 rows loaded; every row count matches its CSV.
- `DBCC CHECKCONSTRAINTS`: no violations; 0 untrusted constraints.
- `Tests/Integrity_Tests.sql`: 12 of 12 rejected as expected.
- `vw_RULE_EXCEPTIONS`: 18 appointments still Scheduled after their start time (BR-75) and 5 statements past due but still Sent (BR-91). These exist because the mock data was generated as of 2026-11-16; they are what the view is meant to catch.

## 6. Rules enforced outside the database

- BR-16 (appointment within location hours): hours are stored as text, so this is checked by the scheduling application, not a constraint.
- BR-44 / BR-49 (expired NP/PA certification): reported through queries on CertExpirationDate.
- Triggers check the row being inserted or updated. Changing a referenced row later (for example an employee's EmployeeType) is not re-checked.
