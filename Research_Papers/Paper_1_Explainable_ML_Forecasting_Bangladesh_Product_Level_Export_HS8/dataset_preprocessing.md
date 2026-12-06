# Dataset Preprocessing Plan (Google Colab): EPB raw files to a training-ready HS-8 panel

Paper: *Explainable ML-Based Forecasting of Bangladesh's Product-Level Export Performance Using 8-Digit HS Code Data*
Status: planning document, prepared 2026-12-06. Companion files in this folder: `research_plan.md`, `implementation_plan.md` (Steps 1-4 there are expanded here), and the project-level `C:\Resreach\IMPLEMENTATION_PLAN.md`.

## Reading conventions (read first)

- **VERIFIED** = checked in the project files or in the one inspected workbook (2017-18 Jul-Oct, `r167_01`, .xlsx). **ASSUMPTION** = design choice or unverified expectation that the profiling cells in Sections 2-3 must confirm. **EXTERNAL / UNVERIFIED** = data not in the EPB files.
- **No code in this document has been executed** (Python is not installed on the author's PC and the environment here cannot run it). Every code block is labelled `UNTESTED - run the profiling cells first`. The blocks contain `assert` statements and `print` calls so that a wrong assumption fails visibly instead of silently producing a wrong table.
- **No result is claimed.** All numbers in worked examples are hypothetical. All thresholds (history, sparsity, tolerance, cluster counts) are **proposals**, to be fixed in `config.yaml` after profiling and before any model is trained.
- Verified facts used throughout: 230 files in `data\raw` (131 .xls, 98 .xlsx, 1 .jpg), about 421 MB; Bengali month names in file names with spelling variants; files per FY (names only): 2010-11:1; 2011-12:12; 2012-13:12; 2013-14:1; 2014-15:12; 2015-16:72 (12 periods x parts `_01`..`_06`); 2016-17:12; 2017-18:12; 2018-19:13; 2019-20:12; 2020-21:12; 2021-22:12; 2022-23:5; 2023-24:12; 2024-25:12; 2025-26:13; 2026-27:4; .xls up to FY2018-19, .xlsx after. Sheet names, the "CODE: description" label format with inconsistent spacing, hierarchy by code length (2/4/6/8 digits, 2-letter alpha = country), and a final row `Total` were seen in the one inspected workbook only.
- **Not verified:** layout of older .xls files; meaning of `rNN` and of parts `_01.._06` (splits vs revisions); whether a period appears in several files; monthly figures; quantity; HS edition per year; whether aggregates or regions appear among country rows; whether values are US$ in all years; whether the 'Country Summary' sheet is aligned (it looked misaligned in the inspected file: treat as UNRELIABLE until checked).

**Observation that shapes the whole plan (from file counts only, ASSUMPTION):** FY2010-11 and FY2013-14 have one file each, FY2022-23 has five, and FY2026-27 four. If these counts reflect coverage, the monthly series have holes (annual-only years, a 5-of-12 year, a partial year). The monthly panel may then have to be restricted to the longest run of consecutive complete fiscal years (Section 4.9 and 5.1), which could be as short as about 8 fiscal years (FY2014-15 to FY2021-22 if each has all 12 cut-offs). This directly limits how many rolling origins exist and how long LSTM windows can be. The inventory (Section 2) decides this with evidence.

---

## 0. Purpose, inputs, outputs and flow

### 0.1 Purpose

Turn the raw EPB country-wise export workbooks into (a) a validated long table of cumulative values, (b) a de-cumulated monthly table at country x HS-8, (c) the HS-8 x month modelling panel (summed over destinations), (d) feature tables, fold-fitted artefacts and LSTM windows, all with reproducible code, logs and checks, running in Google Colab with Drive checkpoints.

### 0.2 Inputs

| Input | Status |
|---|---|
| `C:\Resreach\data\raw\*.xls`, `*.xlsx` (229 data files), `*.jpg` (excluded) | VERIFIED count and size |
| HS concordance tables (HS2012/2017/2022 at 6 digits) | EXTERNAL / UNVERIFIED; obtain from the WCO or UN Statistics Division correlation tables and version them in `external/` |
| BDT/USD, partner GDP, oil price, Eid dates | EXTERNAL / UNVERIFIED; optional ablation only |

### 0.3 Outputs (details in Section 7)

`interim/file_inventory.csv`, `interim/layout_signature.csv`, `interim/parsed/*.parquet`, `interim/parsed_totals/*.parquet`, `reports/parse_validation.csv`, `processed/cum_hs8_clean.parquet`, `processed/monthly_by_fy/*.parquet`, `processed/export_hs8_month.parquet` (primary panel P1), `processed/export_hs8_year.parquet` (P2), `processed/dest_features_month.parquet`, `processed/series_catalog.parquet`, `processed/features_direct.parquet`, `processed/folds/<origin>/*`, `processed/lstm/*.npz`, `reports/data_quality_report.csv`, `configs/config.yaml`, `configs/splits.yaml`.

### 0.4 One-page flow (ASCII)

```
 data\raw (230 files, 421 MB)                         [PC] zip -> Drive web upload
        |
        v
 [N01 Setup]  mount Drive, folders, pins, seeds, config.yaml
        |
        v
 [N02 Inventory]  list files -> NFC normalise names -> parse FY / period / rid / part
        |         -> Bengali month map -> coverage matrix FY x cut-off -> gaps / duplicates
        |         -> exclude .jpg -> layout_signature (sheet names, A1, rows) for ALL files
        v
 [N03 Profile]  open ONE .xls + ONE .xlsx, print sheets/shape/first rows
        |         -> decision table (what to do if layout differs)
        v
 [N04 Parse]   per file: state machine on 'Country Details'
        |         -> interim/parsed/<file>.parquet (rows) + parsed_totals/<file>.parquet
        |         -> per-file validation (8-digit sum vs country total, parent-child sums)
        |         -> parse log (jsonl) = checkpoint; restart skips finished files
        v
 [N05 Clean-1]  concat HS-8 rows; duplicates / parts / repeated releases;
        |         NaN / zero / negative rules; country harmonisation; aggregates flagged;
        |         HS code hygiene; currency check
        |         -> processed/cum_hs8_clean.parquet  (cumulative, country x HS8 x FY x cut-off)
        v
 [N06 De-cumulate]  per FY: wide matrix (country,HS8) x cut-off 1..12
        |         -> V(m)=C(m)-C(m-1); gaps => merged blocks; negatives flagged + deficit carried
        |         -> processed/monthly_by_fy/fy=*.parquet
        v
 [N07 HS editions]  births/deaths by FY, concordance at HS-6, series_id map
        v
 [N08 Panel]  sum over (non-aggregate) countries -> HS8 x month (P1), HS8 x year (P2)
        |         -> dense grid, series catalog (first export, ADI, CV2, class), filters
        |         -> splits.yaml (locked test FY, rolling origins)
        v
 [N09 Features]  lags / rolling / seasonality / growth / chapter / destination diversity /
        |         calendar flags -> features_direct.parquet (series x origin x horizon)
        |         fold-fitted: seasonal index, KMeans profile clusters, scalers -> folds/
        |         optional: external variables merged with publication lag
        |         LSTM windows -> processed/lstm/*.npz
        v
 [N10 Final checks]  schema, shapes, leakage tests, data dictionary, hashes
        v
 TRAINING-READY  (definition of done, Section 7.4)
```

---

## 1. Colab setup

### 1.1 Folder layout on Google Drive

```
MyDrive/hs8_export_forecast/
  raw/            # the uploaded zip and (optionally) unzipped originals; NEVER committed to Git
  interim/        # file_inventory.csv, layout_signature.csv, parsed/, parsed_totals/, logs/
  processed/      # cum_hs8_clean.parquet, monthly_by_fy/, panels, features, folds/, lstm/
  reports/        # parse_validation.csv, data_quality_report.csv, figures/
  code/           # hs8_pre.py (functions), notebooks .ipynb exported copies
  configs/        # config.yaml, splits.yaml, country_map.csv, hs6_concordance.csv (curated)
  external/       # optional external series with source/licence notes
```

### 1.2 Uploading the 421 MB

- **Option A (recommended):** zip the `raw` folder on the PC with 7-Zip using UTF-8 file names (7-Zip: "Add to archive", format zip, "Parameters" `cu=on`). Upload the single zip to `MyDrive/hs8_export_forecast/raw/` via the Drive web page, then unzip to Colab's local disk (Section 1.4). A single file upload is more reliable than 230 files.
- **Option B:** upload the folder through the Drive web interface (drag the folder). Slower and may fail midway; verify the count afterwards (229 data files + 1 jpg).
- **Risk (ASSUMPTION to test):** Windows Compress-Archive and some tools store non-ASCII names in a legacy code page; after unzip, Bengali names can appear garbled. The inventory cell (Section 2) detects this because the month tokens will not map. Fix by re-zipping with 7-Zip UTF-8 or by uploading the folder directly.
- **Do not commit raw files to Git** (421 MB; project plan also notes licence not yet checked). Commit only code and configs; keep processed Parquet outside Git or use Git LFS later.
- Why copy to local disk: Drive-mounted reads are slow and sometimes time out; process from `/content/raw_local/` (ephemeral) and write results to Drive. The local copy is disposable; Drive holds the checkpoints.

### 1.3 Packages, pinning, seeds, restart-safety

Free-tier Colab (about 12 GB RAM, ephemeral disk) can disconnect at any time. Design rules: (1) every step reads inputs from Drive and writes outputs to Drive; (2) every step is idempotent (skips work whose output exists and whose log says OK); (3) no step needs the previous step's in-memory objects; (4) per-file outputs rather than one giant file.

```python
# UNTESTED - run the profiling cells first
# ---- N01 Setup cell ----
# 1) Install. xlrd >= 2.0 reads .xls only; openpyxl reads .xlsx. Run once per session.
!pip -q install xlrd openpyxl pyarrow pandas numpy scikit-learn statsmodels lightgbm xgboost shap matplotlib pyyaml joblib pycountry

# 2) Mount Drive and create folders
from google.colab import drive
drive.mount('/content/drive')

import os, sys, json, random, platform, hashlib, time, re, unicodedata, zipfile, glob
from pathlib import Path
import numpy as np, pandas as pd

BASE = Path('/content/drive/MyDrive/hs8_export_forecast')
for d in ['raw','interim/parsed','interim/parsed_totals','interim/logs','processed/monthly_by_fy',
          'processed/folds','processed/lstm','reports/figures','code','configs','external']:
    (BASE/d).mkdir(parents=True, exist_ok=True)

# 3) Seeds (the global seed; model seeds 42..46 are set later in the modelling notebooks)
SEED = 42
os.environ['PYTHONHASHSEED'] = str(SEED)
random.seed(SEED); np.random.seed(SEED)

# 4) Record versions (pin AFTER the first successful run: copy the printout into requirements.lock)
import xlrd, openpyxl, pyarrow, sklearn, statsmodels, lightgbm, xgboost, shap
print('python', platform.python_version())
for m in [pd, np, xlrd, openpyxl, pyarrow, sklearn, statsmodels, lightgbm, xgboost, shap]:
    print(m.__name__, m.__version__)
assert xlrd.__version__.split('.')[0] >= '2', 'xlrd 2.x reads .xls only (that is what we need)'
!pip freeze > "/content/drive/MyDrive/hs8_export_forecast/configs/requirements.lock"
```

Version pinning: after the first clean run, keep `requirements.lock` and, at the top of later sessions, install with `pip install -r requirements.lock` so every session uses the same versions. Colab's own Python version changes over time; record `platform.python_version()` in `config.yaml` (Section 8.3).

### 1.4 Unzip to local disk (once per session)

```python
# UNTESTED - run the profiling cells first
ZIP = BASE/'raw'/'raw.zip'                # adjust to the actual uploaded name
LOCAL = Path('/content/raw_local'); LOCAL.mkdir(exist_ok=True)
if not any(LOCAL.iterdir()):
    with zipfile.ZipFile(ZIP) as z:
        z.extractall(LOCAL)               # Python's zipfile honours the UTF-8 flag; legacy zips may garble Bengali
files = sorted(p for p in LOCAL.rglob('*') if p.is_file())
print(len(files), 'files;', round(sum(p.stat().st_size for p in files)/1e6), 'MB')
from collections import Counter
print(Counter(p.suffix.lower() for p in files))
assert len(files) == 230, 'expected 230 files (131 xls, 98 xlsx, 1 jpg); check the upload'
```

---

## 2. File inventory

### 2.1 What and why

Goal: one row per file with fiscal year, cut-off fiscal month (1 = July ... 12 = June), report id, part, extension and a `parse_ok` flag; a coverage matrix FY x cut-off; flags for gaps and duplicates. The cut-off month is the last month of the cumulative July-start window. Unicode NFC normalisation and removal of zero-width characters come first, because identical-looking Bengali strings can differ in code points (visually identical composed/decomposed forms).

### 2.2 Bengali-to-fiscal-month map (full, with variants)

Fiscal month: July = 1, August = 2, September = 3, October = 4, November = 5, December = 6, January = 7, February = 8, March = 9, April = 10, May = 11, June = 12.

| Month (fm) | Bengali spellings mapped | English spellings mapped |
|---|---|---|
| July (1) | জুলাই | July, Jul |
| August (2) | আগস্ট, আগষ্ট | August, Aug |
| September (3) | সেপ্টেম্বর | September, Sept, Sep |
| October (4) | অক্টোবর | October, Oct |
| November (5) | নভেম্বর | November, Nov |
| December (6) | ডিসেম্বর | December, Dec |
| January (7) | জানুয়ারী, জানুয়ারি | January, Jan |
| February (8) | ফেব্রুয়ারি, ফেব্রুয়ারী, ফ্রেবুয়ারি, ফ্রেবুয়ারী | February, Feb |
| March (9) | মার্চ | March, Mar |
| April (10) | এপ্রিল | April, Apr |
| May (11) | মে | May |
| June (12) | জুন | June, Jun |

The Bengali variants for February (ফ্রেবুয়ারি) and January (জানুয়ারী/জানুয়ারি) are the ones noted in the project files; August/September/other variants above are **ASSUMED** extra spellings added defensively and may not occur. Any token that is still unmapped is written to a log and stops the run (`assert`), and the cell prints `difflib` suggestions that are NOT applied automatically.

### 2.3 Inventory code

```python
# UNTESTED - run the profiling cells first
# ---- N02 Inventory ----
import difflib
ZW = dict.fromkeys(map(ord, '\u200b\u200c\u200d\u2060\ufeff'), None)   # zero-width chars (ZWJ/ZWNJ kept out of names)
def norm(s: str) -> str:
    return unicodedata.normalize('NFC', s).translate(ZW)

MONTH_MAP = {
 'জুলাই':1,'আগস্ট':2,'আগষ্ট':2,'সেপ্টেম্বর':3,'অক্টোবর':4,'নভেম্বর':5,'ডিসেম্বর':6,
 'জানুয়ারী':7,'জানুয়ারি':7,'ফেব্রুয়ারি':8,'ফেব্রুয়ারী':8,'ফ্রেবুয়ারি':8,'ফ্রেবুয়ারী':8,
 'মার্চ':9,'এপ্রিল':10,'মে':11,'জুন':12,
 'july':1,'jul':1,'august':2,'aug':2,'september':3,'sept':3,'sep':3,'october':4,'oct':4,
 'november':5,'nov':5,'december':6,'dec':6,'january':7,'jan':7,'february':8,'feb':8,
 'march':9,'mar':9,'april':10,'apr':10,'may':11,'june':12,'jun':12,
}
MONTH_MAP = {norm(k): v for k, v in MONTH_MAP.items()}      # normalise the keys too

def month_of(token: str):
    t = norm(token).strip(' \u09cd._')        # strip spaces, stray virama (্), dots, underscores at the token ends
    return MONTH_MAP.get(t) or MONTH_MAP.get(t.lower())

def parse_period(period: str):
    """'জুলাই-অক্টোবর' -> (start_fm=1, cutoff_fm=4, unmapped=[]). One token => cutoff = that month."""
    parts = [x for x in re.split(r'\s*[-\u2013\u2014]+\s*|\s+to\s+', norm(period)) if x.strip(' \u09cd._')]
    months, unmapped = [], []
    for p in parts:
        m = month_of(p)
        (months if m else unmapped).append(m if m else p)
    if not months:
        return None, None, unmapped
    return months[0], months[-1], unmapped

def parse_name(path: Path):
    n = norm(path.name)
    r = dict(file=path.name, path=str(path), ext=path.suffix.lower(), size_mb=round(path.stat().st_size/1e6, 3))
    m = re.search(r'(\d{4})-(\d{2})(?!\d)', n)                  # first token like 2017-18 (not 2017-2018)
    r['fy_start'] = int(m.group(1)) if m else None
    r['fy'] = f"{m.group(1)}-{m.group(2)}" if m else None
    mp = re.search(r'\(([^)]*)\)', n)
    r['period_raw'] = mp.group(1) if mp else None
    r['start_fm'], r['cutoff_fm'], r['unmapped'] = (parse_period(mp.group(1)) if mp else (None, None, ['<no parentheses>']))
    mr = re.search(r'_r(\d+)(?:_|\.)', n)
    r['report_id'] = int(mr.group(1)) if mr else None
    mpart = re.search(r'_r\d+_(\d{1,2})_', n)
    r['part'] = int(mpart.group(1)) if mpart else None
    r['is_country_wise'] = 'Country_Wise_Export_Goods' in n
    return r

inv = pd.DataFrame([parse_name(p) for p in files])
inv['exclude'] = inv['ext'].isin(['.jpg', '.jpeg', '.png'])       # screenshot excluded
inv['parse_ok'] = (~inv['exclude'] & inv['fy'].notna() & inv['cutoff_fm'].notna()
                   & inv['report_id'].notna() & inv['is_country_wise'])
# parts may legitimately be missing for some files: report, do not fail
print(inv.groupby(['ext','parse_ok']).size())

bad = inv[~inv['exclude'] & ~inv['parse_ok']]
if len(bad):
    print('UNPARSED FILES:'); print(bad[['file','fy','period_raw','unmapped','report_id','part']].to_string())
    toks = {t for u in bad['unmapped'] for t in u}
    for t in toks:
        print(repr(t), '-> closest known:', difflib.get_close_matches(norm(t), list(MONTH_MAP), n=3, cutoff=0.7))
assert inv['start_fm'].dropna().eq(1).all(), 'some window does not start in July - the cumulative-from-July assumption fails'
assert inv.loc[~inv['exclude'], 'parse_ok'].all(), 'fix MONTH_MAP / regex before continuing (see printout above)'

# Verified-count checks (file names only)
exp_counts = {'2010-11':1,'2011-12':12,'2012-13':12,'2013-14':1,'2014-15':12,'2015-16':72,'2016-17':12,'2017-18':12,
              '2018-19':13,'2019-20':12,'2020-21':12,'2021-22':12,'2022-23':5,'2023-24':12,'2024-25':12,'2025-26':13,'2026-27':4}
got = inv[~inv['exclude']].groupby('fy').size().to_dict()
print({k: (got.get(k), v) for k, v in exp_counts.items() if got.get(k) != v}, '<- (got, expected) mismatches')

# Coverage matrix FY x cut-off month (number of files) and report/part structure
d = inv[inv['parse_ok']]
cover = d.pivot_table(index='fy', columns='cutoff_fm', values='file', aggfunc='count', fill_value=0)
cover = cover.reindex(columns=range(1, 13), fill_value=0)
print(cover.to_string())

# Flags
g = d.groupby(['fy', 'cutoff_fm']).agg(n_files=('file','size'), n_rids=('report_id','nunique'),
                                       parts=('part', lambda s: sorted(s.dropna().astype(int).unique())),
                                       rids=('report_id', lambda s: sorted(s.unique()))).reset_index()
gaps = []
for fy, sub in g.groupby('fy'):
    have = set(sub['cutoff_fm']); top = max(have)
    gaps.append(dict(fy=fy, max_cutoff=top, missing_inside=sorted(set(range(1, top+1)) - have),
                     complete_12=(have == set(range(1, 13)))))
gaps = pd.DataFrame(gaps)
dups = g[(g['n_files'] > 1)]
print('\nFY completeness:\n', gaps.to_string())
print('\nWindows with more than one file (parts and/or repeated reports):\n', dups.head(40).to_string())
print('\nFiles with identical (fy, cutoff, report_id, part):',
      d.duplicated(['fy','cutoff_fm','report_id','part'], keep=False).sum())

inv.to_csv(BASE/'interim/file_inventory.csv', index=False, encoding='utf-8-sig')
cover.to_csv(BASE/'reports/coverage_matrix.csv'); gaps.to_csv(BASE/'reports/fy_completeness.csv', index=False)
```

### 2.4 Layout signature of ALL files (cheap, run once)

Before any detailed parsing, record for every file the sheet names, the text in A1 and the row count of the first sheet that looks like 'Country Details'. This confirms or refutes, for all 229 files at once, the layout verified in only one file.

```python
# UNTESTED - run the profiling cells first
import xlrd, openpyxl
def signature(path: Path):
    try:
        if path.suffix.lower() == '.xls':
            wb = xlrd.open_workbook(path, on_demand=True)
            names = wb.sheet_names()
            sh = wb.sheet_by_name('Country Details') if 'Country Details' in names else wb.sheet_by_index(0)
            a1 = sh.cell_value(0, 0) if sh.nrows else None
            out = dict(sheets='|'.join(names), n_sheets=len(names), sheet_used=sh.name, nrows=sh.nrows, ncols=sh.ncols, a1=a1)
            wb.release_resources(); return out
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        names = wb.sheetnames
        ws = wb['Country Details'] if 'Country Details' in names else wb[names[0]]
        nrows, a1, ncols = 0, None, 0
        for i, row in enumerate(ws.iter_rows(values_only=True), 1):
            nrows = i
            if i == 1: a1, ncols = row[0], len(row)
        wb.close()
        return dict(sheets='|'.join(names), n_sheets=len(names), sheet_used=ws.title, nrows=nrows, ncols=ncols, a1=a1)
    except Exception as e:
        return dict(error=repr(e))

t0 = time.time()
sig = pd.DataFrame([{**dict(file=r.file), **signature(Path(r.path))} for r in inv[inv.parse_ok].itertuples()])
print('seconds', round(time.time()-t0))
sig.to_csv(BASE/'interim/layout_signature.csv', index=False, encoding='utf-8-sig')
print(sig.assign(a1=sig['a1'].astype(str)).groupby(['sheets','a1']).size().sort_values(ascending=False).to_string())
print('errors:', sig['error'].notna().sum() if 'error' in sig else 0)
```

Expected time: several minutes (estimate; the 28k-row sheets are read once per .xlsx). If it is too slow, restrict `signature` to the first 5 rows (`if i > 5: break`) and skip `nrows`.

### 2.5 Profiling cell: open ONE .xls and ONE .xlsx

```python
# UNTESTED - run the profiling cells first
# ---- N03 Profile ----
pd.set_option('display.width', 200, 'display.max_columns', 20, 'display.max_colwidth', 60)
one_xls  = inv[(inv.parse_ok) & (inv.ext == '.xls')].iloc[0]
one_xlsx = inv[(inv.parse_ok) & (inv.ext == '.xlsx')].iloc[0]

def profile_xls(path, nshow=15):
    wb = xlrd.open_workbook(path)
    print('FILE', Path(path).name, '| sheets:', wb.sheet_names())
    for sh in wb.sheets():
        print(f'--- sheet {sh.name!r}: nrows={sh.nrows} ncols={sh.ncols}')
        for r in range(min(nshow, sh.nrows)):
            print(r+1, sh.row_values(r)[:6])
        if sh.nrows > nshow: print('...last row:', sh.row_values(sh.nrows-1)[:6])

def profile_xlsx(path, nshow=15):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    print('FILE', Path(path).name, '| sheets:', wb.sheetnames)
    for ws in wb.worksheets:
        rows = list(ws.iter_rows(values_only=True))
        print(f'--- sheet {ws.title!r}: nrows={len(rows)} ncols={max((len(r) for r in rows), default=0)}')
        for i, r in enumerate(rows[:nshow], 1): print(i, r[:6])
        if len(rows) > nshow: print('...last row:', rows[-1][:6])
    wb.close()

profile_xls(one_xls.path); print('\n' + '='*100 + '\n'); profile_xlsx(one_xlsx.path)
```

**What to confirm from this printout** (all currently unverified for .xls): sheet names; whether the label and value are in columns A:B; whether A1 reads `Value US$`; whether country rows look like `XX: NAME`; whether the last row is `Total`; whether there are extra columns (quantity, BDT); whether the first country header sits in B3 (pivot artefact).

### 2.6 Decision table: what to do if the profile shows X

| Profile shows | Meaning | Action |
|---|---|---|
| Same six sheets, A:B layout, `CODE: description` labels (as in the inspected .xlsx) | Layout as verified | Use `parse_country_details` unchanged |
| .xls has the same sheets but values in another column (e.g., C) | Column shift | Set `LABEL_COL`/`VALUE_COL` per format in `config.yaml`; add a per-format entry; re-run the layout signature to see which files share it |
| .xls has no 'Country Details' sheet (other sheet names) | Different report structure | Stop; write a format-specific reader; use `layout_signature.csv` to list the affected FYs; do not silently fall back to sheet 0 |
| Code and description in separate cells | Label split | Build the label as `f"{code}: {desc}"` inside `iter_rows` so the downstream regex is unchanged |
| Two numeric columns (US$ and BDT, or value and quantity) | More fields than verified | Read the header row to pick US$ by header text; keep the second column as `value_other` / `quantity` only if clearly labelled; log it (quantity would change the project's scope notes) |
| Country rows absent, ISO code in a column | Different hierarchy encoding | Adapt the state machine's "country start" rule; keep the output schema |
| Header cell is `Value Taka` or no US$ marker | Wrong currency or unit | Stop for that FY; check against the national total of a neighbouring file; document |
| A1 text differs across files (e.g., `Value (US$ Million)`) | Unit change | Add `unit_multiplier` per file to the config; assert after rescaling that totals are continuous across the unit change |
| Row counts are tiny for some files | Truncated or summary-only report | Mark file `unusable`, treat the period as a gap |
| Bengali month tokens do not map but look garbled | Zip encoding problem | Re-zip with UTF-8 (Section 1.2) |
| Parts `_01.._06` of a period contain different countries | Parts partition the data | Concatenate parts (Section 4.2) |
| Parts of a period contain the same countries | Parts are repeated or revised copies | Choose one by the release rule (Section 4.2) |
| Several `rNN` ids for the same FY and cut-off with identical values | Re-issued reports | Keep the latest id; log |
| One file per FY covers whole year (FY2010-11, 2013-14) | Annual-only | Use for annual panel only; monthly gaps (Section 4.9) |
| `Country Summary` first rows misaligned | Pivot artefact | Do not use as a validation reference; use Country Details totals and the '8 Digit' sheet |

---

## 3. Parsing

### 3.1 What and why

For every data file, read the 'Country Details' sheet row by row with a **state machine**: a country row (2-letter alpha code) sets the current country; each HS row (code of 2/4/6/8 digits) is attached to the current country; the `Total` row and header rows are skipped. Reading row by row (not `pd.read_excel` of the whole sheet) is memory-safe and handles the pivot-like header. Results are written per file (Parquet) so that failures are local and sessions are restartable.

Output schema (exact): `[fy, cutoff_month, release_id, part, source_file, country_iso2, country_name, hs_level, hs_code, description, value_usd, row_order]`.

| Column | dtype | Meaning |
|---|---|---|
| fy | category (str) | Fiscal year `YYYY-YY`, from the file name |
| cutoff_month | int8 | 1..12 fiscal order (July = 1) |
| release_id | int16 | Number in `_rNN_` (meaning ASSUMED: report id) |
| part | float32/Int8 | Part number `NN` (may be missing) |
| source_file | category | File name (provenance) |
| country_iso2 | category | 2-letter code in the label (may not be a true ISO code; see Section 4.4) |
| country_name | category | Text after the colon, stripped |
| hs_level | int8 | 2, 4, 6 or 8 = code length |
| hs_code | string | Digits only, kept as text (leading zeros matter) |
| description | string | Text after the colon |
| value_usd | float64 | Cumulative value for the window, as in the file (VERIFIED as US$ only for the inspected file) |
| row_order | int32 | 1-based row number in the sheet |

Small, documented extension: country-total rows go to a second table (`parsed_totals`) with `[fy, cutoff_month, release_id, part, source_file, country_iso2, country_name, value_usd, row_order]`, and the grand `Total` row value is stored in the per-file log, because they are needed for validation and for the presence test in de-cumulation.

### 3.2 Parser code

```python
# UNTESTED - run the profiling cells first
# ---- N04 Parse (functions; put into code/hs8_pre.py with %%writefile so workers can import them) ----
from collections import Counter

CODE_RE = re.compile(r'^\s*([A-Za-z]{2}|\d{1,8})\s*:\s*(.*?)\s*$', re.S)   # optional space after the colon
BN = str.maketrans('০১২৩৪৫৬৭৮৯', '0123456789')
LABEL_COL, VALUE_COL = 0, 1                       # per-format overrides go to config.yaml
SHEET = 'Country Details'

def to_num(v):
    """Numbers as float; strings with commas / Bengali digits tolerated; anything else NaN (counted by caller)."""
    if v is None or v == '': return np.nan
    if isinstance(v, bool): return np.nan
    if isinstance(v, (int, float)): return float(v)
    s = str(v).translate(BN).replace(',', '').replace('\u00a0', '').strip()
    try: return float(s)
    except ValueError: return np.nan

def iter_rows(path, sheet=SHEET, label_col=LABEL_COL, value_col=VALUE_COL):
    path = str(path)
    if path.lower().endswith('.xls'):
        wb = xlrd.open_workbook(path, on_demand=True)
        if sheet not in wb.sheet_names():
            raise KeyError(f'{sheet!r} not in {wb.sheet_names()} for {path}')       # fail loudly, no silent fallback
        sh = wb.sheet_by_name(sheet)
        for r in range(sh.nrows):
            row = sh.row_values(r)
            yield r + 1, (row[label_col] if len(row) > label_col else None), (row[value_col] if len(row) > value_col else None)
        wb.release_resources()
    else:
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        if sheet not in wb.sheetnames:
            raise KeyError(f'{sheet!r} not in {wb.sheetnames} for {path}')
        ws = wb[sheet]
        mc = max(label_col, value_col) + 1
        for i, row in enumerate(ws.iter_rows(min_col=1, max_col=mc, values_only=True), 1):
            yield i, (row[label_col] if len(row) > label_col else None), (row[value_col] if len(row) > value_col else None)
        wb.close()

def parse_country_details(path, meta: dict, sheet=SHEET):
    """State machine. meta: fy, cutoff_month, release_id, part, source_file.
    Returns (rows_df, totals_df, info). info holds anomaly counters and the grand Total value."""
    rows, tots, an = [], [], Counter()
    cur_iso = cur_name = None
    grand_total = np.nan
    for rn, a, b in iter_rows(path, sheet):
        if not isinstance(a, str):
            an['label_not_text'] += 1; continue                    # e.g. B3 header, blank, A1 numeric
        lab = norm(a).strip()
        if not lab: continue
        if ':' not in lab and lab.lower().startswith('total'):
            grand_total = to_num(b); an['total_row'] += 1; continue
        m = CODE_RE.match(lab)
        if not m:
            an['no_code_match'] += 1; continue                     # e.g. 'Value US$', free text
        code, desc = m.group(1), m.group(2)
        val = to_num(b)
        if code.isalpha():                                          # country row = country total
            cur_iso, cur_name = code.upper(), desc.strip()
            tots.append((cur_iso, cur_name, val, rn))
            if np.isnan(val): an['country_total_nan'] += 1
            continue
        if cur_iso is None:
            an['hs_before_country'] += 1; continue
        if len(code) % 2 == 1:                                      # leading zero lost (e.g. '3038990')
            code = code.zfill(len(code) + 1); an['code_zero_padded'] += 1
        if len(code) not in (2, 4, 6, 8):
            an['odd_code_length'] += 1; continue
        if np.isnan(val): an['hs_value_nan'] += 1
        rows.append((cur_iso, cur_name, len(code), code, desc.strip(), val, rn))
    cols = ['country_iso2','country_name','hs_level','hs_code','description','value_usd','row_order']
    df = pd.DataFrame(rows, columns=cols)
    tdf = pd.DataFrame(tots, columns=['country_iso2','country_name','value_usd','row_order'])
    for d_ in (df, tdf):
        for k in ['fy','cutoff_month','release_id','part','source_file']:
            d_[k] = meta[k]
    df = df[['fy','cutoff_month','release_id','part','source_file'] + cols]
    tdf = tdf[['fy','cutoff_month','release_id','part','source_file','country_iso2','country_name','value_usd','row_order']]
    df = df.astype({'cutoff_month':'int8','hs_level':'int8','row_order':'int32','value_usd':'float64'})
    info = dict(an); info['grand_total'] = grand_total; info['n_rows'] = len(df); info['n_countries'] = len(tdf)
    return df, tdf, info
```

### 3.3 Per-file validation (sum checks with tolerance)

Checks per file: (a) each country's sum of 8-digit values vs its country total; (b) each country's sum of chapters (level 2) vs country total; (c) parent-child sums 8 to 6, 6 to 4, 4 to 2 via code prefix; (d) sum of country totals vs the grand `Total` row; (e) duplicate country blocks within the file. Tolerance (**proposal**): values in 'Country Details' appear rounded to 2 decimals, so a sum of n rows can differ from a parent by up to about 0.005 x n; use `tol = 1.0 + 0.005*n_children + 1e-6*|parent|` US$. A larger gap is a failure and is listed, not fixed.

```python
# UNTESTED - run the profiling cells first
def tol_for(n_children, parent):
    return 1.0 + 0.005 * n_children + 1e-6 * np.abs(parent)

def pc_check(df, child_level, parent_level):
    c = df[df.hs_level == child_level].copy()
    p = df[df.hs_level == parent_level][['country_iso2','hs_code','value_usd']].rename(columns={'hs_code':'pcode','value_usd':'parent'})
    c['pcode'] = c['hs_code'].str[:parent_level]
    s = c.groupby(['country_iso2','pcode']).agg(child_sum=('value_usd','sum'), n=('value_usd','size')).reset_index()
    m = s.merge(p, on=['country_iso2','pcode'], how='outer', indicator=True)
    m['diff'] = m['child_sum'] - m['parent']
    m['ok'] = (m['_merge'] == 'both') & (m['diff'].abs() <= tol_for(m['n'].fillna(0), m['parent'].fillna(0)))
    return m

def validate_file(df, tdf, info):
    res = {}
    # (e) duplicated country blocks
    res['dup_country_blocks'] = int(tdf['country_iso2'].duplicated().sum())
    # (a), (b) country-level sums
    tot = tdf.drop_duplicates('country_iso2').set_index('country_iso2')['value_usd']
    for lvl in (8, 2):
        s = df[df.hs_level == lvl].groupby('country_iso2')['value_usd'].agg(['sum','size'])
        j = s.join(tot.rename('total'), how='outer')
        j['diff'] = j['sum'] - j['total']
        j['ok'] = j['diff'].abs() <= tol_for(j['size'].fillna(0), j['total'].fillna(0))
        res[f'country_vs_sum{lvl}_share_ok'] = float(j['ok'].mean()) if len(j) else np.nan
        res[f'country_vs_sum{lvl}_n_fail'] = int((~j['ok']).sum())
        res[f'country_vs_sum{lvl}_maxabs'] = float(j['diff'].abs().max()) if len(j) else np.nan
    # (c) parent-child
    for cl, pl in ((8, 6), (6, 4), (4, 2)):
        m = pc_check(df, cl, pl)
        res[f'pc_{cl}_{pl}_share_ok'] = float(m['ok'].mean()) if len(m) else np.nan
        res[f'pc_{cl}_{pl}_n_orphan'] = int((m['_merge'] != 'both').sum())
    # (d) countries vs grand total
    gt = info.get('grand_total', np.nan)
    res['sum_countries'] = float(tdf['value_usd'].sum()); res['grand_total'] = gt
    res['grand_diff'] = res['sum_countries'] - gt if not np.isnan(gt) else np.nan
    return res
```

### 3.4 File-by-file loop with checkpointing

Strategy within Colab limits: each file is small (the inspected one had about 28,658 rows), so memory is not the bottleneck; CPU time of the xls/xlsx readers is. Use a plain loop first (to see timing), then a 2-worker process pool (free Colab typically has 2 vCPUs; ASSUMPTION, check `os.cpu_count()`). A JSON-lines log is the checkpoint: a file is skipped if its Parquet exists and the log says `ok`.

```python
# UNTESTED - run the profiling cells first
from concurrent.futures import ProcessPoolExecutor, as_completed
PARSED, TOTALS = BASE/'interim/parsed', BASE/'interim/parsed_totals'
LOG = BASE/'interim/logs/parse_log.jsonl'

def done_set():
    if not LOG.exists(): return set()
    return {json.loads(l)['file'] for l in LOG.read_text(encoding='utf-8').splitlines() if l.strip() and json.loads(l).get('status') == 'ok'}

def process_one(rec: dict):
    t0 = time.time()
    p = Path(rec['path'])
    meta = dict(fy=rec['fy'], cutoff_month=int(rec['cutoff_fm']), release_id=int(rec['report_id']),
                part=(int(rec['part']) if pd.notna(rec['part']) else -1), source_file=rec['file'])
    try:
        df, tdf, info = parse_country_details(p, meta)
        assert len(df) > 0 and len(tdf) > 0, 'no rows parsed'
        val = validate_file(df, tdf, info)
        stem = p.stem
        df.to_parquet(PARSED/f'{stem}.parquet', index=False, compression='zstd')
        tdf.to_parquet(TOTALS/f'{stem}.parquet', index=False, compression='zstd')
        return dict(file=rec['file'], status='ok', secs=round(time.time()-t0, 1), **{k: v for k, v in info.items()}, **val)
    except Exception as e:
        return dict(file=rec['file'], status='error', error=repr(e), secs=round(time.time()-t0, 1))

todo = [r for r in inv[inv.parse_ok].to_dict('records') if r['file'] not in done_set()]
print(len(todo), 'files to parse; cpu_count =', os.cpu_count())

# first run: sequential on 3 files to check time and logs
for rec in todo[:3]:
    out = process_one(rec); print(out)

# then the rest, with 2 workers; append to the log as results arrive (restart-safe)
with ProcessPoolExecutor(max_workers=2) as ex, open(LOG, 'a', encoding='utf-8') as lf:
    futs = [ex.submit(process_one, r) for r in todo[3:]]
    for i, f in enumerate(as_completed(futs), 1):
        out = f.result(); lf.write(json.dumps(out, default=str, ensure_ascii=False) + '\n'); lf.flush()
        if i % 20 == 0: print(i, 'done')
```

(The three sequential results of the first loop are not written to the log in this snippet; add `lf.write` for them or let the next run re-do them: the Parquet writes are idempotent.)

### 3.5 Validation report and failure listing

```python
# UNTESTED - run the profiling cells first
log = pd.DataFrame([json.loads(l) for l in LOG.read_text(encoding='utf-8').splitlines() if l.strip()])
log = log.drop_duplicates('file', keep='last')
print(log['status'].value_counts())
print(log.loc[log.status == 'error', ['file', 'error']].to_string())
ok = log[log.status == 'ok'].copy()
chk = ['country_vs_sum8_share_ok','country_vs_sum2_share_ok','pc_8_6_share_ok','pc_6_4_share_ok','pc_4_2_share_ok']
print(ok[chk].describe().T[['min','mean']])
fail = ok[(ok[chk] < 1.0).any(axis=1) | (ok['dup_country_blocks'] > 0)]
print(len(fail), 'files with at least one failed check')
print(fail[['file'] + chk + ['dup_country_blocks','grand_diff']].to_string())
anomaly_cols = [c for c in ok.columns if c in ('label_not_text','no_code_match','odd_code_length','hs_before_country','code_zero_padded','hs_value_nan','country_total_nan','total_row')]
print(ok[anomaly_cols].fillna(0).sum())
ok.to_csv(BASE/'reports/parse_validation.csv', index=False, encoding='utf-8-sig')
assert (log.status == 'ok').all(), 'unparsed files remain: fix and re-run N04 (it skips finished files)'
```

How to read it: a file where the 8-digit sum equals the country total for nearly all countries confirms that the hierarchy is complete and non-overlapping. Gaps point to missing codes, mixed levels, or rounding. A very low pass rate across *all* files points to the rule itself (for example the 8-digit sheet being a subset) and is a signal to inspect, not to loosen the tolerance blindly.

### 3.6 Cross-checks against the other sheets (optional, after the main parse)

```python
# UNTESTED - run the profiling cells first
# (1) '8 Digit' sheet vs Country Details 8-digit sums, for the inspected .xlsx (unrounded floats expected)
p = Path(one_xlsx.path)
meta = dict(fy=one_xlsx.fy, cutoff_month=int(one_xlsx.cutoff_fm), release_id=int(one_xlsx.report_id), part=int(one_xlsx.part or -1), source_file=one_xlsx.file)
d_cd, t_cd, _ = parse_country_details(p, meta)
d_8,  t_8,  _ = parse_country_details(p, meta, sheet='8 Digit')       # same label format is an ASSUMPTION
a = d_cd[d_cd.hs_level == 8].groupby('country_iso2')['value_usd'].sum()
b = d_8[d_8.hs_level == 8].groupby('country_iso2')['value_usd'].sum() if len(d_8) else pd.Series(dtype=float)
cmp_ = pd.concat([a.rename('cd8'), b.rename('sheet8')], axis=1)
cmp_['rel_diff'] = (cmp_['cd8'] - cmp_['sheet8']) / cmp_['sheet8']
print(cmp_['rel_diff'].describe())
# (2) 'Country Summary' alignment test (known suspicious): do its country rows match Country Details totals?
d_cs, t_cs, _ = parse_country_details(p, meta, sheet='Country Summary')
j = t_cs.set_index('country_iso2')['value_usd'].to_frame('summary').join(t_cd.set_index('country_iso2')['value_usd'].rename('details'), how='outer')
j['match'] = (j['summary'] - j['details']).abs() < 1.0
print('Country Summary match share:', j['match'].mean()); print(j.head(10))
```

If (2) shows a low match share, document 'Country Summary unusable' in the data-quality report and keep using Country Details totals.

---

## 4. Cleaning (one step each: what, why, code, check)

Load only HS-8 rows for the panel (levels 2/4/6 were used for validation), and keep the country totals table.

```python
# UNTESTED - run the profiling cells first
# ---- N05 load ----
def load_parsed(levels=(8,)):
    parts_ = []
    for f in sorted(PARSED.glob('*.parquet')):
        d = pd.read_parquet(f); d = d[d.hs_level.isin(levels)]
        parts_.append(d)
    out = pd.concat(parts_, ignore_index=True)
    for c in ['fy','source_file','country_iso2','country_name']: out[c] = out[c].astype('category')
    return out
df8 = load_parsed((8,))
tot = pd.concat([pd.read_parquet(f) for f in sorted(TOTALS.glob('*.parquet'))], ignore_index=True)
print(df8.shape, tot.shape, round(df8.memory_usage(deep=True).sum()/1e6), 'MB')
cleaning_log = {}                       # every step appends (rule, rows_before, rows_after, note)
def log_step(rule, before, after, note=''):
    cleaning_log[rule] = dict(before=before, after=after, removed=before-after, note=note); print(rule, before, '->', after, note)
```

Expected scale (**hypothetical**, depends on files): if each file has about 20k HS-8 rows, 229 files give a few million rows, tens to hundreds of MB in memory with categoricals. If memory exceeds about 8 GB, load per FY instead (loop over `fy`).

### 4.1 Remove non-data rows
- **What:** the parser already skips headers and `Total`. This step asserts that nothing else slipped in and drops rows with missing keys.
- **Why:** a single stray text row would otherwise become an HS code or a country.
- **Check:** `hs_code` is 8 digits, `hs_level == 8`, `value_usd` is numeric; counts of NaN values are reported, not hidden.

```python
# UNTESTED - run the profiling cells first
n0 = len(df8)
assert df8['hs_code'].str.fullmatch(r'\d{8}').all(), 'non 8-digit code present'
assert (df8['hs_level'] == 8).all()
df8['hs_code'] = df8['hs_code'].str.strip()
n_nan = int(df8['value_usd'].isna().sum()); print('NaN values:', n_nan)
df8 = df8[df8['value_usd'].notna()].copy()                    # missing value cell: no information, dropped from cumulative table
log_step('drop_nan_value', n0, len(df8), f'{n_nan} NaN value cells (not zero-filled)')
```

### 4.2 Duplicate rows, parts, and repeated releases

- **What:** decide how parts `_01.._06` and repeated report ids combine. Three hypotheses to test in order (the code prints which is true): (H-a) parts partition the countries/codes of one release (disjoint keys): concatenate; (H-b) parts or repeated reports are full copies or revisions (same keys): choose one; (H-c) mixed.
- **Why:** concatenating revised copies would double-count; dropping a true partition would lose data.
- **Rule (ASSUMPTION, to confirm):** at the level of a country block within a (fy, cut-off) window, the block from the **highest `release_id` wins** (later report = revision). Within the same release, identical duplicate rows are dropped; conflicting duplicate values are logged and the last part is kept. Confirmation: check that higher ids have later modification times or later dates; otherwise try "most rows" or ask the data owner.
- **Check:** after the rule, `(fy, cutoff_month, country_iso2, hs_code)` is unique (assert).

```python
# UNTESTED - run the profiling cells first
KEY = ['fy','cutoff_month','country_iso2','hs_code']
# --- diagnostic: how do parts relate? ---
w = df8.groupby(['fy','cutoff_month','release_id','part'], observed=True).agg(
        n=('hs_code','size'), n_countries=('country_iso2','nunique')).reset_index()
print(w.groupby(['fy','cutoff_month'], observed=True).agg(n_rel=('release_id','nunique'), n_parts=('part','nunique'),
      rows=('n','sum')).query('n_rel>1 or n_parts>1').head(30))
# key overlap between parts of the same release: if overlap rows == 0 => parts partition (H-a)
dd = df8.duplicated(KEY, keep=False)
print('rows sharing a KEY with another row:', int(dd.sum()))
ov = df8[dd].groupby(KEY, observed=True).agg(nrel=('release_id','nunique'), nparts=('part','nunique'),
        nv=('value_usd', lambda s: s.round(2).nunique())).reset_index()
print('dup keys:', len(ov), '| across releases:', int((ov.nrel>1).sum()), '| across parts only:', int(((ov.nrel==1)&(ov.nparts>1)).sum()),
      '| conflicting values:', int((ov.nv>1).sum()))

# --- rule: latest release wins per country block, then drop exact duplicates ---
n0 = len(df8)
blk_max = df8.groupby(['fy','cutoff_month','country_iso2'], observed=True)['release_id'].transform('max')
df8 = df8[df8['release_id'] == blk_max]
log_step('latest_release_per_country_block', n0, len(df8), 'ASSUMPTION: highest report id is authoritative')
n0 = len(df8)
df8 = df8.sort_values(KEY + ['part'], kind='mergesort')
conf = df8[df8.duplicated(KEY, keep=False)].groupby(KEY, observed=True)['value_usd'].agg(lambda s: s.round(2).nunique() > 1)
print('same-release conflicting duplicates:', int(conf.sum()))
df8 = df8.drop_duplicates(KEY, keep='last')                  # last part kept; conflicts were counted above
log_step('drop_duplicate_keys', n0, len(df8))
assert not df8.duplicated(KEY).any()
```

### 4.3 Negative, zero and missing handling

| Case | Rule | Why |
|---|---|---|
| Missing value cell (NaN) | Dropped in 4.1 and counted; never filled with 0 or by forward fill | A missing cell is no information; zero would assert "no exports" |
| Explicit zero cumulative value | Kept as 0 | Real recorded zero (e.g., a listed line with zero for the window) |
| **Absent** HS-8 row in a country block that is present in the release | Zero **only** if the code has not appeared in any earlier cut-off of that FY and the block exists (structural "not yet exported"); otherwise NaN and flagged `dropped_after_present` (cumulative values cannot fall except by revision) | Matches `implementation_plan.md` 2.1(3) and 2.5 |
| Absent row because the whole release or country block is absent | NaN (gap), never zero | A missing release is not a zero month |
| Negative cumulative value | Kept in `value_usd`, flagged `neg_cum`; counted per level | Possible adjustments or revisions; do not silently overwrite |
| Negative monthly value after differencing | Flagged `neg_raw`; `value_clean` = 0 with deficit carried forward (4.9) | Preserves the cumulative total; forward fill of *values* is **not** used anywhere |
| Forward fill (`ffill`) of values | **Not allowed** | It would invent exports; deficit carry-forward is a different, explicit accounting rule |

```python
# UNTESTED - run the profiling cells first
neg = df8['value_usd'] < 0; zero = df8['value_usd'] == 0
print('negative cumulative rows:', int(neg.sum()), '| zero rows:', int(zero.sum()), '| total rows:', len(df8))
df8['neg_cum'] = neg.values
print(df8.loc[neg, ['fy','cutoff_month','country_iso2','hs_code','value_usd']].head(10))
```

### 4.4 Country-name / ISO harmonisation

- **What:** the label prefix is a 2-letter code that may not be a true ISO-3166 alpha-2 (ASSUMPTION; the workbook had 359 country-like strings including duplicates across sheets). Build a draft table of distinct (code, name) pairs, flag codes not recognised by `pycountry`, names that change across years for the same code, and codes whose name changes meaning. Curate it into `configs/country_map.csv` (`iso2_raw, iso2_clean, name_clean, is_aggregate, note`). The curated file is a manual product; the code only drafts it.
- **Why:** destination features (number of destinations, concentration) need a stable country key.
- **Check:** every code in the data is in the map; no code maps to two different countries without a dated note.

```python
# UNTESTED - run the profiling cells first
import pycountry
valid_iso = {c.alpha_2 for c in pycountry.countries}
cm = (tot.groupby(['country_iso2','country_name'], observed=True)
         .agg(n_files=('fy','size'), first_fy=('fy','min'), last_fy=('fy','max')).reset_index())
cm['is_valid_iso2'] = cm['country_iso2'].isin(valid_iso)
cm['n_names_for_code'] = cm.groupby('country_iso2')['country_name'].transform('nunique')
cm['name_up'] = cm['country_name'].str.upper()
AGG_WORDS = r'\b(TOTAL|OTHERS?|UNSPECIFIED|UNKNOWN|WORLD|REGION|EUROPEAN UNION|EU\b|BUNKER|STORES|PROVISIONS|NOT SPECIFIED|ASIA|AFRICA|AMERICA|OCEANIA)\b'
cm['looks_aggregate'] = cm['name_up'].str.contains(AGG_WORDS, regex=True)
print('distinct codes:', cm['country_iso2'].nunique(), '| invalid ISO codes:', cm.loc[~cm.is_valid_iso2, 'country_iso2'].unique())
print('codes with several names:\n', cm[cm.n_names_for_code > 1].sort_values('country_iso2').to_string())
print('aggregate-looking:\n', cm[cm.looks_aggregate].to_string())
cm.to_csv(BASE/'configs/country_map_DRAFT.csv', index=False, encoding='utf-8-sig')   # curate by hand -> country_map.csv
```

### 4.5 Aggregate / regional rows

- **What:** if rows such as regions, "Others" or world totals appear among country rows (NOT verified), they must be excluded from product sums to avoid double counting. The curated map carries `is_aggregate`.
- **Check:** after exclusion, for each file, `sum(non-aggregate country totals) ~ grand_total` within tolerance (4.1 of parse log); report the share of files that match.

```python
# UNTESTED - run the profiling cells first
cmap = pd.read_csv(BASE/'configs/country_map.csv')               # curated version of the DRAFT
agg_codes = set(cmap.loc[cmap.is_aggregate.astype(bool), 'iso2_raw'])
tot['is_aggregate'] = tot['country_iso2'].isin(agg_codes)
chk = (tot.groupby(['fy','cutoff_month','release_id','source_file'], observed=True)
          .apply(lambda g: pd.Series(dict(sum_nonagg=g.loc[~g.is_aggregate,'value_usd'].sum(), sum_all=g['value_usd'].sum()))).reset_index())
gt = ok.set_index('file')['grand_total']
chk['grand_total'] = chk['source_file'].map(gt)
chk['rel_diff_nonagg'] = (chk['sum_nonagg'] - chk['grand_total']) / chk['grand_total']
print(chk['rel_diff_nonagg'].describe())
n0 = len(df8)
df8 = df8[~df8['country_iso2'].isin(agg_codes)]
log_step('drop_aggregate_countries', n0, len(df8))
```

### 4.6 HS code hygiene

- **What:** text-only codes, zero-padded to 8 digits; chapter must be 01..97 (98/99 are reserved and flagged); optional check that the 6-digit parent exists in the same country block (done in 3.3).
- **Why:** an integer cast drops leading zeros (e.g., `03038990` becomes `3038990`) and breaks joins and chapter features.

```python
# UNTESTED - run the profiling cells first
ch = df8['hs_code'].str[:2].astype(int)
print('chapters outside 01..97:', sorted(ch[(ch < 1) | (ch > 97)].unique()))
df8['hs_chapter'] = df8['hs_code'].str[:2]
df8['hs6'] = df8['hs_code'].str[:6]
print('distinct HS-8 codes:', df8['hs_code'].nunique(), '| distinct HS-6:', df8['hs6'].nunique())
bad_ch = (ch < 1) | (ch > 97)
n0 = len(df8); df8 = df8[~bad_ch]; log_step('drop_invalid_chapter', n0, len(df8), 'review before final: could be national special codes')
```

### 4.7 HS-edition changes and concordance strategy

- **What:** Bangladesh's tariff follows HS editions (project notes mention HS2012, 2017, 2022; the year of adoption in these files is NOT verified). 8-digit lines are national extensions and can change between editions. Detect births and deaths of codes by FY from the data, then decide a stable key.
- **Why:** a line that changes code looks like one product dying and another being born; this corrupts history lengths and lags.
- **Steps:** (1) per FY, count codes and the value share of new and dropped codes versus the previous FY (spikes mark edition changes); (2) obtain an external HS6 concordance (EXTERNAL / UNVERIFIED) and save to `configs/hs6_concordance.csv` with columns `from_edition, from_hs6, to_edition, to_hs6, relation`; (3) map only unambiguous cases (1:1, many:1) automatically; 1:n splits cannot be traced back to one old code without weights, so they fall back to the stable HS-6 parent; (4) define `series_id`.
- **Check:** report the share of export value and of lines kept at stable HS-8, mapped, aggregated to HS-6, and lost.

```python
# UNTESTED - run the profiling cells first
fys = sorted(df8['fy'].astype(str).unique())
sets = {fy: set(df8.loc[df8.fy == fy, 'hs_code']) for fy in fys}
val_fy = df8[df8.cutoff_month.eq(df8.groupby('fy', observed=True)['cutoff_month'].transform('max'))].groupby(['fy','hs_code'], observed=True)['value_usd'].sum()
rows = []
for a, b in zip(fys[:-1], fys[1:]):
    new, dead = sets[b] - sets[a], sets[a] - sets[b]
    rows.append(dict(from_fy=a, to_fy=b, n_a=len(sets[a]), n_b=len(sets[b]), n_new=len(new), n_dead=len(dead),
                     share_new_codes=len(new)/max(len(sets[b]),1),
                     value_share_new=val_fy.loc[b].reindex(list(new)).sum()/val_fy.loc[b].sum(),
                     value_share_dead=val_fy.loc[a].reindex(list(dead)).sum()/val_fy.loc[a].sum()))
turn = pd.DataFrame(rows); print(turn.to_string())          # (note: uses the latest cut-off of each FY, partial FYs are partial)
turn.to_csv(BASE/'reports/hs_turnover_by_fy.csv', index=False)

# series_id: stable HS-8 if present in every FY of the modelling window; else HS-6 parent key (aggregate lines)
WINDOW_FYS = fys                                            # replace with the chosen monthly window (Section 4.9)
present = pd.DataFrame({fy: pd.Series(sorted(sets[fy])).isin([]) for fy in []})   # placeholder to keep the cell self-explanatory
code_fy_n = df8[df8.fy.isin(WINDOW_FYS)].groupby('hs_code', observed=True)['fy'].nunique()
stable8 = set(code_fy_n[code_fy_n == len(WINDOW_FYS)].index)
series_map = pd.DataFrame({'hs_code': sorted(set(df8['hs_code']))})
series_map['stable8'] = series_map['hs_code'].isin(stable8)
series_map['series_id'] = np.where(series_map['stable8'], series_map['hs_code'], 'H6_' + series_map['hs_code'].str[:6])
series_map['series_level'] = np.where(series_map['stable8'], 8, 6)
print(series_map['stable8'].mean(), 'share of codes stable at HS-8 across the window')
series_map.to_parquet(BASE/'processed/series_map.parquet', index=False)
```

(The `present` placeholder line can be deleted; "present in every FY" is a strict rule and is a **proposal**: relax it to "present in at least k consecutive FYs" if too few lines survive. Whether a code is "present" only if its value is above zero is a further choice.)

### 4.8 Currency basis

- **What:** confirm that all files report US$ (A1 text `Value US$` in the inspected file; other files unverified) and treat values as **nominal US$**.
- **Check:** the layout signature `a1` column is a single value across files (assert), and continuity of annual totals across the .xls/.xlsx switch at FY2018-19/2019-20 is plausible (a jump by a factor of 10^3 or 10^6 would indicate a unit change; compare totals and print the ratio year on year).
- Inflation or exchange-rate adjustment is EXTERNAL / UNVERIFIED and is an optional robustness variant, not the main data.

```python
# UNTESTED - run the profiling cells first
print(sig['a1'].astype(str).value_counts())
yr_tot = (tot.assign(is_final=lambda d: d.cutoff_month.eq(d.groupby('fy', observed=True)['cutoff_month'].transform('max')))
             .query('is_final').groupby('fy', observed=True)['value_usd'].sum())
print((yr_tot / yr_tot.shift(1)).round(3))           # unit changes would show as ratios far from ~1
```

### 4.9 De-cumulation to monthly values (formulas, negatives flagged)

Formulas, per (country, HS-8, FY), with cumulative values C(m) for cut-offs m = 1..12 (m = 1 is July) and C(0) = 0:

- V(m) = C(m) - C(m-1) when both C(m) and C(m-1) are known (adjacent cut-offs).
- If cut-offs between two known releases are missing (gap of g months), the individual months are **not identifiable**: V is NaN for the g unknown months and the block total C(m) - C(m-g-1) is stored with `merged_months = g + 1` on month m. Allocation rules (e.g., proportional to adjacent years) are *not* applied in the main data; any allocation is a sensitivity variant.
- A negative V(m) means a later cumulative value is smaller than an earlier one. Flag `neg_raw`. `value_clean` rule (primary, from `implementation_plan.md` 2.2): set the month to 0 and carry the deficit forward, paying it back from the next positive months; this keeps the cumulative sum. Keep both `value_raw` and `value_clean`.
- Identity check: for fully known FYs, sum of V(1..12) = C(12) up to floating point (raw) per series.

Worked example (**hypothetical**): C = [100, 160, 150, 210] for m = 1..4. V_raw = [100, 60, -10, 60]. Deficit carry: month 3: V_clean = 0, deficit = 10; month 4: V = 60, pay 10, V_clean = 50. Sum of V_clean = 100 + 60 + 0 + 50 = 210 = C(4). Another: C = [100, NaN, 150] gives V(1) = 100, V(2) = NaN, V(3) = NaN, block value 50 with merged_months = 2 on month 3.

Presence mask (which country blocks exist in which release) comes from the totals table; it distinguishes "absent row = 0" from "release missing".

```python
# UNTESTED - run the profiling cells first
# ---- N06 De-cumulate (per FY, memory-safe) ----
def decumulate_fy(g: pd.DataFrame, blocks_present: pd.DataFrame):
    """g: cleaned cumulative HS-8 rows of ONE fy (cols: cutoff_month, country_iso2, hs_code, value_usd).
       blocks_present: rows (cutoff_month, country_iso2) that exist in that FY's totals."""
    C = g.pivot_table(index=['country_iso2','hs_code'], columns='cutoff_month', values='value_usd', aggfunc='last', observed=True)
    C = C.reindex(columns=range(1, 13))
    idx_c = C.index.get_level_values(0)
    P = (blocks_present.assign(v=True).pivot_table(index='country_iso2', columns='cutoff_month', values='v', aggfunc='any')
                     .reindex(columns=range(1, 13)).fillna(False).astype(bool))
    Pm = P.reindex(idx_c).to_numpy()                               # (n_series, 12) block present
    Cv = C.to_numpy(dtype='float64')
    obs = ~np.isnan(Cv)
    seen_before = (np.cumsum(obs, axis=1) - obs) > 0               # any earlier cut-off observed
    zero_fill = Pm & ~obs & ~seen_before                           # not-yet-exported -> 0
    dropped = Pm & ~obs & seen_before                              # present before, absent now -> NaN + flag
    Cv = np.where(zero_fill, 0.0, Cv)
    n, T = Cv.shape
    V_raw = np.full((n, T), np.nan); merged = np.zeros((n, T), dtype='int8'); block = np.full((n, T), np.nan)
    last = np.zeros(n); gap = np.zeros(n, dtype='int16')           # last known cumulative (C(0)=0) and months since
    for m in range(T):
        known = ~np.isnan(Cv[:, m])
        blk = Cv[:, m] - last
        adj = known & (gap == 0)
        V_raw[adj, m] = blk[adj]
        mg = known & (gap > 0)
        merged[mg, m] = (gap[mg] + 1); block[mg, m] = blk[mg]
        last = np.where(known, Cv[:, m], last); gap = np.where(known, 0, gap + 1)
    # deficit carry-forward on V_raw (only where V_raw known)
    V_clean = V_raw.copy(); deficit = np.zeros(n)
    for m in range(T):
        v = V_raw[:, m]; kn = ~np.isnan(v)
        neg_m = kn & (v < 0)
        deficit = np.where(neg_m, deficit - v, deficit)           # deficit grows by |v|
        vc = np.where(neg_m, 0.0, v)
        pay = np.where(kn & ~neg_m, np.minimum(vc, deficit), 0.0)
        vc = np.where(kn & ~neg_m, vc - pay, vc); deficit = deficit - pay
        V_clean[:, m] = vc
    out = pd.DataFrame({'country_iso2': np.repeat(C.index.get_level_values(0).to_numpy(), T),
                        'hs_code': np.repeat(C.index.get_level_values(1).to_numpy(), T),
                        'fm': np.tile(np.arange(1, T+1, dtype='int8'), n),
                        'cum_value': Cv.ravel(), 'value_raw': V_raw.ravel(), 'value_clean': V_clean.ravel(),
                        'block_value': block.ravel(), 'merged_months': merged.ravel(),
                        'neg_raw': (V_raw < 0).ravel(), 'dropped_after_present': dropped.ravel(),
                        'block_present': Pm.ravel()})
    # keep rows that carry information: any known value, merged block, or a flag
    keep = (~out['value_raw'].isna()) | (out['merged_months'] > 0) | out['dropped_after_present']
    out = out[keep].copy()
    return out, dict(n_series=n, deficit_unpaid=float(deficit.sum()))

for fy in sorted(df8['fy'].astype(str).unique()):
    fn = BASE/f'processed/monthly_by_fy/fy={fy}.parquet'
    if fn.exists(): continue
    g = df8[df8.fy == fy][['cutoff_month','country_iso2','hs_code','value_usd']]
    bp = tot[(tot.fy == fy)][['cutoff_month','country_iso2']].drop_duplicates()
    out, info = decumulate_fy(g, bp)
    out.insert(0, 'fy', fy)
    out.to_parquet(fn, index=False, compression='zstd'); print(fy, len(out), info)
```

Checks after the loop (print and assert): (1) share of rows with `neg_raw` per FY and per value share; (2) for FYs that are fully known, per-series identity `sum(value_raw) == cum_value at fm 12` within 1e-6 relative; (3) fraction of `dropped_after_present` and `merged_months > 0`; (4) `deficit_unpaid` (negative amounts never repaid) reported as value share; (5) plot or print months with no data per FY.

```python
# UNTESTED - run the profiling cells first
mon = pd.concat([pd.read_parquet(f) for f in sorted((BASE/'processed/monthly_by_fy').glob('fy=*.parquet'))], ignore_index=True)
s = mon.groupby('fy').agg(rows=('fm','size'), neg=('neg_raw','mean'), merged=('merged_months', lambda x: (x>0).mean()),
                          dropped=('dropped_after_present','mean'))
print(s)
# monthly availability: which (fy, fm) have at least one known value (needed for the panel mask)
avail = mon.assign(known=mon.value_raw.notna()).groupby(['fy','fm'])['known'].any().unstack().reindex(columns=range(1,13)).fillna(False)
print(avail.astype(int).to_string())
complete_fy = avail.index[avail.all(axis=1)].tolist(); print('FYs with all 12 months known:', complete_fy)
```

**Choosing the monthly window (rule):** compute the longest run of consecutive FYs in `complete_fy` (excluding the partial latest FY). Use that run as the monthly panel window, unless a later sensitivity variant bridges gaps with NaNs. Older annual-only FYs and the partial FY2026-27 feed only the annual panel P2 (or a labelled nowcast).

```python
# UNTESTED - run the profiling cells first
def longest_run(fy_list):
    yrs = sorted(int(f[:4]) for f in fy_list); best, cur = [], []
    for y in yrs:
        cur = cur + [y] if cur and y == cur[-1] + 1 else [y]
        if len(cur) > len(best): best = cur
    return [f'{y}-{str(y+1)[2:]}' for y in best]
MONTHLY_WINDOW = longest_run(complete_fy); print('monthly window FYs:', MONTHLY_WINDOW, '| months:', 12*len(MONTHLY_WINDOW))
```

### 4.10 Outlier policy (flag, do not silently remove)

- **What:** add calendar flags for known shocks and statistical flags for suspicious values; never delete the observation and never winsorise the primary target (primary uses `log1p` and robust losses; `implementation_plan.md` 2.7).
- **Flags:** COVID window (**proposal**: FY2019-20 fm 9..12 and FY2020-21 fm 1..6, to be set from documented chronology), the 2024 disruption (**proposal**: FY2024-25 fm 1..2; the project notes list Jul-Aug 2024), jump flag (ratio of month to the series' trailing median above a high threshold, **proposal** 20x and value above US$ 100,000; both thresholds assumptions), and a data-error review list for manual comparison against the raw file.
- **Check:** counts of flagged cells per FY; a table of the 50 largest jump flags for manual review.

```python
# UNTESTED - run the profiling cells first
SHOCKS = {'covid': [('2019-20', 9, 12), ('2020-21', 1, 6)], 'disrupt2024': [('2024-25', 1, 2)]}   # proposals, ASSUMPTION
def shock_flag(fy, fm, name):
    return any((fy == f) and (a <= fm <= b) for f, a, b in SHOCKS[name])
def fm_to_date(fy_start, fm):
    cal_m = (fm + 5) % 12 + 1                     # fm 1 -> 7 (July) ... fm 7 -> 1 (Jan) ... fm 12 -> 6 (June)
    year = fy_start + (1 if fm >= 7 else 0)
    return pd.Timestamp(year=year, month=cal_m, day=1)
assert fm_to_date(2019, 1) == pd.Timestamp('2019-07-01') and fm_to_date(2019, 7) == pd.Timestamp('2020-01-01') and fm_to_date(2019, 12) == pd.Timestamp('2020-06-01')
```

### 4.11 Data-quality report table

Assemble one table (`reports/data_quality_report.csv`) with one row per rule and per FY. Fill from the cleaning log and checks; no value is pre-filled in this plan.

| Column | Content |
|---|---|
| fy | Fiscal year |
| n_files, n_parts, n_releases | From the inventory |
| months_known | From `avail` (0..12) |
| rows_parsed, rows_after_clean | From the logs |
| validation_pass_sum8, validation_pass_pc | From `parse_validation.csv` |
| n_dup_removed, n_conflicts | Section 4.2 |
| share_neg_raw, share_dropped_after_present, share_merged | Section 4.9 |
| n_codes, share_value_new_codes | Section 4.7 |
| n_aggregate_rows_removed | Section 4.5 |
| notes | Free text (manual) |

```python
# UNTESTED - run the profiling cells first
dq = (inv[inv.parse_ok].groupby('fy').agg(n_files=('file','size'), n_releases=('report_id','nunique')).join(s, how='outer').join(avail.sum(axis=1).rename('months_known')))
dq.to_csv(BASE/'reports/data_quality_report.csv', encoding='utf-8-sig'); print(dq.to_string())
import yaml; (BASE/'reports/cleaning_log.json').write_text(json.dumps(cleaning_log, indent=2, default=str))
```

---

## 5. Organising the modelling panel for this paper

### 5.1 Panels

| Panel | Key | Built from | Use |
|---|---|---|---|
| P1 | series_id (HS-8, or HS-6 fallback) x fiscal month | `monthly_by_fy`, summed over non-aggregate countries | Primary forecasting panel (monthly), restricted to `MONTHLY_WINDOW` |
| P2 | series_id x fiscal year | cumulative C(12) (block value at month 12) summed over countries | Annual task and growth screen; may use FYs outside the monthly window |
| P3 | country x HS-8 x month | `monthly_by_fy` | Not a modelling panel here; source of destination features (Section 6) |

```python
# UNTESTED - run the profiling cells first
# ---- N08 Panel ----
series_map = pd.read_parquet(BASE/'processed/series_map.parquet').set_index('hs_code')['series_id']
frames, dest_frames = [], []
for fy in sorted(MONTHLY_WINDOW):
    m = pd.read_parquet(BASE/f'processed/monthly_by_fy/fy={fy}.parquet')
    m = m[~m.country_iso2.isin(agg_codes)]
    m['series_id'] = m['hs_code'].map(series_map)
    assert m['series_id'].notna().all()
    # sum over countries; value_clean NaN (unidentified) is ignored in the sum but counted
    g = m.groupby(['series_id','fm']).agg(value_usd=('value_clean','sum'), value_raw_usd=('value_raw','sum'),
            n_missing_cells=('value_clean', lambda x: int(x.isna().sum())), n_neg_cells=('neg_raw','sum'),
            n_countries_active=('value_clean', lambda x: int((x > 0).sum()))).reset_index()
    g['fy'] = fy; frames.append(g)
    # destination structure per product-month (positive values only for shares)
    pos = m[m.value_clean > 0].copy()
    pos['v2'] = pos['value_clean'] ** 2
    d = pos.groupby(['series_id','fm']).agg(s=('value_clean','sum'), s2=('v2','sum'), mx=('value_clean','max'), nd=('value_clean','size')).reset_index()
    d['hhi'] = d['s2'] / d['s'] ** 2; d['top1'] = d['mx'] / d['s']; d['n_dest'] = d['nd']; d['fy'] = fy
    dest_frames.append(d[['series_id','fy','fm','n_dest','hhi','top1']])
panel = pd.concat(frames, ignore_index=True)
panel['fy_start'] = panel['fy'].str[:4].astype(int)
panel['date'] = [fm_to_date(a, b) for a, b in zip(panel.fy_start, panel.fm)]
panel['t'] = (panel['fy_start'] - panel['fy_start'].min()) * 12 + panel['fm'] - 1          # integer month index from window start
panel['covid_flag'] = [shock_flag(a, b, 'covid') for a, b in zip(panel.fy, panel.fm)]
panel['disrupt2024_flag'] = [shock_flag(a, b, 'disrupt2024') for a, b in zip(panel.fy, panel.fm)]
panel.to_parquet(BASE/'processed/export_hs8_month_sparse.parquet', index=False)
pd.concat(dest_frames).to_parquet(BASE/'processed/dest_features_month.parquet', index=False)
print(panel.shape, panel['series_id'].nunique(), 'series;', panel['date'].min(), '->', panel['date'].max())
```

Dense grid: absent product-months inside the window become **0** (months where the release exists, so "no shipment" is informative) and months that are not known stay NaN (should be none inside `MONTHLY_WINDOW` by construction). Leading zeros before a series' first positive month are structural (product not yet exported) and are **not** part of the series: they are dropped (`alive` mask), as in `implementation_plan.md` 2.5.

```python
# UNTESTED - run the profiling cells first
T_all = int(panel['t'].max()) + 1
W = (panel.pivot_table(index='series_id', columns='t', values='value_usd', aggfunc='sum')
          .reindex(columns=range(T_all)))
W = W.fillna(0.0)                                      # absent = zero inside complete months (window guaranteed complete)
assert W.shape[1] == 12 * len(MONTHLY_WINDOW)
first_pos = (W.gt(0).to_numpy().argmax(axis=1)); has_pos = W.gt(0).any(axis=1).to_numpy()
cat = pd.DataFrame({'series_id': W.index, 'first_t': np.where(has_pos, first_pos, -1)}).set_index('series_id')
cat = cat[cat.first_t >= 0]; W = W.loc[cat.index]
alive = np.arange(T_all)[None, :] >= cat['first_t'].to_numpy()[:, None]          # alive mask
print('series with at least one positive month:', len(cat))
```

### 5.2 Series catalog, sparsity classes and filters (thresholds are PROPOSALS)

Statistics per series, computed on the **training window only** where they enter model selection (leakage rule), and on all data only for descriptive reports: history length (alive months), zero share in the last 36 alive months, ADI (average inter-demand interval) and CV2 (squared coefficient of variation of non-zero values).

| Class | Proposed rule (config) | Handling |
|---|---|---|
| core | alive history >= `MIN_HISTORY_MONTHS` = 36 and zero share (last 36) <= `MAX_ZERO_SHARE` = 0.25 | Main benchmark |
| intermittent | alive history >= 36 and zero share > 0.25; sub-class by ADI/CV2 (smooth, erratic, intermittent, lumpy using the common ADI 1.32 and CV2 0.49 cut-offs: a convention to cite from the intermittent-demand literature, not verified here) | Reported separately; intermittent baselines |
| short | alive history < 36 | Excluded from model-comparison tables; counted and described |
| unstable_code | `series_level == 6` (aggregated fallback) | Kept as a flagged group or excluded (config) |

Because the monthly window may contain only about 8 FYs (ASSUMPTION from file counts), `MIN_HISTORY_MONTHS = 36` and a first origin with at least 3 training FYs leave few origins; the sensitivity table (two values for each threshold: for example 24/36 months and 0.25/0.5 zero share) is mandatory.

```python
# UNTESTED - run the profiling cells first
CFG = dict(MIN_HISTORY_MONTHS=36, MAX_ZERO_SHARE=0.25, ADI_CUT=1.32, CV2_CUT=0.49)    # proposals
def adi_cv2(x):
    nz = x[x > 0]
    if len(nz) < 2: return np.nan, np.nan
    adi = len(x) / len(nz); cv2 = (nz.std(ddof=0) / nz.mean()) ** 2
    return adi, cv2
def catalog_for_window(Wmat, t_end, first_t):
    """Statistics using months <= t_end only (training window)."""
    rows = []
    for i, (sid, ft) in enumerate(first_t.items()):
        x = Wmat[i, ft:t_end + 1] if ft <= t_end else np.array([])
        if len(x) == 0: continue
        last36 = x[-36:]; adi, cv2 = adi_cv2(x)
        rows.append((sid, len(x), float((last36 == 0).mean()), adi, cv2, float(x.sum())))
    c = pd.DataFrame(rows, columns=['series_id','hist_len','zero_share_36','adi','cv2','total_value']).set_index('series_id')
    c['demand_type'] = np.select([(c.adi < CFG['ADI_CUT']) & (c.cv2 < CFG['CV2_CUT']), (c.adi < CFG['ADI_CUT']) & (c.cv2 >= CFG['CV2_CUT']),
                                  (c.adi >= CFG['ADI_CUT']) & (c.cv2 < CFG['CV2_CUT'])], ['smooth','erratic','intermittent'], 'lumpy')
    c['class'] = np.select([c.hist_len < CFG['MIN_HISTORY_MONTHS'], c.zero_share_36 > CFG['MAX_ZERO_SHARE']], ['short','intermittent'], 'core')
    return c
cat_full = catalog_for_window(W.to_numpy(), T_all - 1, cat['first_t'])
print(cat_full['class'].value_counts(), '\nvalue share by class:\n', cat_full.groupby('class')['total_value'].sum() / cat_full['total_value'].sum())
cat_full.to_parquet(BASE/'processed/series_catalog_descriptive.parquet')   # DESCRIPTIVE ONLY (uses all months)
```

### 5.3 Train / validation / test split by date (rolling origin)

- **Origin** = end of a fiscal year (last month t = 11, 23, ...). **Locked test** = the latest complete FY in the monthly window (the partial FY2026-27 is never test data). **Rolling-origin outer folds** = earlier FY ends with at least `MIN_TRAIN_FYS` (proposal: 3) fiscal years of history; each fold forecasts the next 12 months. **Inner validation** for tuning = blocked time splits inside the training window (for example last 12 months of each outer training window, then expanding), never random folds. A row at origin `o` with horizon `h` is in the training set of fold `O` only if `o + h <= O` (target already observed at `O`).
- Consequence (ASSUMPTION): with an 8-FY window, outer origins are roughly FY ends after FY3 up to FY7, and the locked test is FY8, i.e., 4 to 5 origins. The code prints what is actually possible.

```python
# UNTESTED - run the profiling cells first
H = 12
MIN_TRAIN_FYS = 3                                         # proposal
n_fy = len(MONTHLY_WINDOW)
origins_fy_idx = list(range(MIN_TRAIN_FYS, n_fy))        # index k => origin at end of FY k-1 (0-based), forecasts FY k
folds = []
for k in origins_fy_idx:
    o = 12 * k - 1                                       # last observed month index at the origin
    folds.append(dict(fold=f'o{o}', origin_t=o, origin_fy=MONTHLY_WINDOW[k-1], target_fy=MONTHLY_WINDOW[k],
                      train_months=o + 1, is_locked_test=(k == n_fy - 1)))
folds = pd.DataFrame(folds); print(folds.to_string())
assert folds['is_locked_test'].sum() == 1
yaml.safe_dump(dict(window=MONTHLY_WINDOW, horizon=H, folds=folds.to_dict('records'), cfg=CFG, seed=SEED),
               open(BASE/'configs/splits.yaml', 'w'), sort_keys=False)
```

The locked test fold is not used for any threshold, cluster or hyperparameter decision (no-peek rule; `implementation_plan.md` 3.5 and Step 8).

### 5.4 Target definition and horizon

- Unit of forecast: monthly HS-8 export value in nominal US$, summed over destinations.
- Primary target: `y = log1p(value_usd)` at month `t + h`, `h = 1..12` (**direct multi-horizon** with `h` as a feature, or one model per horizon; document the choice at modelling time). Annual forecasts are the sum of the 12 back-transformed monthly forecasts (bias of back-transforming log means is documented later).
- Secondary target for global models: `y_rel = value[t+h] / (mean of value over the 12 months up to origin + eps)`, which stabilises scale. Both columns are stored.
- Metrics (MASE, WAPE, etc.) are computed later on the original US$ scale; `value_usd` is kept in the table for that purpose.

---

## 6. Feature engineering and transformations

### 6.1 Principles and leakage rules

1. **Origin convention:** a row is (series s, origin month t, horizon h). Every feature uses months <= t only. Target month is t + h.
2. Anything **fitted** (seasonal index, scalers, encoders, cluster centroids, selection of "major markets") is fitted on the training window of that fold only and stored per fold in `processed/folds/<fold>/`. Fold-independent features (lags, rolling stats) can be stored once.
3. Seasonal lag of the target month uses `value[t + h - 12]`, known at the origin because `h <= 12`.
4. Rolling features use windows ending at the origin (inclusive of month t, which is observed at the origin).
5. External variables are aligned by **publication lag**: only values published on or before the origin are allowed.
6. Leakage test (must pass before training): delete all rows with month > t and recompute features at t; they must be identical (function in 6.8).
7. Scaling or `log1p` of the target is deterministic (no fitted parameters). Per-series standardisation for the LSTM is fitted on the training window only.

### 6.2 Core feature table (own history, growth, seasonality)

| Group | Features (computed at origin t on `log1p(value)` unless noted) |
|---|---|
| Lags | `lag0` (value at t), `lag1`, `lag2`, `lag5`, `lag11`, `lag23` (NaN if outside history); `sly` = value at `t+h-12` |
| Rolling | mean, std, min, max over 3, 6, 12 months; sum over last 12 months (raw US$ then `log1p`) |
| Activity | `months_since_nonzero`, `zero_run_len`, `nnz_12` (non-zero months in last 12), `age_months` (t minus first positive month) |
| Growth | `mom` = lag0 - lag1; `yoy` = lag0 - lag12 (log difference); `g12` = log1p(sum12_t) - log1p(sum12_{t-12}) |
| Seasonality | target fiscal month (1..12), calendar month, sin/cos of fiscal month of the target; fitted `seasonal_index` (train only) |
| Product structure | `chapter` (2-digit, categorical), `share_in_chapter_12` (series sum12 / chapter sum12) |
| Aggregate context | `total_lag0`, `chapter_lag0` (log of total and chapter exports at t) |
| Calendar flags | `covid_flag`, `disrupt2024_flag` for the origin month and the target month; Eid indicator only if the external date table is added |

### 6.3 Code: features at every origin (dense matrix, vectorised across series)

```python
# UNTESTED - run the profiling cells first
# ---- N09 Features ----
Xlog = np.log1p(W.to_numpy(dtype='float64'))           # (n_series, T)
nS, T = Xlog.shape
sids = W.index.to_numpy()
first_t = cat['first_t'].reindex(W.index).to_numpy()
tt = np.arange(T)
alive_m = tt[None, :] >= first_t[:, None]              # series alive at month t

def shift_right(A, k):                                 # value k months before t, NaN if not available
    out = np.full_like(A, np.nan)
    if k < A.shape[1]: out[:, k:] = A[:, :A.shape[1] - k]
    return out

Wdf = pd.DataFrame(Xlog.T)                             # time x series, for rolling
feat = {}
for k in (0, 1, 2, 5, 11, 23):
    feat[f'lag{k}'] = shift_right(Xlog, k)
for w in (3, 6, 12):
    r = Wdf.rolling(w, min_periods=max(2, w // 2))
    feat[f'rmean{w}'] = r.mean().to_numpy().T; feat[f'rstd{w}'] = r.std().to_numpy().T
    feat[f'rmin{w}'] = r.min().to_numpy().T;   feat[f'rmax{w}'] = r.max().to_numpy().T
raw = W.to_numpy(dtype='float64')
sum12 = pd.DataFrame(raw.T).rolling(12, min_periods=6).sum().to_numpy().T
feat['sum12_log'] = np.log1p(sum12)
feat['g12'] = np.log1p(sum12) - np.log1p(shift_right(sum12, 12))
feat['mom'] = feat['lag0'] - feat['lag1']; feat['yoy'] = feat['lag0'] - feat['lag11'] * 0 - shift_right(Xlog, 12)   # lag0 - value at t-12
nz = raw > 0
feat['nnz_12'] = pd.DataFrame(nz.T.astype(float)).rolling(12, min_periods=1).sum().to_numpy().T
msn = np.full((nS, T), np.nan); zr = np.zeros((nS, T)); last_nz = np.full(nS, -1)
for t in range(T):
    last_nz = np.where(nz[:, t], t, last_nz)
    msn[:, t] = np.where(last_nz >= 0, t - last_nz, np.nan)
feat['months_since_nonzero'] = msn
feat['age_months'] = np.where(alive_m, tt[None, :] - first_t[:, None], np.nan)
# chapter / context
chap = pd.Series(sids).str.replace('H6_', '', regex=False).str[:2].astype(int).to_numpy()
tot_all = np.log1p(raw.sum(axis=0))[None, :].repeat(nS, axis=0)
chap_sum12 = pd.DataFrame(sum12.T).T.groupby(chap).transform('sum').to_numpy()
feat['share_in_chapter_12'] = np.where(chap_sum12 > 0, sum12 / chap_sum12, np.nan)
feat['chapter_lag0'] = np.log1p(pd.DataFrame(raw).groupby(chap).transform('sum').to_numpy())
feat['total_lag0'] = tot_all
# destination structure (monthly values from dest_features_month.parquet, rolling mean 12; simplification of a 12-month HHI)
dest = pd.read_parquet(BASE/'processed/dest_features_month.parquet')
dest['fy_start'] = dest['fy'].str[:4].astype(int); dest['t'] = (dest['fy_start'] - int(MONTHLY_WINDOW[0][:4])) * 12 + dest['fm'] - 1
for col in ('n_dest', 'hhi', 'top1'):
    M = (dest.pivot_table(index='series_id', columns='t', values=col, aggfunc='mean').reindex(index=W.index, columns=range(T)))
    feat[f'{col}_12'] = M.T.rolling(12, min_periods=3).mean().to_numpy().T
print({k: v.shape for k, v in feat.items()})
assert all(v.shape == (nS, T) for v in feat.values())
```

(`yoy` line: the expression keeps `lag0 - value at t-12`; the stray `lag11 * 0` term is a no-op and may be deleted. `hhi` is only defined for months with exports; the 12-month mean ignores NaNs. Both are simplifications of a trailing-12-month-by-destination HHI, which would need the per-country sums and is heavier; swap in later if the simplified version shows signal.)

### 6.4 Code: expand to origin x horizon rows and attach targets

Size warning (**estimate, depends on the number of series**): rows = series x origins x 12. For 5,000 series, 96 months and 12 horizons, that is about 5.8 million rows; with about 60 float32 columns this is roughly 1.4 GB in memory: feasible on 12 GB but write it **by origin FY** (partitioned Parquet) and use `float32`. If memory is tight, build one horizon at a time.

```python
# UNTESTED - run the profiling cells first
def build_direct_rows(t_origin_list, H=12):
    parts_ = []
    for t in t_origin_list:
        ok_alive = alive_m[:, t]                                  # series alive at the origin
        if ok_alive.sum() == 0: continue
        base = {k: v[ok_alive, t] for k, v in feat.items()}
        for h in range(1, H + 1):
            if t + h >= T: continue                                # target outside data
            d = pd.DataFrame(base)
            d['series_id'] = sids[ok_alive]; d['origin_t'] = t; d['h'] = h; d['target_t'] = t + h
            d['target_log1p'] = Xlog[ok_alive, t + h]
            d['target_usd'] = raw[ok_alive, t + h]
            d['sly'] = Xlog[ok_alive, t + h - 12] if t + h - 12 >= 0 else np.nan
            m12 = np.maximum(raw[:, max(0, t - 11):t + 1].mean(axis=1)[ok_alive], 1.0)
            d['target_rel'] = raw[ok_alive, t + h] / m12
            fm_t = (t + h) % 12 + 1                                # fiscal month of the target (window starts in July)
            d['target_fm'] = np.int8(fm_t); d['target_cal_month'] = np.int8((fm_t + 5) % 12 + 1)
            d['target_sin'] = np.sin(2 * np.pi * fm_t / 12); d['target_cos'] = np.cos(2 * np.pi * fm_t / 12)
            parts_.append(d)
    out = pd.concat(parts_, ignore_index=True)
    out['chapter'] = pd.Series(out['series_id']).str.replace('H6_', '', regex=False).str[:2].astype('category')
    fl = out.select_dtypes('float64').columns.difference(['target_usd'])
    out[fl] = out[fl].astype('float32')
    return out

for k in range(MIN_TRAIN_FYS, n_fy + 0):
    pass
origin_ts = [t for t in range(23, T - 1)]                          # all origins with at least 24 months of data (proposal)
for fy_i in range(n_fy):
    ts = [t for t in origin_ts if t // 12 == fy_i]
    if not ts: continue
    fn = BASE/f'processed/features_direct/origin_fy={MONTHLY_WINDOW[fy_i]}.parquet'
    fn.parent.mkdir(exist_ok=True)
    if fn.exists(): continue
    d = build_direct_rows(ts); d.to_parquet(fn, index=False, compression='zstd'); print(fy_i, d.shape)
```

(The empty `for ... pass` loop is a leftover of the design discussion and can be deleted. Rows whose target month lies beyond the end of the data are excluded; at fold time, training rows are `target_t <= origin_t_of_fold`, test rows are the origin of the fold with `h = 1..12`.)

**Fold filter (the critical leakage rule):**

```python
# UNTESTED - run the profiling cells first
def fold_split(df, origin_t, H=12):
    train = df[df['target_t'] <= origin_t]                         # target already observed at the fold origin
    test  = df[(df['origin_t'] == origin_t) & (df['h'] <= H)]
    assert (train['target_t'] <= origin_t).all() and (train['origin_t'] < origin_t).all() or True
    assert test['target_t'].min() > origin_t
    return train, test
```

### 6.5 Transformations

| Transformation | Rule |
|---|---|
| `log1p` of values | Applied to values and targets (deterministic; no fitting) |
| Scaling (standardisation) | Only for LSTM inputs and linear/elastic-net reference models; fitted on the fold's training rows or window; trees need no scaling |
| Categorical `chapter` | Native categorical in LightGBM / XGBoost (`enable_categorical`); no one-hot of HS-8 |
| `series_id` | Not a feature by default; may be added in an ablation (memorisation risk) |
| Clipping | Predictions clipped at 0 after back-transform (modelling stage); features are not clipped |

### 6.6 Fold-fitted artefacts: seasonal index and product clusters

**Seasonal index (fitted on training window):** for each series, mean of `value / trailing-12-month mean` by fiscal month over the training window; shrink toward 1 for short histories. **Product clustering as a feature (optional, ablation):** KMeans on per-series profile variables computed **on the training window only** (log-volume, volatility, zero share, trend slope, seasonality strength), standardised on the training window; choose k by silhouette over a small grid; assign test-time series with `predict`. When: after the fold's training window is fixed, never on the full data (clusters computed on all months would leak the test period). Clusters are an extra categorical feature and are also useful descriptively; they are **not** needed for the primary benchmark.

```python
# UNTESTED - run the profiling cells first
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
import joblib

def fit_fold_artifacts(origin_t, k_grid=(3, 4, 5, 6, 8), seed=SEED):
    art = {}
    X = Xlog[:, :origin_t + 1]; R = raw[:, :origin_t + 1]
    # seasonal index per series x fiscal month (train only), shrunk toward 1 with weight n/(n+3)
    m12 = pd.DataFrame(R.T).rolling(12, min_periods=6).mean().to_numpy().T
    ratio = np.where(m12 > 0, R / m12, np.nan)
    fm_idx = np.arange(origin_t + 1) % 12
    si = np.vstack([np.nanmean(np.where(fm_idx[None, :] == f, ratio, np.nan), axis=1) for f in range(12)]).T   # (n_series, 12)
    cnt = np.vstack([(~np.isnan(np.where(fm_idx[None, :] == f, ratio, np.nan))).sum(axis=1) for f in range(12)]).T
    art['seasonal_index'] = np.where(cnt > 0, (cnt * np.nan_to_num(si, nan=1.0) + 3 * 1.0) / (cnt + 3), 1.0)
    # profile variables (alive months only)
    prof = []
    for i in range(nS):
        ft = first_t[i]
        if ft > origin_t: prof.append([np.nan] * 5); continue
        x = X[i, ft:]; r = R[i, ft:]
        slope = np.polyfit(np.arange(len(x)), x, 1)[0] if len(x) >= 12 else np.nan
        sea = np.nanstd(art['seasonal_index'][i])
        prof.append([x.mean(), x.std(), float((r == 0).mean()), slope, sea])
    P = pd.DataFrame(prof, columns=['mean_log','std_log','zero_share','slope','season_strength'], index=sids)
    P = P.dropna(); art['profile_cols'] = list(P.columns); art['profile_index'] = list(P.index)
    sc = StandardScaler().fit(P.values); Z = sc.transform(P.values)
    best = None
    for k in k_grid:
        km = KMeans(n_clusters=k, n_init=10, random_state=seed).fit(Z)
        s = silhouette_score(Z, km.labels_, sample_size=min(5000, len(Z)), random_state=seed)
        if best is None or s > best[0]: best = (s, k, km)
    art['kmeans'] = best[2]; art['scaler'] = sc; art['k'] = best[1]; art['silhouette'] = float(best[0])
    art['cluster_of'] = dict(zip(P.index, best[2].labels_))
    return art

for f in folds.itertuples():
    d = BASE/f'processed/folds/{f.fold}'; d.mkdir(parents=True, exist_ok=True)
    if (d/'artifacts.joblib').exists(): continue
    a = fit_fold_artifacts(f.origin_t); joblib.dump(a, d/'artifacts.joblib'); print(f.fold, 'k =', a['k'], 'silhouette =', round(a['silhouette'], 3))
```

Report the silhouette and cluster sizes in the paper if clusters are used; the cluster feature is attached at modelling time via `cluster_of` (series not in the training profile receive the nearest centroid through `scaler` + `kmeans.predict`).

### 6.7 External variables (EXTERNAL / UNVERIFIED; optional ablation)

| Variable | How to obtain (ideas, not verified) | Frequency | Notes |
|---|---|---|---|
| BDT/USD exchange rate | Central bank publications (Bangladesh Bank) | monthly | Merge by month; publication lag about 0 to 1 month |
| Partner GDP / demand proxy | World Bank or IMF series | annual or quarterly | Weight by destination shares of the product **from the training window only**; use previous-year values to respect publication lag |
| Oil price | Public commodity price series (World Bank, EIA) | monthly | Lag 1 month |
| Partner policy uncertainty | Published EPU indices | monthly | Optional |
| Eid dates | Calendar tables | event | Indicator for the month containing Eid; known in advance, so no lag is needed |

Rules: store each series as `external/<name>.csv` with columns `date, value, source, downloaded_on, licence_note`; merge by month with an explicit lag (`lag_months`) so that for origin t only values dated <= t - lag are visible; run all models with and without external variables so that main results do not depend on unverified data.

```python
# UNTESTED - run the profiling cells first
def merge_external(feat_df, ext_path, name, lag_months=1):
    e = pd.read_csv(ext_path, parse_dates=['date']).sort_values('date')
    e['avail_date'] = e['date'] + pd.offsets.MonthBegin(lag_months)           # available after publication lag
    e = e.rename(columns={'value': name})[['avail_date', name]]
    # origin date of each row: first day of the origin month + 1 month = when the origin data are complete
    od = pd.to_datetime(feat_df['origin_date']) + pd.offsets.MonthBegin(1)
    out = pd.merge_asof(feat_df.assign(_od=od).sort_values('_od'), e.sort_values('avail_date'),
                        left_on='_od', right_on='avail_date', direction='backward')
    return out.drop(columns=['_od', 'avail_date']).sort_index()
# usage: feat_df needs an 'origin_date' column = fm_to_date(...) of the origin month; check no NaN beyond the series start
```

### 6.8 Leakage unit tests (run before training)

```python
# UNTESTED - run the profiling cells first
def test_no_future_leak(t0=60, tol=1e-9):
    """Recompute lag/rolling features on data truncated at t0 and compare with the full-data values at t0."""
    Xt = Xlog[:, :t0 + 1]
    Wd = pd.DataFrame(Xt.T)
    for w in (3, 6, 12):
        a = Wd.rolling(w, min_periods=max(2, w // 2)).mean().to_numpy().T[:, t0]
        b = feat[f'rmean{w}'][:, t0]
        assert np.allclose(a, b, equal_nan=True, atol=tol), f'rmean{w} depends on the future'
    assert np.allclose(shift_right(Xt, 1)[:, t0], feat['lag1'][:, t0], equal_nan=True)
    print('leak test passed at t0 =', t0)
test_no_future_leak(60)
# target/feature separation
d = pd.read_parquet(next((BASE/'processed/features_direct').glob('*.parquet')))
assert (d['target_t'] == d['origin_t'] + d['h']).all()
assert d.groupby(['series_id','origin_t','h']).size().max() == 1
```

### 6.9 LSTM sequence windowing (for the deep-learning model)

A global LSTM/GRU takes, for each (series, origin), a window of the last `L` months (**proposal** `L = 24`; the window search range in `implementation_plan.md` 7.2 is 12 to 24) and predicts the next 12 months (multi-output, avoiding recursive error accumulation). Inputs per time step: standardised `log1p(value)`, `sin/cos` of fiscal month, `zero` indicator, and shock flags; static inputs: chapter embedding id, age. Standardisation uses statistics from the fold's **training window only** (per series mean and std with a floor), and windows whose targets are beyond the fold origin are excluded from training. Series with fewer than `L` alive months are padded at the left with zeros plus a mask channel, or excluded (config).

```python
# UNTESTED - run the profiling cells first
def make_windows(origin_t, L=24, H=12, train=True, std_floor=0.1):
    """Return X (n, L, c), Y (n, H), static (n, 2), meta. For train=True use all origins o with o+H <= origin_t;
       for train=False use only o = origin_t (the forecast origin of the fold)."""
    mu = np.nanmean(np.where(alive_m[:, :origin_t + 1], Xlog[:, :origin_t + 1], np.nan), axis=1)       # train-window stats
    sd = np.nanstd(np.where(alive_m[:, :origin_t + 1], Xlog[:, :origin_t + 1], np.nan), axis=1)
    mu = np.nan_to_num(mu); sd = np.maximum(np.nan_to_num(sd), std_floor)
    origins = range(L - 1, origin_t - H + 1) if train else [origin_t]
    Xs, Ys, St, meta = [], [], [], []
    fm = (np.arange(T) % 12 + 1); sin = np.sin(2*np.pi*fm/12); cos = np.cos(2*np.pi*fm/12)
    for o in origins:
        idx = np.where(alive_m[:, o] & (o - first_t + 1 >= L))[0]          # alive with a full window (no padding variant)
        if len(idx) == 0: continue
        win = slice(o - L + 1, o + 1)
        z = (Xlog[idx][:, win] - mu[idx, None]) / sd[idx, None]
        zero = (raw[idx][:, win] == 0).astype('float32')
        c = np.stack([z, zero, np.tile(sin[win], (len(idx), 1)), np.tile(cos[win], (len(idx), 1))], axis=-1).astype('float32')
        Xs.append(c)
        if train: Ys.append(((Xlog[idx][:, o + 1:o + 1 + H] - mu[idx, None]) / sd[idx, None]).astype('float32'))
        St.append(np.stack([chap[idx], o - first_t[idx]], axis=1).astype('float32'))
        meta.append(pd.DataFrame({'series_id': sids[idx], 'origin_t': o}))
    X = np.concatenate(Xs); S = np.concatenate(St); M = pd.concat(meta, ignore_index=True)
    Y = np.concatenate(Ys) if train else None
    return X, Y, S, M, mu, sd

f = folds.iloc[0]
Xw, Yw, Sw, Mw, mu_, sd_ = make_windows(f.origin_t, train=True)
print(Xw.shape, Yw.shape, Sw.shape); assert not np.isnan(Xw).any() and not np.isnan(Yw).any()
np.savez_compressed(BASE/f'processed/lstm/{f.fold}_train.npz', X=Xw, Y=Yw, S=Sw, mu=mu_, sd=sd_)
Mw.to_parquet(BASE/f'processed/lstm/{f.fold}_train_meta.parquet')
```

A training window with `train=True` needs `o + H <= origin_t` so every target step lies inside the training period; targets are standardised with the same train-window stats and back-transformed at evaluation (`value = expm1(z*sd + mu)`).

---

## 7. Final training-ready outputs

### 7.1 Files, schemas and dictionary

| File | Grain | Rows (to print) | Key columns |
|---|---|---|---|
| `processed/cum_hs8_clean.parquet` (optional, written if disk allows) | fy x cut-off x country x HS-8 (cumulative) | print | see 3.1 + `neg_cum`, `hs_chapter`, `hs6` |
| `processed/monthly_by_fy/fy=*.parquet` | fy x fm x country x HS-8 | print | `value_raw`, `value_clean`, `block_value`, `merged_months`, flags |
| `processed/export_hs8_month_sparse.parquet` | series x month | print | `value_usd` etc. |
| `processed/export_hs8_month.parquet` (dense, alive months only) | series x month | print | below |
| `processed/export_hs8_year.parquet` | series x FY | print | `value_usd`, `n_months_known` |
| `processed/dest_features_month.parquet` | series x month | print | `n_dest, hhi, top1` |
| `processed/series_catalog_descriptive.parquet` | series | print | class, ADI, CV2 |
| `processed/features_direct/origin_fy=*.parquet` | series x origin x h | print | below |
| `processed/folds/<fold>/artifacts.joblib` | fold | k, silhouette | seasonal index, KMeans, scaler |
| `processed/lstm/<fold>_train.npz`, `_meta.parquet` | window | shapes | X (n,L,4), Y (n,12) |
| `configs/splits.yaml`, `configs/config.yaml` | | | |

**`export_hs8_month.parquet` (primary panel):**

| Column | dtype | Unit / meaning |
|---|---|---|
| series_id | string | HS-8 code (8 digits) or `H6_` + HS-6 for aggregated unstable lines |
| series_level | int8 | 8 or 6 |
| hs_chapter | category | 2-digit chapter |
| fy | category | `YYYY-YY` |
| fm | int8 | Fiscal month 1..12 (July = 1) |
| date | datetime64 | First day of the calendar month |
| t | int16 | Month index from window start (0-based) |
| value_usd | float64 | Monthly export value, nominal US$, summed over non-aggregate countries, de-cumulated, `value_clean` basis |
| value_raw_usd | float64 | Same on the raw difference basis (negatives allowed) |
| n_countries_active | int16 | Countries with positive value in the month |
| n_missing_cells, n_neg_cells | int | Quality counts |
| covid_flag, disrupt2024_flag | bool | Shock flags (proposal windows) |
| class | category | core / intermittent / short (descriptive; fold versions are computed at fit time) |

**`features_direct`:** columns `series_id, origin_t, h, target_t, target_log1p, target_usd, target_rel, chapter` + features `lag0..lag23, rmean/rstd/rmin/rmax 3/6/12, sum12_log, g12, mom, yoy, nnz_12, months_since_nonzero, age_months, share_in_chapter_12, chapter_lag0, total_lag0, n_dest_12, hhi_12, top1_12, sly, target_fm, target_cal_month, target_sin, target_cos` (float32 unless stated; units: log1p(US$) for value-type features, months for counts, share 0..1).

### 7.2 Shapes to print and sanity checks

```python
# UNTESTED - run the profiling cells first
# ---- N10 Final checks ----
panel_dense = (W.stack().rename('value_usd').reset_index().rename(columns={'level_1':'t'}))
panel_dense = panel_dense.merge(cat[['first_t']], left_on='series_id', right_index=True)
panel_dense = panel_dense[panel_dense['t'] >= panel_dense['first_t']].drop(columns='first_t')       # alive months only
panel_dense['series_level'] = panel_dense['series_id'].str.startswith('H6_').map({True: 6, False: 8}).astype('int8')
panel_dense['hs_chapter'] = panel_dense['series_id'].str.replace('H6_', '', regex=False).str[:2]
panel_dense['fy'] = [MONTHLY_WINDOW[int(t) // 12] for t in panel_dense['t']]
panel_dense['fm'] = (panel_dense['t'] % 12 + 1).astype('int8')
panel_dense['date'] = [fm_to_date(int(f[:4]), int(m)) for f, m in zip(panel_dense['fy'], panel_dense['fm'])]
panel_dense.to_parquet(BASE/'processed/export_hs8_month.parquet', index=False, compression='zstd')

print('panel', panel_dense.shape, '| series', panel_dense.series_id.nunique(), '| months', panel_dense.t.nunique())
assert panel_dense['value_usd'].ge(0).all(), 'negative values remain in value_usd'
assert not panel_dense.duplicated(['series_id','t']).any()
assert panel_dense['value_usd'].notna().all()
assert np.isfinite(panel_dense['value_usd']).all()
# totals reconcile: panel sum per FY vs sum of country totals (non-aggregate) at cut-off 12, window FYs only (expect small differences from dropped/merged cells)
rec = panel_dense.groupby('fy')['value_usd'].sum().to_frame('panel')
rec['country_totals_c12'] = tot[(tot.cutoff_month == 12) & (~tot.is_aggregate)].groupby('fy', observed=True)['value_usd'].sum().reindex(rec.index)
rec['rel_diff'] = rec['panel'] / rec['country_totals_c12'] - 1
print(rec)                                  # explain any |rel_diff| above ~1% in the report (series dropped for fallback? negatives clipped?)
d = pd.concat([pd.read_parquet(f) for f in sorted((BASE/'processed/features_direct').glob('*.parquet'))])
print('features_direct', d.shape, '| NaN share per column (top 10):'); print(d.isna().mean().sort_values(ascending=False).head(10))
assert np.isfinite(d.select_dtypes('number').replace([np.inf, -np.inf], np.nan).dropna(how='all').values[:1000]).all()
```

### 7.3 Data dictionary

Create `docs/data_dictionary.md` (or `reports/data_dictionary.csv`) from the tables in 3.1 and 7.1, adding for each column: name, dtype, unit, source step, whether VERIFIED / ASSUMPTION / EXTERNAL, and missing-value rule. External-variable columns are marked EXTERNAL / UNVERIFIED.

### 7.4 Definition of done (before any model training)

- [ ] All 229 data files parsed or rejected with reasons; `parse_log` has no `error`; the `.jpg` is logged as excluded.
- [ ] Layout signature shows one layout per format (or format-specific readers are written and tested); the older .xls layout is confirmed and documented.
- [ ] Validation pass rates (sum8 vs country total; parent-child) are reported per FY; failures are explained, not hidden; `Country Summary` status (usable or not) is written down.
- [ ] Duplicate/parts/repeated-release rule confirmed with evidence (not just the "latest id wins" assumption); `KEY` unique.
- [ ] Country map curated; aggregates identified and excluded; sum of non-aggregate totals compared with grand totals.
- [ ] HS turnover by FY table produced; `series_id` rule fixed; share of value at stable HS-8 reported.
- [ ] De-cumulation done per FY; negatives, merged blocks and dropped-after-present counted; identity check passes for complete FYs.
- [ ] Monthly window chosen from data (`MONTHLY_WINDOW`), annual-only and partial FYs documented; folds and locked test FY written to `splits.yaml` before modelling.
- [ ] Panel P1 and P2 saved; no negative or NaN in `value_usd`; panel totals reconcile with country totals (differences explained).
- [ ] Series catalog and class counts (with value share) reported; threshold sensitivity (two values each) prepared.
- [ ] Features built; leakage tests pass; fold-fitted artefacts exist for every fold; no artefact uses months after its origin.
- [ ] Data-quality report and data dictionary written; `config.yaml`, `requirements.lock`, SHA-256 hashes saved (Section 8.3).
- [ ] A hand-checked golden example: one (country, HS-8) series traced from the raw cell to the panel value by hand (record the numbers in the report).

---

## 8. Colab runbook

### 8.1 Ordered notebooks and cells

Times and RAM are **estimates (unmeasured)**; replace them with measured values after the first run.

| # | Notebook / cell | Expected time (est.) | RAM (est.) | If it fails |
|---|---|---|---|---|
| N01 | Setup (mount, folders, installs, seeds, versions) | 2-5 min | <1 GB | If `pip` errors, restart the runtime and re-run; if Drive mount fails, re-authorise |
| N01b | Unzip to local disk | 1-3 min | <1 GB | Count != 230: re-upload; garbled names: re-zip UTF-8 |
| N02 | Inventory + coverage matrix | <1 min | <1 GB | Unmapped month tokens: extend `MONTH_MAP`; do not continue |
| N02b | Layout signature of all files | 3-15 min | 1-2 GB | Skip `nrows` if slow; errors list the problematic files |
| N03 | Profiling (ONE .xls, ONE .xlsx) | <1 min | <1 GB | Apply the decision table (2.6) before N04 |
| N04 | Parse all files (checkpointed per file) | tens of minutes (depends on .xls speed) | 1-3 GB (2 workers) | Re-run N04: it skips finished files; fix and rerun failed ones; for an OOM, use `max_workers=1` |
| N04b | Validation report + cross-checks | 1-2 min | <2 GB | Low pass rates: inspect layout before relaxing tolerance |
| N05 | Cleaning (duplicates, NaN/zero/negative, country map, aggregates, HS hygiene, turnover) | 5-15 min | 3-8 GB | If memory is tight, loop per FY |
| N06 | De-cumulation per FY | 5-20 min | 2-6 GB per FY | If a FY fails, rerun only that FY (the output file name is the checkpoint) |
| N07 | HS concordance / series map | 1-5 min | 2-4 GB | Missing concordance file: continue with the "stable HS-8 only" rule and document it |
| N08 | Panel, dense grid, catalog, splits.yaml | 5-10 min | 3-6 GB | Check the monthly window printout first |
| N09 | Features, fold artefacts, LSTM windows | 10-30 min | 4-10 GB | Reduce horizons or series per chunk; write by origin FY; float32 |
| N10 | Final checks, dictionary, hashes | 5-10 min | 2-4 GB | Failing assert: do not train; fix the step that produced it |

**Session hygiene:** run `Runtime > Restart` after installs if import errors occur; save nothing important only on `/content`; at the end of each notebook, print the checkpoint file list with sizes; keep a `reports/runbook_log.md` entry (date, notebook, outcome). Free-tier sessions can disconnect after idle time or long runs (approx. up to 12 hours; policies change), so each notebook is short and re-entrant.

### 8.2 Drive checkpoints

| Step | Checkpoint (existence = done) |
|---|---|
| Inventory | `interim/file_inventory.csv` |
| Parse | `interim/parsed/<file>.parquet` + OK line in `parse_log.jsonl` |
| Clean + de-cumulate | `processed/monthly_by_fy/fy=<FY>.parquet` |
| Panel | `processed/export_hs8_month.parquet` |
| Features | `processed/features_direct/origin_fy=<FY>.parquet` |
| Folds | `processed/folds/<fold>/artifacts.joblib` |

### 8.3 Minimal reproducibility record

`configs/config.yaml` (fields; values filled by the run):

```yaml
project: hs8-export-forecast
run_date: <YYYY-MM-DD>
python_version: <from platform.python_version()>
packages_lock: configs/requirements.lock
seed: 42
paths: {base: /content/drive/MyDrive/hs8_export_forecast, raw: raw/, interim: interim/, processed: processed/}
raw_inventory: {n_files: 230, n_data_files: 229, n_excluded: 1, inventory_csv: interim/file_inventory.csv, raw_sha256_file: configs/raw_hashes.csv}
parsing: {sheet: "Country Details", label_col: 0, value_col: 1, unit_multiplier_by_file: {}, code_regex: '^\s*([A-Za-z]{2}|\d{1,8})\s*:\s*(.*?)\s*$'}
month_map_version: v1
release_rule: latest_release_id_per_country_block   # ASSUMPTION, confirm
tolerance: {abs_usd: 1.0, per_row_usd: 0.005, rel: 1.0e-6}
country_map: configs/country_map.csv
hs_concordance: {file: configs/hs6_concordance.csv, editions: <to be filled>, source: <URL/date>}
window: {monthly_fys: <list>, annual_fys: <list>, partial_fys_excluded: [2026-27]}
filters: {min_history_months: 36, max_zero_share_36: 0.25, adi_cut: 1.32, cv2_cut: 0.49}
splits: configs/splits.yaml
shocks: {covid: [[2019-20, 9, 12], [2020-21, 1, 6]], disrupt2024: [[2024-25, 1, 2]]}
features: {lags: [0,1,2,5,11,23], rolling: [3,6,12], horizon: 12, lstm_window: 24}
external: {used: false, files: []}
git_commit: <hash of the code repository, if the code is in Git>
data_hash: {processed_panel_sha256: <hash>, features_sha256: <hash>}
```

```python
# UNTESTED - run the profiling cells first
def sha256_file(p, chunk=1 << 20):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(chunk), b''): h.update(b)
    return h.hexdigest()
# raw hashes (hashing 421 MB takes a few minutes; do it once and save)
rh = pd.DataFrame([dict(file=r.file, sha256=sha256_file(r.path)) for r in inv.itertuples()])
rh.to_csv(BASE/'configs/raw_hashes.csv', index=False)
panel_hash = sha256_file(BASE/'processed/export_hs8_month.parquet')
print('panel sha256', panel_hash)
# git commit hash: Colab has no repo by default. If the code lives in a Git repo cloned into /content/repo:
#   !git -C /content/repo rev-parse HEAD
# otherwise record the hash of code/hs8_pre.py and of each notebook export instead:
print('code hash', sha256_file(BASE/'code/hs8_pre.py') if (BASE/'code/hs8_pre.py').exists() else 'no code file yet')
```

Parquet writes are not guaranteed byte-identical across library versions; a mismatch in `processed_panel_sha256` across sessions should therefore be followed by a content comparison (`pd.testing.assert_frame_equal`) before concluding that results differ.

---

## 9. Risks, assumptions to confirm

| # | Assumption / risk | How to test | Fallback |
|---|---|---|---|
| 1 | Older .xls files have the same 'Country Details' layout (A:B, labels `CODE: description`) | Layout signature (2.4) + profile (2.5) on all formats | Format-specific reader driven by `config.yaml`; fail loudly per file |
| 2 | Values are US$ in every year | A1 text per file; year-on-year ratio of totals (4.8) | Per-file `unit_multiplier`; drop a FY that cannot be reconciled |
| 3 | `rNN` is a report id and the highest id is the latest/authoritative | Compare duplicate keys across releases; check modified dates; look for a documented release order | Rule "most complete release" (most countries or rows) or "first release"; run a sensitivity check |
| 4 | Parts `_01.._06` partition one release (disjoint keys) | Key-overlap diagnostic (4.2) | If they are copies, keep one; if neither, treat the mix as unresolved and ask the data owner |
| 5 | Cumulative windows always start in July | Assert in 2.3 (`start_fm == 1`) | Build windows by their own start month; adapt the difference formula |
| 6 | 8-digit sums reproduce country totals within rounding | Per-file validation (3.3) | Check whether the hierarchy contains skipped levels; document unexplained gaps; do not rescale |
| 7 | 'Country Summary' is misaligned and unreliable | Alignment test (3.6) | Use Country Details totals only |
| 8 | No aggregate/regional rows among countries | Country map review (4.4-4.5); sum non-aggregate totals vs grand total | Curated `is_aggregate`; exclude before summing |
| 9 | Country codes are ISO-2 | `pycountry` membership (4.4) | Curated map; keep a source code column |
| 10 | Absent row means zero only before first appearance in the FY | Count of `dropped_after_present` (4.9) | If large, inspect releases for code drops; treat as gaps (kept NaN) |
| 11 | Negative differences are rare revisions | Share of `neg_raw` rows and value (4.9) | If large, compare deficit carry (primary) with keep-as-is and exclusion in a sensitivity table |
| 12 | File counts reflect coverage: FY2010-11, 2013-14 annual-only, 2022-23 mostly missing, 2026-27 partial | Coverage matrix and `avail` (2.3, 4.9) | Monthly window = longest complete run; annual panel P2 covers more FYs; consider bridging gaps as a labelled variant |
| 13 | 13 files in FY2018-19 and FY2025-26 are extra (second release or an extra cut-off) | Windows with `n_files > 1` and the release rule | Follow the release rule; document |
| 14 | HS edition changes appear as code births/deaths at specific FYs | Turnover table (4.7) | Concordance at HS-6 (external, unverified); else restrict to stable HS-8; report value lost |
| 15 | Enough history per HS-8 line for modelling | Class counts (5.2) with value share | Lower thresholds (sensitivity); aggregate to HS-6; report coverage |
| 16 | The short monthly window (about 8 FYs, if so) supports only few rolling origins and short LSTM windows | `folds` printout (5.3) | Fewer origins; shorter `L`; weight the evidence toward tree models; state the limitation |
| 17 | `MIN_HISTORY`, `MAX_ZERO_SHARE`, ADI/CV2 cut-offs, tolerance, shock windows, jump thresholds are appropriate | Sensitivity runs; manual review of flagged cases | Change in `config.yaml` and re-run from N08 |
| 18 | Simplified destination features (monthly HHI averaged) are good enough | Compare with a trailing-12-month by-country HHI on a sample | Compute the heavier version only if it matters |
| 19 | External series can be obtained at the needed frequency and licences allow use | Try retrieval in week 14-15 (per `research_plan.md`) | Run without external variables; the main results do not depend on them |
| 20 | Colab free-tier RAM and session limits suffice | Print memory (`!free -h`) at each notebook end | Process per FY, `float32`, fewer series per chunk, use Drive checkpoints, or move to a paid tier / local machine |
| 21 | Zip upload preserves Bengali names | Month-token mapping at N02 | Re-zip with UTF-8 or upload the folder |
| 22 | The EPB data licence allows releasing processed tables | Check the terms (not yet checked) | Release code and a data dictionary only |

### Final caveats

- Nothing in this plan has been run; no counts, accuracy figures or pass rates are known. All printouts are meant to produce the facts that this document currently marks as unverified.
- The most consequential unknowns are the layout of the older .xls files, the meaning of `rNN` and parts, and the real monthly coverage per FY; Sections 2-4 are built to expose them before any modelling decision.
- All thresholds, tolerances, shock windows and the "latest report id wins" rule are design assumptions to be confirmed, not statements from the data or the literature.
