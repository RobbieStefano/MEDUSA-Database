# Dataset pipeline

Run from this folder with Python 3 and `openpyxl`. Each step reads the previous step's pickle.

| Step | Script | Output | What it does |
|---|---|---|---|
| 1 | `gen_data.py` | `data.pkl` | Generates a full simulated 2026 clinic year (already included, so this step is optional) |
| 2 | `reduce.py` | `small.pkl` | Samples 100 patients and renumbers appointments/encounters |
| 3 | `v3.py` | `v3.pkl` | Aligns the data to BR-01 to BR-63 |
| 4 | `v4.py` | `v4.pkl` | Renames foreign keys to the referenced primary key's name |
| 5 | `v5.py` | `v5.pkl` | Adds insurance, claims, statements, payments, booking channel and patient subtypes (BR-64 to BR-94) |
| 6 | `check_v5.py` | (prints) | Validates the data-checkable business rules; should print `violations: none` |
| 7 | `build_v5.py v5.pkl ../../data/MEDUSA_Dataset.xlsx` | workbook | Builds the Excel workbook (formulas for derived attributes) |

`dd_v3.py` -> `dd_v4.py` -> `dd_v5.py` hold the data dictionary, table descriptions and the business-rules sheet content; each layer imports the previous one.
`build_small.py`, `build_v3.py`, `build_v4.py` are earlier workbook builders kept for history; `build_v5.py` is current.
