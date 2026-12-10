# Notebook 03: parse the full-year (July-June) EPB releases and build the HS-2/4/6/8 annual tables.
# Layout facts used (from notebook 01 and 02 output):
#  * Standard workbook: sheets named like '2 Digit','4 Digit','6 Digit','8 Digit' (spelling varies), data starts below a 5-row header,
#    column A = label ('XX: COUNTRY' rows, then 'CODE: description' rows), column B = value in US$.
#  * FY2015-16: one sheet per file, six parts per release: p03=2-digit, p04=4-digit, p05=6-digit, p06=8-digit;
#    columns B = volume, C = thousand Taka, D = US$.
#  * Full-year release = file name contains the Bangla label for July-June.
import os, re, glob, time, warnings
import numpy as np
import pandas as pd
warnings.filterwarnings("ignore")

t0 = time.time()
files = sorted(f for f in glob.glob("/kaggle/input/**/*.*", recursive=True) if f.lower().endswith((".xls", ".xlsx")))
JUNE = "জুলাই-জুন"  # Bangla: July-June
HS = re.compile(r"^\s*(\d{2,8})\s*:\s*(.*)$")
CTRY = re.compile(r"^\s*([A-Z]{2,3})\s*:\s*(.*)$")
LEVEL_PAT = {8: r"^\s*8\s*dig", 6: r"^\s*6\s*dig", 4: r"^\s*4\s*dig", 2: r"^\s*2\s*dig"}
PART_LEVEL = {"03": 2, "04": 4, "05": 6}
log = []

def fy_of(path):
    return int(os.path.basename(path)[:4])

def part_of(path):
    m = re.search(r"_r(\d+)_(\d+)_", os.path.basename(path))
    return (m.group(1), m.group(2)) if m else (None, None)

def sheet_for(path, level):
    xl = pd.ExcelFile(path)
    for nm in xl.sheet_names:
        if re.search(LEVEL_PAT[level], nm, re.I):
            return xl, nm
    return xl, None

def parse(df, vcol, qcol=None, tcol=None):
    # Layout A (xls): country and HS labels both in column 0, value in column vcol.
    # Layout B (xlsx 2017+): country label in column 0, HS label in column 1 (column 0 empty), value in column 2.
    rows = []
    ccode = cname = None
    n = df.shape[1]
    nr = len(df)
    def col(i):
        if i is None or i >= n:
            return [np.nan] * nr
        return pd.to_numeric(df.iloc[:, i], errors="coerce").tolist()
    c0 = df.iloc[:, 0].tolist()
    c1 = df.iloc[:, 1].tolist() if n > 1 else [None] * nr
    V1, V2, Q, T = col(vcol), col(2), col(qcol), col(tcol)
    for i in range(nr):
        a, b = c0[i], c1[i]
        if isinstance(a, str):
            m = HS.match(a)
            if m:
                if ccode is not None:
                    rows.append((ccode, cname, m.group(1), m.group(2).strip(), V1[i], Q[i], T[i]))
                continue
            m = CTRY.match(a)
            if m:
                ccode, cname = m.group(1), m.group(2).strip()
                continue
        elif isinstance(b, str) and ccode is not None:
            m = HS.match(b)
            if m:
                rows.append((ccode, cname, m.group(1), m.group(2).strip(), V2[i], np.nan, np.nan))
    return pd.DataFrame(rows, columns=["ccode", "country", "code", "desc", "usd", "qty", "taka"])

def read_standard(path, level):
    xl, nm = sheet_for(path, level)
    if nm is None:
        return None
    df = xl.parse(nm, header=None)
    return parse(df, 1)

def read_2015(path):
    df = pd.read_excel(path, sheet_name=0, header=None)
    return parse(df, 3, 1, 2)

# ---- choose the annual files
by_fy = {}
for f in files:
    if JUNE in os.path.basename(f) or "July-June" in os.path.basename(f):
        by_fy.setdefault(fy_of(f), []).append(f)
print("FY with a July-June file:", sorted(by_fy))
print("FY without:", sorted(set(range(2010, 2027)) - set(by_fy)))

tables = {}   # (fy, level) -> DataFrame
for fy, cands in sorted(by_fy.items()):
    if fy == 2015:
        for f in cands:
            r, p = part_of(f)
            if p == "01":
                try:
                    d = read_2015(f)
                    tables[(fy, 8)] = d[d.code.str.len() == 8]
                    log.append((fy, os.path.basename(f)[:50], "parsed level 8 from part 01", len(tables[(fy, 8)])))
                except Exception as e:
                    log.append((fy, os.path.basename(f)[:50], "ERROR " + str(e)[:80], 0))
            if p in PART_LEVEL:
                try:
                    tables[(fy, PART_LEVEL[p])] = read_2015(f)
                    log.append((fy, os.path.basename(f)[:50], f"parsed level {PART_LEVEL[p]}", len(tables[(fy, PART_LEVEL[p])])))
                except Exception as e:
                    log.append((fy, os.path.basename(f)[:50], "ERROR " + str(e)[:80], 0))
        continue
    done = False
    for f in cands:
        try:
            got = {}
            for lv in (8, 6, 4, 2):
                d = read_standard(f, lv)
                if d is None:
                    raise ValueError(f"no {lv}-digit sheet")
                got[lv] = d
            for lv, d in got.items():
                tables[(fy, lv)] = d
            log.append((fy, os.path.basename(f)[:50], "parsed all levels", sum(len(d) for d in got.values())))
            done = True
            break
        except Exception as e:
            log.append((fy, os.path.basename(f)[:50], "SKIPPED " + str(e)[:80], 0))
    if not done:
        log.append((fy, "-", "NO USABLE FILE", 0))

print(pd.DataFrame(log, columns=["fy", "file", "result", "rows"]).to_string())

# ---- build tables
def agg_level(level):
    parts = []
    for (fy, lv), d in sorted(tables.items()):
        if lv != level:
            continue
        d = d.copy()
        d = d[d.code.str.len() == level]
        d["pos"] = d.usd.fillna(0) > 0
        g = d.groupby("code").agg(desc=("desc", "first"), value_usd=("usd", "sum"),
                                  n_markets=("pos", "sum"), max_market=("usd", "max"), qty=("qty", "sum"), taka=("taka", "sum")).reset_index()
        g["top_market_share"] = g.max_market / g.value_usd.replace(0, np.nan)
        g.insert(0, "fy_start", fy)
        g.insert(1, "fy_label", f"FY{fy}-{str(fy + 1)[2:]}")
        parts.append(g.drop(columns=["max_market"]))
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()

out = {}
for lv in (2, 4, 6, 8):
    out[lv] = agg_level(lv)
    out[lv].to_csv(f"/kaggle/working/hs{lv}_annual.csv", index=False)

long8 = pd.concat([d.assign(fy_start=fy) for (fy, lv), d in sorted(tables.items()) if lv == 8], ignore_index=True)
try:
    long8.to_parquet("/kaggle/working/long_country_hs8_annual.parquet", index=False)
except Exception:
    long8.to_csv("/kaggle/working/long_country_hs8_annual.csv.gz", index=False)

# ---- reconciliation
rec = []
for fy in sorted({k[0] for k in tables}):
    tot = {lv: tables[(fy, lv)].usd.sum() for lv in (2, 4, 6, 8) if (fy, lv) in tables}
    row = {"fy": fy}
    for lv, v in tot.items():
        row[f"total_L{lv}_usd_bn"] = round(v / 1e9, 4)
    if 8 in tot and 6 in tot:
        a = out[8][out[8].fy_start == fy].copy(); a["h6"] = a.code.str[:6]
        a = a.groupby("h6").value_usd.sum()
        b = out[6][out[6].fy_start == fy].set_index("code").value_usd
        j = pd.concat([a, b], axis=1, keys=["from8", "native6"]).fillna(0)
        rel = (j.from8 - j.native6).abs() / j.native6.replace(0, np.nan)
        row["hs6_products"] = len(j)
        row["hs6_rel_diff_gt_0.1pct"] = int((rel > 0.001).sum())
    if 6 in tot and 2 in tot:
        a = out[6][out[6].fy_start == fy].copy(); a["h2"] = a.code.str[:2]
        a = a.groupby("h2").value_usd.sum()
        b = out[2][out[2].fy_start == fy].set_index("code").value_usd
        j = pd.concat([a, b], axis=1, keys=["from6", "native2"]).fillna(0)
        rel = (j.from6 - j.native2).abs() / j.native2.replace(0, np.nan)
        row["hs2_rel_diff_gt_0.1pct"] = int((rel > 0.001).sum())
    row["countries"] = tables[(fy, 8)].ccode.nunique() if (fy, 8) in tables else None
    rec.append(row)
rec = pd.DataFrame(rec)
rec.to_csv("/kaggle/working/reconciliation.csv", index=False)
print("\nRECONCILIATION (totals in US$ billions)")
print(rec.to_string())
for lv in (2, 4, 6, 8):
    print(f"hs{lv}_annual rows:", len(out[lv]), " unique codes:", out[lv].code.nunique() if len(out[lv]) else 0)
print("elapsed s:", round(time.time() - t0))
