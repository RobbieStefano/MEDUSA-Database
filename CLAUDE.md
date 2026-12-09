# MEDUSA Database: project instructions

Group project for Business Database Management Systems (*Modern Database Management*, 12th ed., Hoffer, Ramesh & Topi). Read `docs/PROJECT_LOG.md` for the history of decisions and `docs/SQL_Build_Guide.md` for how the database is built.

## Environment
- Windows PC, SQL Server 2022 Express at `.\SQLEXPRESS` (sqlcmd: `-S "lpc:.\SQLEXPRESS" -E -C -I`), database `MEDUSA`.
- Rebuild everything: `cd database; .\Scripts\Deploy.ps1`. Build check: `cd database; dotnet build`.
- Tests: `sqlcmd -S "lpc:.\SQLEXPRESS" -E -C -I -d MEDUSA -i database\Tests\Integrity_Tests.sql` (all must PASS).

## Conventions
- Tables UPPER_SNAKE_CASE, columns CamelCase.
- A foreign key has the same name as the primary key it references; add a role prefix only when two names would clash in one table (SupervisorEmployeeID, ProviderEmployeeID, SchedulerEmployeeID, CheckInEmployeeID, VitalsEmployeeID, PhysicianEmployeeID).
- Constraint names: PK_TABLE, FK_TABLE_REFERENCED, UQ_TABLE_x, CK_TABLE_x, IX_/UX_ for indexes, TR_TABLE_Rules for triggers, vw_ for views.
- Tag each constraint or trigger with the business rule it enforces (`-- BR-xx`). Trigger errors use `THROW 500xx, 'BR-xx: ...'`.
- Derived attributes ([ChargeAmount], [TotalBilled]) are never stored; they come from views.

## Generated files: do not edit by hand
- `database/Tables/*.sql` and `database/Scripts/Load/*.sql` come from `python tools/sql/gen_ddl.py` (sources: `tools/sql/ddl_tables.py` and `data/csv/*.csv`).
- `data/csv/*` and `data/MEDUSA_Dataset.xlsx` come from the pipeline in `tools/dataset/README.md`; `check_v5.py` must print `violations: none`.

## Diagrams
- Textbook notation on the EER: d/o circles with discriminator labels, double line = total specialization, identifiers bold and underlined, composite `( )`, derived `[ ]`, associative entities shown only with rounded corners (no label).
- Diagrams are edited in Lucidchart; re-export PNGs to `diagrams/` after changes.

## Working rules
- Business rules live in `docs/Business_Rules.docx` (BR-01 to BR-94); any schema change needs a matching rule and a log entry in `docs/PROJECT_LOG.md`.
- Copy textbook question wording exactly when answering homework from the book.
- Commit with clear messages; keep the log updated.
