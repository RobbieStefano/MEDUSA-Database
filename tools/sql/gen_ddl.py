"""Writes database/Tables/*.sql and database/Scripts/Load/*.sql."""
import csv, os, sys, datetime
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from ddl_tables import TABLES, LOAD_ORDER
DB = os.path.join(ROOT, "database")
HDR = "-- Generated from tools/sql/ddl_tables.py\n"

# ---- tables
os.makedirs(os.path.join(DB, "Tables"), exist_ok=True)
for name, body in TABLES:
    with open(os.path.join(DB, "Tables", f"{name}.sql"), "w", newline="\r\n") as f:
        f.write(HDR + f"CREATE TABLE dbo.{name}\n(" + body.rstrip() + "\n);\n")

# ---- column types (for quoting) parsed from the DDL bodies
def coltypes(body):
    out = {}
    for line in body.strip().splitlines():
        p = line.split()
        if p and not p[0].startswith(("CONSTRAINT", "--", "(", "REFERENCES")) and len(p) > 1 and p[0][0].isalpha() and p[0] not in ("CONSTRAINT",):
            out[p[0]] = p[1].upper()
    return out

def lit(v, typ):
    if v == "":
        return "NULL"
    if typ.startswith(("INT", "DECIMAL")):
        return v
    return "'" + v.replace("'", "''") + "'"

# ---- load scripts
LD = os.path.join(DB, "Scripts", "Load"); os.makedirs(LD, exist_ok=True)
for f in os.listdir(LD): os.remove(os.path.join(LD, f))
for i, name in enumerate(LOAD_ORDER, 1):
    body = dict(TABLES)[name]; types = coltypes(body)
    rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "csv", f"{name}.csv"), newline="")))
    cols = [c for c in rows[0].keys() if c in types]       # skips derived columns (ChargeAmount, TotalBilled)
    if name == "EMPLOYEE":                                   # supervisors before the people they supervise
        done, ordered, pending = set(), [], rows[:]
        while pending:
            nxt = [r for r in pending if r["SupervisorEmployeeID"] in ("", *done)]
            ordered += nxt; done |= {r["EmployeeID"] for r in nxt}; pending = [r for r in pending if r not in nxt]
        rows = ordered
    with open(os.path.join(LD, f"{i:02d}_{name}.sql"), "w", newline="\r\n") as out:
        out.write(f"-- Generated from data/csv/{name}.csv\nSET NOCOUNT ON;\n")
        for b in range(0, len(rows), 200):
            out.write(f"INSERT INTO dbo.{name} ({', '.join(cols)}) VALUES\n")
            out.write(",\n".join("    (" + ", ".join(lit(r[c], types[c]) for c in cols) + ")" for r in rows[b:b + 200]))
            out.write(";\n")
        out.write(f"DECLARE @n INT = (SELECT COUNT(*) FROM dbo.{name});\nPRINT '{name}: ' + CAST(@n AS VARCHAR(10)) + ' rows (expected {len(rows)})';\n")
print("tables:", len(TABLES), "load scripts:", len(LOAD_ORDER))
