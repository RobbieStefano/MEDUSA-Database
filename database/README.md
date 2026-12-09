# SQL Server database project

The project is an SDK-style SQL project (`MEDUSA.sqlproj`), which works in VS Code (SQL Database Projects extension) and, if anyone in the group prefers it, in Visual Studio. Build it with `dotnet build` and deploy the result to LocalDB.

Layout:

| Folder | Contents |
|---|---|
| `Tables/` | One `CREATE TABLE` per table with PK, FK, NOT NULL, UNIQUE and CHECK constraints (generated) |
| `Indexes/` | Indexes on foreign keys and search columns, filtered unique indexes |
| `Views/` | Derived attributes and reports |
| `Triggers/` | Cross-table business rules |
| `Scripts/Load/` | INSERT scripts generated from `../data/csv/` |
| `Scripts/Deploy.ps1` | Creates the database, runs all of the above in order, loads and verifies |
| `Tests/` | Integrity tests |

See `../docs/SQL_Build_Guide.md` for the full walkthrough and `../docs/Schema_Reference.md` for every column.
