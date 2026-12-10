# %% [markdown]
# # Notebook 01: Inventory and layout profile (Paper 3, Phases 1 and 2)
# Reads every EPB country-wise export workbook in the attached dataset, writes a manifest
# (name, size, SHA-256, fiscal year, period, release, part), lists sheet names per file, and prints the
# first rows of one sample workbook per (fiscal year, extension). Nothing is modified.
# Outputs go to /kaggle/working: manifest.csv, sheets.csv, profile_report.md

# %%
import os, re, hashlib, zipfile, glob, json, time
import pandas as pd

INPUT_ROOT = "/kaggle/input"
files = sorted(glob.glob(os.path.join(INPUT_ROOT, "**", "*.*"), recursive=True))
files = [f for f in files if os.path.isfile(f)]
print("files found:", len(files))
print("extensions:", pd.Series([os.path.splitext(f)[1].lower() for f in files]).value_counts().to_dict())

# %%
def sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            b = fh.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()

def parse_name(name):
    # pattern: <FY>_<period label>_r<release>_<part>_Country_Wise_Export_Goods...
    fy = name[:7] if re.match(r"\d{4}-\d{2}", name[:7]) else None
    m = re.search(r"_r(\d+)_(\d+)_", name)
    release = int(m.group(1)) if m else None
    part = int(m.group(2)) if m else None
    return fy, release, part

rows = []
for f in files:
    name = os.path.basename(f)
    fy, rel, part = parse_name(name)
    rows.append(dict(path=f, name=name, ext=os.path.splitext(name)[1].lower(),
                     size_bytes=os.path.getsize(f), fy=fy, release=rel, part=part,
                     sha256=sha256(f)))
manifest = pd.DataFrame(rows)
manifest.to_csv("/kaggle/working/manifest.csv", index=False)
print(manifest.groupby("fy").size())

# %%
# Sheet names per spreadsheet (fast: xlsx via zip, xls via xlrd on-demand)
import xlrd
sheet_rows = []
for r in manifest.itertuples():
    if r.ext == ".xlsx":
        try:
            with zipfile.ZipFile(r.path) as z:
                wb = z.read("xl/workbook.xml").decode("utf-8", "ignore")
            sheets = re.findall(r'<sheet [^>]*name="([^"]+)"', wb)
        except Exception as e:
            sheets = [f"ERROR {e}"]
    elif r.ext == ".xls":
        try:
            book = xlrd.open_workbook(r.path, on_demand=True)
            sheets = book.sheet_names()
            book.release_resources()
        except Exception as e:
            sheets = [f"ERROR {e}"]
    else:
        continue
    sheet_rows.append(dict(name=r.name, fy=r.fy, ext=r.ext, n_sheets=len(sheets), sheets=" | ".join(sheets)))
sheets_df = pd.DataFrame(sheet_rows)
sheets_df.to_csv("/kaggle/working/sheets.csv", index=False)
print(sheets_df.groupby(["ext", "sheets"]).size().sort_values(ascending=False).head(20))

# %%
# Deep sample: first and last file of each (fy, ext) group
def head_rows(path, ext, sheet_name=None, n=25):
    if ext == ".xlsx":
        import openpyxl
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        names = wb.sheetnames
        ws = wb[sheet_name] if sheet_name in names else wb[names[0]]
        out = []
        for i, row in enumerate(ws.iter_rows(values_only=True)):
            out.append(list(row)[:8])
            if i + 1 >= n:
                break
        dims = (ws.max_row, ws.max_column)
        wb.close()
        return names, dims, out
    book = xlrd.open_workbook(path)
    names = book.sheet_names()
    sh = book.sheet_by_name(sheet_name) if sheet_name in names else book.sheet_by_index(0)
    out = [sh.row_values(i)[:8] for i in range(min(n, sh.nrows))]
    return names, (sh.nrows, sh.ncols), out

report = ["# Layout profile\n"]
sample = (manifest[manifest.ext.isin([".xls", ".xlsx"])]
          .sort_values(["fy", "release", "part"]).groupby(["fy", "ext"]).agg(path=("path", "first"), name=("name", "first")).reset_index())
for r in sample.itertuples():
    report.append(f"\n## {r.fy} {r.ext}: {r.name}\n")
    for sn in ["Country Details", "8 Digit", "2 Digit"]:
        try:
            names, dims, out = head_rows(r.path, r.ext, sn)
            report.append(f"Sheets: {names}\n\nSheet `{sn}` dims={dims}\n")
            report.append("```\n" + "\n".join(str(x) for x in out[:15]) + "\n```\n")
        except Exception as e:
            report.append(f"Sheet `{sn}`: ERROR {e}\n")
open("/kaggle/working/profile_report.md", "w", encoding="utf-8").write("\n".join(report))
print("profile_report.md written; groups profiled:", len(sample))

# %%
print(open("/kaggle/working/profile_report.md", encoding="utf-8").read()[:6000])
