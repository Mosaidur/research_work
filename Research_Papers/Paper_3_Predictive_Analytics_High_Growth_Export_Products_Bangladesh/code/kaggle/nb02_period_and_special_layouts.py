# Notebook 02: period line for every file and the layout of the non-standard (single sheet) files.
import os, re, glob, zipfile
import xlrd, openpyxl

files = sorted(f for f in glob.glob("/kaggle/input/**/*.*", recursive=True) if f.lower().endswith((".xls", ".xlsx")))

def fyof(n):
    return n[:7]

def meta(n):
    m = re.search(r"_r(\d+)_(\d+)_", n)
    return (m.group(1), m.group(2)) if m else ("?", "?")

def sheets_and_head(path, nrows=8, sheet_pick=None):
    ext = path.lower().rsplit(".", 1)[-1]
    if ext == "xls":
        b = xlrd.open_workbook(path, on_demand=True)
        names = b.sheet_names()
        nm = sheet_pick(names) if sheet_pick else names[0]
        sh = b.sheet_by_name(nm)
        head = [[str(x)[:60] for x in sh.row_values(i)[:4]] for i in range(min(nrows, sh.nrows))]
        dims = (sh.nrows, sh.ncols)
        b.release_resources()
    else:
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        names = wb.sheetnames
        nm = sheet_pick(names) if sheet_pick else names[0]
        ws = wb[nm]
        head = []
        for i, r in enumerate(ws.iter_rows(values_only=True)):
            head.append([str(x)[:60] for x in list(r)[:4]])
            if i + 1 >= nrows:
                break
        dims = (ws.max_row, ws.max_column)
        wb.close()
    return names, nm, dims, head

def pick_details(names):
    for n in names:
        if re.search(r"detail|ditail|deatil|dtail", n, re.I):
            return n
    return names[0]

# 1) period line (row index 2) for every file
print("=== PERIOD LINES ===")
for f in files:
    n = os.path.basename(f)
    try:
        names, nm, dims, head = sheets_and_head(f, 5, pick_details)
        period = next((" ".join(r) for r in head if "eriod" in " ".join(r)), head[2][0] if len(head) > 2 else "?")
        rel, part = meta(n)
        print(f"{fyof(n)} r{rel} p{part} {n.rsplit('.',1)[-1]} sheets={len(names)} dims={dims} | {period.strip()[:70]}")
    except Exception as e:
        print(fyof(n), "ERR", str(e)[:80])

# 2) detail on special layouts: single-sheet or odd sheet names
print("\n=== SPECIAL LAYOUTS ===")
seen = 0
for f in files:
    n = os.path.basename(f)
    try:
        names, nm, dims, head = sheets_and_head(f, 14, None)
    except Exception:
        continue
    standard = any(re.search(r"8\s*dig", s, re.I) for s in names)
    if not standard:
        rel, part = meta(n)
        if fyof(n) == "2015-16" and (rel, part[-1]) not in {("x", "x")} and seen > 14 and part not in ("01", "02", "03", "04", "05", "06"):
            continue
        seen += 1
        if seen <= 14:
            print(f"\n--- {n[:40]}... r{rel} p{part} sheets={names} dims={dims}")
            for r in head:
                print(r)
print("\nspecial files total:", seen)
