"""Build the MEDUSA mock dataset workbook from data.pkl."""
import pickle, sys
from datetime import date, datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

T = pickle.load(open(sys.argv[1], "rb"))
OUT = sys.argv[2]

# (type, key, references, description)  key: PK, FK, PK/FK, or ""
from dd_v5 import DD, GROUPS, TABLE_DESC, NOTES, HOOKS, BR
PKS = {t: ", ".join(c for c, v in DD[t].items() if v[1] in ("PK", "PK/FK")) for t in DD}
F = "Arial"
HDR_FILL = PatternFill("solid", start_color="1F4E5F")
HDR_FONT = Font(name=F, bold=True, color="FFFFFF", size=10)
BODY = Font(name=F, size=10)
TITLE = Font(name=F, bold=True, size=14)
SUB = Font(name=F, bold=True, size=11)
NOTE = Font(name=F, size=10, italic=True, color="555555")
thin = Side(style="thin", color="D0D7DC")
CURRENCY = '$#,##0.00'
DATE_FMT = 'yyyy-mm-dd'
DT_FMT = 'yyyy-mm-dd hh:mm'

wb = Workbook()
wb.properties.creator = "MEDUSA Project Team"
ws0 = wb.active
ws0.title = "README"
wsd = wb.create_sheet("DATA_DICTIONARY")

order = [t for _, ts in GROUPS for t in ts]
assert set(order) == set(T.keys()) == set(DD.keys()), (set(T) ^ set(DD))
col_letter = {}

for t in order:
    rows = T[t]
    cols = list(DD[t].keys())
    if rows:
        assert list(rows[0].keys()) == cols, (t, list(rows[0].keys()), cols)
    ws = wb.create_sheet(t)
    for j, c in enumerate(cols, 1):
        cell = ws.cell(row=1, column=j, value=c)
        cell.font, cell.fill = HDR_FONT, HDR_FILL
        cell.alignment = Alignment(vertical="center")
    col_letter[t] = {c: get_column_letter(j) for j, c in enumerate(cols, 1)}
    for i, r in enumerate(rows, 2):
        for j, c in enumerate(cols, 1):
            v = r[c]
            cell = ws.cell(row=i, column=j, value=v)
            cell.font = BODY
            typ = DD[t][c][0]
            if isinstance(v, datetime):
                cell.number_format = DT_FMT
            elif isinstance(v, date):
                cell.number_format = DATE_FMT
            elif typ == "Currency":
                cell.number_format = CURRENCY
            elif typ == "Percent":
                cell.number_format = '0%'
            elif typ == "Text" and v is not None:
                cell.number_format = '@'
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(cols))}{max(2, len(rows) + 1)}"
    for j, c in enumerate(cols, 1):
        sample = [len(str(r[c])) for r in rows[:200] if r[c] is not None]
        w = max([len(c)] + sample) + 2
        if DD[t][c][0] == "Date-time": w = max(w, 17)
        if DD[t][c][0] == "Date": w = max(w, 12)
        ws.column_dimensions[get_column_letter(j)].width = min(w, 48)
    ws.row_dimensions[1].height = 20

# ---------------------------------------------------------------- formulas for derived attributes
n_pc = len(T["PROCEDURE_CODE"]) + 1
es = wb["ENCOUNTER_SERVICE"]; L = col_letter["ENCOUNTER_SERVICE"]; P = col_letter["PROCEDURE_CODE"]
for i in range(2, len(T["ENCOUNTER_SERVICE"]) + 2):
    es[f"{L['ChargeAmount']}{i}"] = (f"={L['Units']}{i}*INDEX(PROCEDURE_CODE!${P['StandardFee']}$2:${P['StandardFee']}${n_pc},"
                                     f"MATCH({L['CPTCode']}{i},PROCEDURE_CODE!${P['CPTCode']}$2:${P['CPTCode']}${n_pc},0))")
    es[f"{L['ChargeAmount']}{i}"].number_format = CURRENCY

cl = wb["CLAIM"]; LC = col_letter["CLAIM"]; n_es = len(T["ENCOUNTER_SERVICE"]) + 1
for i in range(2, len(T["CLAIM"]) + 2):
    cl[f"{LC['TotalBilled']}{i}"] = (f"=SUMIFS(ENCOUNTER_SERVICE!${L['ChargeAmount']}$2:${L['ChargeAmount']}${n_es},"
                                     f"ENCOUNTER_SERVICE!${L['EncounterID']}$2:${L['EncounterID']}${n_es},{LC['EncounterID']}{i})")
    cl[f"{LC['TotalBilled']}{i}"].number_format = CURRENCY

# ---------------------------------------------------------------- README
ws0["A1"] = "MEDUSA Clinic - Dataset aligned to the Business Rules (BR-01 to BR-94)"; ws0["A1"].font = TITLE
notes = NOTES
r = 3
for n in notes:
    ws0.cell(row=r, column=1, value=n).font = BODY
    ws0.cell(row=r, column=1).alignment = Alignment(wrap_text=True, vertical="top")
    ws0.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)
    ws0.row_dimensions[r].height = 44
    r += 1
r += 1
hdr = ["Group", "Table (sheet)", "Rows", "Primary key", "Foreign keys", "What it holds"]
for j, h in enumerate(hdr, 1):
    c = ws0.cell(row=r, column=j, value=h); c.font, c.fill = HDR_FONT, HDR_FILL
r += 1
for g, ts in GROUPS:
    for t in ts:
        fks = "; ".join(f"{c} -> {v[2]}" for c, v in DD[t].items() if v[1] in ("FK", "PK/FK"))
        vals = [g, t, f"=COUNTA({t}!$A:$A)-1", PKS[t], fks, TABLE_DESC[t]]
        for j, v in enumerate(vals, 1):
            c = ws0.cell(row=r, column=j, value=v); c.font = BODY
            c.alignment = Alignment(wrap_text=True, vertical="top")
        ws0.cell(row=r, column=3).number_format = '#,##0'
        r += 1
r += 1
ws0.cell(row=r, column=1, value="Hooks for the ER / EER design").font = SUB
r += 1
hooks = HOOKS
for h in hooks:
    c = ws0.cell(row=r, column=1, value=h); c.font = BODY; c.alignment = Alignment(wrap_text=True, vertical="top")
    ws0.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)
    ws0.row_dimensions[r].height = 44
    r += 1
for j, w in enumerate([22, 25, 8, 30, 60, 70], 1):
    ws0.column_dimensions[get_column_letter(j)].width = w

# ---------------------------------------------------------------- DATA_DICTIONARY
dhdr = ["Table", "Column", "Data type", "Key", "References", "Description", "Example value"]
for j, h in enumerate(dhdr, 1):
    c = wsd.cell(row=1, column=j, value=h); c.font, c.fill = HDR_FONT, HDR_FILL
r = 2
for t in order:
    for c, (typ, key, ref, desc) in DD[t].items():
        ex = next((row[c] for row in T[t] if row[c] is not None), None)
        if c in ("ChargeAmount", "TotalBilled"):
            ex = "(formula)"
        if isinstance(ex, datetime): ex = ex.strftime("%Y-%m-%d %H:%M")
        elif isinstance(ex, date): ex = ex.strftime("%Y-%m-%d")
        vals = [t, c, typ, key or None, ref or None, desc, str(ex) if ex is not None else None]
        for j, v in enumerate(vals, 1):
            cell = wsd.cell(row=r, column=j, value=v); cell.font = BODY
            cell.alignment = Alignment(wrap_text=(j == 6), vertical="top")
        r += 1
wsd.freeze_panes = "A2"
wsd.auto_filter.ref = f"A1:G{r - 1}"
for j, w in enumerate([22, 24, 11, 7, 32, 70, 34], 1):
    wsd.column_dimensions[get_column_letter(j)].width = w

print("saved", OUT)

# ---------------------------------------------------------------- BUSINESS_RULES
wsb = wb.create_sheet("BUSINESS_RULES", 2)
for j, h in enumerate(["Rule", "What it says", "Where it lives", "How SQL will enforce it", "Data checked"], 1):
    c = wsb.cell(row=1, column=j, value=h); c.font, c.fill = HDR_FONT, HDR_FILL
for i, (rid, txt, where, how) in enumerate(BR, 2):
    for j, v in enumerate([rid, txt, where, how, "Yes"], 1):
        c = wsb.cell(row=i, column=j, value=v); c.font = BODY; c.alignment = Alignment(wrap_text=True, vertical="top")
for j, w in enumerate([11, 62, 40, 34, 12], 1):
    wsb.column_dimensions[get_column_letter(j)].width = w
wsb.freeze_panes = "A2"
wb.save(OUT)
