# Dataset Preprocessing Plan (Google Colab): EPB Raw Files to the Data Layer of the Export Decision-Support System

Paper 5: *A Machine Learning-Based Intelligent Decision Support Framework for Bangladesh's Export Performance Analysis and Strategic Forecasting.*
Companion files in this folder: `research_plan.md`, `implementation_plan.md`, and the repository-level `C:\Resreach\IMPLEMENTATION_PLAN.md`. Where this file is more detailed than `implementation_plan.md` (Steps 2 to 4 there), it refines it and does not contradict it.

## Status and labelling rules (read first)
- **No code in this file has been executed.** The author's PC has no Python and the sandbox that produced this plan could not run Colab. Every code block is **untested - run the profiling cells first** (Section 2.5). Each block carries `assert` and `print` lines so that a wrong assumption fails loudly instead of silently producing a wrong table.
- **VERIFIED facts** (inspected in the raw folder or one workbook) are listed in 0.2. **Everything else is an ASSUMPTION** and is marked `ASSUMPTION` in the text, with a test in Section 10.
- **No results are claimed.** Worked examples are hypothetical and use made-up numbers. No row counts, file counts per table or timings are asserted; run-time and RAM figures in Section 9 are expectations to be replaced by measured values.
- External variables (exchange rate, partner GDP, prices, HS concordance, country regions) are **not in the data**; Sections 4.5, 4.4 and 6.1 say how to source and merge them. They are marked `EXTERNAL / UNVERIFIED` until downloaded and checked.

---

## 0. Purpose, inputs, outputs, flow

### 0.1 Purpose
Turn the 230 raw EPB country-wise export files into the **data layer** of the decision-support system (DSS). The DSS has five stages: preprocessing, model training, forecasting, evaluation, dashboard. This file covers the data they all read and write. The rule of the architecture (implementation_plan.md, Step 1.2) is kept: **the dashboard never trains and never parses raw files; it only reads versioned Parquet "marts".**

### 0.2 Inputs (VERIFIED facts only)
| Item | Fact |
|---|---|
| Folder | `C:\Resreach\data\raw`: 230 files, 131 `.xls` (binary), 98 `.xlsx`, 1 `.jpg` (screenshot, excluded). About 421 MB. |
| File name pattern | `<FY short>_<FY long>[-](<period>)_r<report id>_<NN part>_Country_Wise_Export_Goods[...]`, e.g. `2017-18_2017-2018(জুলাই-অক্টোবর)_r167_01_Country_Wise_Export_Goods.xlsx`. Period names are Bengali with spelling variants (জানুয়ারী/জানুয়ারি, ফ্রেবুয়ারি/ফেব্রুয়ারি, a stray `্`, a trailing `-`) and a few English names (`July-April`). |
| Files per FY (names only) | 2010-11: 1; 2011-12: 12; 2012-13: 12; 2013-14: 1; 2014-15: 12; 2015-16: 72 (12 periods x 6 parts); 2016-17: 12; 2017-18: 12; 2018-19: 13; 2019-20: 12; 2020-21: 12; 2021-22: 12; 2022-23: 5; 2023-24: 12; 2024-25: 12; 2025-26: 13; 2026-27: 4. |
| Format by year | `.xls` up to FY2018-19, `.xlsx` afterwards. |
| One inspected `.xlsx` (2017-18, Jul-Oct, r167_01) | Sheets `Country Details`, `Country Summary`, `2 Digit`, `4 Digit`, `6 Digit`, `8 Digit`. `Country Details` has 28,658 rows, columns A:B only; A1 = `Value US$`; B3 holds a header string like `AE:UNITED ARAB EMIRATES` (pivot artefact); from row 4, column A is a label and column B a US$ value: a country row (total), then HS chapter (2-digit), heading (4), subheading (6), tariff line (8), then the next country; the last row is `Total`. Label format is `CODE: description` with inconsistent spacing after the colon. `8 Digit` has per-country 8-digit rows with unrounded floats; `Country Details` is rounded to 2 decimals. `Country Summary` (183 rows) looks misaligned in that file and is unreliable until checked. |

**NOT verified (ASSUMPTION until the profiling cells run):** older `.xls` layout; meaning of the r-numbers and of parts `_01` to `_06`; whether periods repeat; whether aggregates or regions appear among the countries; the HS edition per year; whether any monthly (non-cumulative) figures exist; whether quantity exists.

### 0.3 Outputs
Two families, both Parquet, both stamped with a `data_version`:
- **(a) Modelling tables** (`processed/`): clean long table; hierarchy tables; panels at several levels (monthly and annual); nowcast dataset; forecasting feature tables; clustering matrices; split definitions; evaluation-table schemas.
- **(b) Dashboard marts** (`marts/`): KPI overview, product explorer, forecast viewer, market view, segment view, model-explanation view, data-quality view.

### 0.4 Flow diagram
```
 raw/ (230 files: 131 xls, 98 xlsx, 1 jpg)                     Colab, Drive-backed
   |
   | N01 inventory: parse names (NFC, Bengali month map), hash, coverage matrix
   v
 interim/inventory.parquet ------------------------------------------+
   |                                                                  |
   | N02 parse 'Country Details' file by file (state machine)         |
   v                                                                  |
 interim/parsed/<sha>.parquet  (one per workbook, 12-column long)     |
   + interim/validation/<sha>.parquet (8-digit vs total, parent/child) |
   |                                                                  |
   | N03 clean: resolve repeated releases/parts, flags, ISO, HS       |
   v                                                                  |
 interim/clean/fy=<FY>.parquet  (clean CUMULATIVE long table)         |
   |                                                                  |
   | N04 aggregate to panels, de-cumulate, birth/zero rules           |
   v                                                                  |
 processed/cum/<panel>/   processed/monthly/<panel>.parquet           |
 processed/annual/<panel>.parquet   processed/hierarchy/*             |
   |                          \                                       |
   |                           \---- (a) MODELLING TABLES             |
   |                                 N05 nowcast_dataset              |
   |                                 N06 fc_monthly_<level> (features,|
   |                                     targets), fc_annual_<level>, |
   |                                     splits, lstm windows,        |
   |                                     cluster matrices             |
   |                                 -> models write eval_forecasts,  |
   |                                    eval_metrics, forecasts,      |
   |                                    segments, shap (NB07-08)      |
   |                                                                  |
   +---- (b) DASHBOARD MARTS  <--------------------------------------+
         N09 mart_kpi, mart_product_series, mart_market, mart_dq,
             mart_forecast, mart_backtest, mart_segments, mart_explain
         -> marts/*.parquet + marts/manifest.json (data_version)
         -> Streamlit/Plotly app reads only marts/
```

---

## 1. Colab setup

### 1.1 Drive layout
Everything durable lives on Google Drive (Colab's local disk is ephemeral and is wiped when the runtime recycles). For speed, copy `raw/` to Colab local disk at the start of each session and read from there.

```
MyDrive/export_dss/
  raw/        # the 229 spreadsheets (+ the .jpg is simply ignored); NOT in Git
  interim/    # inventory.parquet, parsed/, validation/, clean/, logs
  processed/  # cum/, monthly/, annual/, hierarchy/, nowcast/, forecasting/, clustering/, splits/
  marts/      # dashboard-ready Parquet + manifest.json
  external/   # fx, partner GDP, HS concordance, country reference (EXTERNAL / UNVERIFIED)
  reports/    # profiling output, data-quality reports, pip freeze, run manifests
  code/       # epb_prep.py etc. (also kept in Git, without data)
  configs/    # config.yaml, country_map.csv, months notes
  models/     # fitted models and model manifests (written by later notebooks)
```

### 1.2 Getting the 421 MB into Drive (not via Git)
- GitHub rejects files over 100 MB and the raw data should not be in the repository (see implementation_plan.md, Step 10.2). Use Drive.
- Option A (recommended): install Google Drive for desktop and copy `C:\Resreach\data\raw` into `My Drive\export_dss\raw`. This preserves Bengali file names.
- Option B: in the Drive web interface use "Upload folder". Slower and can stall on 400+ MB; resumable.
- Option C: zip locally, upload the zip, unzip in Colab. **Caution:** Windows PowerShell 5.1 `Compress-Archive` and some zip tools do not store UTF-8 file names reliably, so Bengali names can come back garbled after `unzip`. If you use a zip, create it with 7-Zip (UTF-8 names enabled) and then **check that the inventory in Section 2 parses every name** (it normalises to NFC, but cannot repair mojibake).
- After upload, print the file count and total size and compare with 230 / about 421 MB (cell 1.4).

### 1.3 Packages, pinning, seeds, checkpointing
Pre-installed Colab packages change over time (ASSUMPTION: pandas, numpy, scikit-learn, statsmodels, lightgbm and xgboost are present; confirm with the cell below). Install what is missing, then **freeze and save** the exact versions so a later session can reproduce them.

- `xlrd` 2.x reads only legacy `.xls` (needed for 131 files); `openpyxl` reads `.xlsx`; `pyarrow` writes Parquet; `pycountry` validates ISO codes; `pyyaml` reads the config.
- `statsmodels`, `lightgbm`, `xgboost`, `shap`, `scikit-learn` are for the later model notebooks; `plotly` and optional `streamlit` for the dashboard. `python-calamine` is an optional faster Excel reader (not required).
- Seeds: one `SEED` from `config.yaml` is applied to `random`, `numpy`, and passed explicitly to every estimator (`random_state` / `seed`).
- Checkpointing: every long step writes one file per unit of work (per workbook, per FY, per panel) and **skips units whose output already exists and whose input hash is unchanged**. If Colab disconnects, re-running the notebook resumes.

```python
# untested - run the profiling cells first
# Cell 1.1 - mount Drive, paths, config
from google.colab import drive
drive.mount('/content/drive')

import os, json, hashlib, random, shutil, sys, subprocess
from pathlib import Path

ROOT = Path('/content/drive/MyDrive/export_dss')
for d in ['raw', 'interim/parsed', 'interim/validation', 'interim/clean', 'processed/cum',
          'processed/monthly', 'processed/annual', 'processed/hierarchy', 'processed/nowcast',
          'processed/forecasting', 'processed/clustering', 'processed/splits',
          'marts', 'external', 'reports', 'code', 'configs', 'models']:
    (ROOT / d).mkdir(parents=True, exist_ok=True)

# local fast copy of raw (Drive reads are slow for hundreds of files)
LOCAL_RAW = Path('/content/raw')
if not LOCAL_RAW.exists():
    shutil.copytree(ROOT / 'raw', LOCAL_RAW)
files = [p for p in LOCAL_RAW.rglob('*') if p.is_file()]
print('files:', len(files), ' size MB:', round(sum(p.stat().st_size for p in files) / 1e6, 1))
print(pd.Series([p.suffix.lower() for p in files]).value_counts() if 'pd' in globals() else '')
# expected from the verified facts: 230 files, about 421 MB, .xls 131, .xlsx 98, .jpg 1
```

```python
# untested - run the profiling cells first
# Cell 1.2 - packages and versions
!pip -q install xlrd==2.0.1 openpyxl pyarrow pycountry pyyaml
# add only if the next import fails:  !pip -q install lightgbm xgboost shap statsmodels scikit-learn plotly
import pandas as pd, numpy as np, pyarrow, xlrd, openpyxl, yaml
for m in [pd, np, pyarrow, xlrd, openpyxl]:
    print(m.__name__, m.__version__)
assert xlrd.__version__.startswith('2'), 'xlrd 2.x reads .xls only, which is what we need'
out = subprocess.run([sys.executable, '-m', 'pip', 'freeze'], capture_output=True, text=True).stdout
(ROOT / 'reports' / 'requirements_frozen.txt').write_text(out)
```

### 1.4 Configuration file
One file controls thresholds, windows, seeds and flags. Values marked ASSUMPTION are starting points, not findings. Save as `configs/config.yaml` and load it in every notebook.

```python
# untested - run the profiling cells first
# Cell 1.3 - write and load config.yaml
CONFIG_TEXT = """
project: bd_export_dss
seed: 42
parse:
  sheet: "Country Details"
  tol_abs_per_row: 0.01        # rounding of 2 decimals per row (ASSUMPTION: values are rounded to 2 dp)
  tol_rel: 1.0e-6
  warn_share: 0.05             # share of failing parents that turns 'warn' into 'fail' (ASSUMPTION)
cleaning:
  release_rule: latest_release_wins   # ASSUMPTION - confirm in 4.2
  neg_tol: 1.0                 # US$; period values below -neg_tol are flagged revision_negative
  use_concordance: false       # switch on only after the concordance table is verified (4.5)
  exclude_aggregates: true     # drop rows flagged is_aggregate after manual review of country_map.csv
panel:
  levels: [total, country, hs2, hs4, hs6, country_hs2, country_hs4]
  min_months: 24               # eligibility (implementation_plan.md Step 4.4)
  max_zero_share: 0.5
events:                        # ASSUMPTION: dates are indicative, tune after looking at the data
  covid: ["2020-03-01", "2020-06-01"]
  disruption_2024: ["2024-07-01", "2024-08-01"]
outliers:
  window: 13
  mad_thr: 5.0
features:
  lags: [0,1,2,3,4,5,6,7,8,9,10,11,12]
  windows: [3, 6, 12]
  horizons: [1,2,3,4,5,6,7,8,9,10,11,12]
  ext_lag_months: 2            # external monthly covariates are shifted by this many months (ASSUMPTION)
split:
  monthly: {initial_months: 60, step_months: 3, horizon: 12}
  annual:  {initial_fy: 6, horizon: 1}
  nowcast: {initial_fy: 5}
lstm: {window: 24, horizon: 12}
cluster: {k_min: 2, k_max: 10, n_boot: 30, min_fy: 3, winsor: [0.01, 0.99]}
marts: {max_file_mb: 40}       # ASSUMPTION: keeps Streamlit loading fast
"""
(ROOT / 'configs' / 'config.yaml').write_text(CONFIG_TEXT)
CFG = yaml.safe_load((ROOT / 'configs' / 'config.yaml').read_text())
SEED = CFG['seed']
random.seed(SEED); np.random.seed(SEED)
CFG_HASH = hashlib.sha256(json.dumps(CFG, sort_keys=True).encode()).hexdigest()[:12]
print('config hash', CFG_HASH)
```

---

## 2. File inventory

### 2.1 What and why
Before parsing anything, build a table with one row per file: name parts (fiscal year, period, cut-off month, report id, part), extension, size, SHA-256. The **coverage matrix** (fiscal year x cut-off month) decides whether a monthly series is obtainable by differencing, and the hash makes every later step incremental and auditable. The `.jpg` is recorded and flagged `excluded`, not deleted.

### 2.2 Month-name normalisation
Rules: Unicode NFC first (so `য়` stored as one code point or two compares equal); remove zero-width characters; strip a stray hasanta `্` and `-`/space at the *ends* of a token (never inside a conjunct such as ফ্রে); then match by **stem** (start of word), so spelling variants map to the same month. Every unmapped token is logged with its file; nothing is guessed.

| Calendar month | Fiscal index (Jul=1) | Bengali stems used (variants covered) | English |
|---|---|---|---|
| July | 1 | জুলাই | jul |
| August | 2 | আগ (আগস্ট, আগষ্ট) | aug |
| September | 3 | সেপ্ট (সেপ্টেম্বর) | sep |
| October | 4 | অক্টো (অক্টোবর) | oct |
| November | 5 | নভে (নভেম্বর) | nov |
| December | 6 | ডিসে (ডিসেম্বর) | dec |
| January | 7 | জানু (জানুয়ারি, জানুয়ারী) | jan |
| February | 8 | ফেব, ফ্রেব (ফেব্রুয়ারি, ফ্রেবুয়ারি) | feb |
| March | 9 | মার্চ | mar |
| April | 10 | এপ্রিল | apr |
| May | 11 | মে | may |
| June | 12 | জুন | jun |

The **cut-off month** of a file is the *last* month named in the parentheses (e.g. জুলাই-অক্টোবর gives October, fiscal index 4). A period that does not start in July is flagged `non_july_start`: such a file may be non-cumulative and must not be de-cumulated without inspection (ASSUMPTION: all periods start in July).

### 2.3 Inventory code
```python
# untested - run the profiling cells first
# Cell 2.1 - inventory
import re, unicodedata
import pandas as pd, numpy as np

def nfc(s: str) -> str:
    return unicodedata.normalize('NFC', s)

ZW = dict.fromkeys(map(ord, ['\u200b', '\u200c', '\u200d', '\ufeff']), None)
STRIP_CHARS = ' \t\u09cd-\u2013\u2014_.,'          # includes hasanta, hyphens, dashes

BN_STEMS = [(nfc(k), v) for k, v in [
    ('জুলাই', 7), ('জুন', 6), ('আগ', 8), ('সেপ্ট', 9), ('অক্টো', 10), ('নভে', 11),
    ('ডিসে', 12), ('জানু', 1), ('ফেব', 2), ('ফ্রেব', 2), ('মার্চ', 3), ('এপ্রিল', 4), ('মে', 5)]]
EN_STEMS = {'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12, 'jan': 1,
            'feb': 2, 'mar': 3, 'apr': 4, 'may': 5, 'jun': 6}

def fiscal_index(cal_month: int) -> int:           # Jul=1 ... Jun=12
    return (cal_month - 7) % 12 + 1

def month_token(tok: str):
    t = nfc(tok).translate(ZW).strip(STRIP_CHARS)
    if not t:
        return 'EMPTY'
    low = t.lower()
    if low[:3] in EN_STEMS and low[:1].isascii():
        return EN_STEMS[low[:3]]
    for stem, m in BN_STEMS:
        if t.startswith(stem):
            return m
    return None                                     # unmapped, caller logs it

def parse_period(period: str):
    """returns (start_cal_month, end_cal_month, flags list)"""
    flags = []
    toks = re.split(r'\s*[-\u2013\u2014]\s*|\s+to\s+', nfc(period).translate(ZW).strip())
    months = []
    for t in toks:
        m = month_token(t)
        if m == 'EMPTY':
            flags.append('empty_token')
            continue
        if m is None:
            flags.append(f'unmapped_month:{t}')
            continue
        months.append(m)
    if not months:
        return None, None, flags + ['no_month']
    if months[0] != 7:
        flags.append('non_july_start')
    return months[0], months[-1], flags

def sha256_file(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(chunk), b''):
            h.update(b)
    return h.hexdigest()

def parse_name(path: Path):
    name = nfc(path.name)
    stem = nfc(path.stem)
    rec = dict(file=name, rel_path=str(path.relative_to(LOCAL_RAW)), ext=path.suffix.lower(),
               size_bytes=path.stat().st_size, flags=[])
    if rec['ext'] not in ('.xls', '.xlsx'):
        rec['parse_status'] = 'excluded_non_spreadsheet'
        return rec
    m_fy = re.match(r'^(\d{4})-(\d{2})', stem)
    m_long = re.search(r'_(\d{4})-(\d{4})', stem)
    m_per = re.search(r'\(([^)]*)\)', stem)
    m_r = re.search(r'_r(\d+)_(\d+)_', stem)
    problems = []
    if m_fy:
        rec['fy'] = f'{m_fy.group(1)}-{m_fy.group(2)}'
        rec['fy_start'] = int(m_fy.group(1))
        if m_long and (int(m_long.group(1)) != rec['fy_start'] or int(m_long.group(2)) != rec['fy_start'] + 1):
            rec['flags'].append('fy_long_mismatch')
    else:
        problems.append('no_fy')
    if m_per:
        rec['period_raw'] = m_per.group(1)
        sm, em, fl = parse_period(m_per.group(1))
        rec['start_cal_month'], rec['end_cal_month'] = sm, em
        rec['cutoff_month'] = fiscal_index(em) if em else None
        rec['flags'] += fl
        if em is None:
            problems.append('no_period')
    else:
        problems.append('no_period_parentheses')
    if m_r:
        rec['report_id'], rec['part'] = int(m_r.group(1)), int(m_r.group(2))
    else:
        problems.append('no_report_part')
    rec['parse_status'] = 'ok' if not problems else 'ERROR:' + ','.join(problems)
    return rec

recs = [parse_name(p) for p in sorted(LOCAL_RAW.rglob('*')) if p.is_file()]
inv = pd.DataFrame(recs)
inv['sha256'] = [sha256_file(LOCAL_RAW / r) for r in inv.rel_path]
inv['sha12'] = inv.sha256.str[:12]
inv['flags'] = inv['flags'].apply(lambda l: ';'.join(l))
inv.to_parquet(ROOT / 'interim' / 'inventory.parquet', index=False)

print(inv.parse_status.value_counts())
print(inv[inv.parse_status != 'ok'][['file', 'parse_status']].to_string())      # review EVERY non-ok row
assert inv.sha12.is_unique, 'duplicate file content or hash clash - inspect'
bad = inv[(inv.parse_status != 'ok') & (inv.ext.isin(['.xls', '.xlsx']))]
assert len(bad) == 0, f'{len(bad)} spreadsheets with unparsed names: extend parse_name / month stems'
```

### 2.4 Coverage matrix and flags
```python
# untested - run the profiling cells first
# Cell 2.2 - coverage and repeats
sp = inv[inv.ext.isin(['.xls', '.xlsx'])].copy()
cov = sp.pivot_table(index='fy', columns='cutoff_month', values='file', aggfunc='count', fill_value=0)
print('files per (FY, cutoff month); columns are fiscal months 1=Jul ... 12=Jun')
print(cov.to_string())
n_rel = sp.groupby(['fy', 'cutoff_month']).report_id.nunique().unstack(fill_value=0)
n_part = sp.groupby(['fy', 'cutoff_month']).part.nunique().unstack(fill_value=0)
print('distinct report ids per (FY, cutoff)'); print(n_rel.to_string())
print('distinct parts per (FY, cutoff)');       print(n_part.to_string())
print('periods not starting in July:'); print(sp[sp.flags.str.contains('non_july_start')][['file', 'period_raw']].to_string())

# availability table used by de-cumulation (cutoffs that have at least one file)
avail = (sp.dropna(subset=['cutoff_month']).groupby('fy').cutoff_month
           .apply(lambda s: sorted(set(int(x) for x in s))).to_dict())
(ROOT / 'reports' / 'coverage_matrix.csv').write_text(cov.to_csv())
json.dump(avail, open(ROOT / 'interim' / 'availability.json', 'w'))
```
What to read from the output (decision inputs for Section 2.6): which FYs have 12 consecutive cut-offs (monthly de-cumulation possible), which have gaps (FY2022-23 has only 5 files by name), which have a single file (2010-11, 2013-14: possibly a full-year file only), whether one (FY, cut-off) has several report ids (repeated releases) and several parts (split content or duplicates).

### 2.5 Profiling cell: open ONE `.xls` and ONE `.xlsx`
This is the most important cell. It answers the NOT-verified list in 0.2 for one file of each format. Run it for several files (first, last, 2015-16 parts `_01` to `_06`, 2018-19 extra file, 2025-26 extra file) before trusting the parser.
```python
# untested - run the profiling cells first
# Cell 2.3 - profile one workbook of each format
LABEL_RE = re.compile(r'^\s*([A-Za-z]{2}|\d{2}|\d{4}|\d{6}|\d{8})\s*:\s*(.*?)\s*$')

def profile_workbook(path, nrows_preview=8):
    ext = Path(path).suffix.lower()
    engine = 'xlrd' if ext == '.xls' else 'openpyxl'
    xl = pd.ExcelFile(path, engine=engine)
    print('=' * 100); print(path.name, engine); print('sheets:', xl.sheet_names)
    for sh in xl.sheet_names:
        df = xl.parse(sh, header=None, dtype=object)
        print(f'--- sheet {sh!r}: shape {df.shape}')
        print(df.head(nrows_preview).to_string(max_colwidth=40))
    cd = next((s for s in xl.sheet_names if nfc(s).strip().lower() == 'country details'), None)
    if cd is None:
        print('!! no sheet named Country Details - the layout differs; look at the sheet list above'); return
    a = xl.parse(cd, header=None, dtype=object)
    col0 = a.iloc[:, 0].dropna().astype(str).map(lambda s: nfc(s).strip())
    m = col0.map(lambda s: LABEL_RE.match(s))
    lev = m.dropna().map(lambda x: 0 if x.group(1).isalpha() else len(x.group(1)))
    print('rows with a code label by level (0 = country):', lev.value_counts().sort_index().to_dict())
    print('unmatched non-empty labels (first 15):', col0[m.isna()].head(15).tolist())
    print('columns present:', a.shape[1], '| any non-null beyond column B:', bool(a.iloc[:, 2:].notna().any().any()) if a.shape[1] > 2 else False)
    first_country = [x.group(1) for x in m.dropna() if x.group(1).isalpha()][:5]
    print('first country codes:', first_country)

one_xls  = next(LOCAL_RAW / r for r in inv[inv.ext == '.xls'].rel_path)
one_xlsx = next(LOCAL_RAW / r for r in inv[inv.ext == '.xlsx'].rel_path)
profile_workbook(one_xls)
profile_workbook(one_xlsx)
```
Things to check in the printout and record in `reports/profile_notes.md`: (1) sheet names and whether `Country Details` exists in the `.xls`; (2) is the value in column B, and is column C or beyond populated (a quantity column would be a discovery); (3) are country labels two letters; any non-ISO or aggregate-looking labels; (4) any codes of 1, 3, 5, 7 or 10 digits (unmatched list); (5) does `Country Summary` align with `Country Details` totals.

### 2.6 Decision table (fill in after 2.4 and 2.5)
| Observation | Decision |
|---|---|
| Most FYs have cut-offs 1..12 (all 12 present) | Monthly panels for those FYs (Section 4.6). |
| An FY has gaps (e.g. FY2022-23: 5 files) | Months inside a gap are blocks (`span_months > 1`), not months; excluded from monthly training unless `block_spread` is explicitly chosen. |
| An FY has one file only (2010-11, 2013-14) | Look at its `cutoff_month`: if 12, it gives one annual value; else it is a partial cumulative checkpoint. |
| Several report ids for one (FY, cut-off) | Apply the release rule (Section 4.2); keep superseded rows for the revision report. |
| Parts `_01`..`_06` hold *different countries* | Union the parts. |
| Parts hold *the same keys* | They are duplicates: keep one, check values equal. |
| Parts hold *different content* (e.g. different report type) | Decide per part which one is "country-wise goods"; document; do not mix. |
| `.xls` has the same sheet/column layout | One parser for both formats (Section 3). |
| `.xls` layout differs | Write a second reader function with the same 12-column output; keep both under the parser registry. |
| Non-July start or non-cumulative periods | Do not de-cumulate those files; treat as monthly values or exclude (ASSUMPTION: none exist). |
| Quantity column found | Add `quantity` and unit columns to the long table (extension; not assumed). |

---

## 3. Parsing to the long table

### 3.1 Target schema (interim, one Parquet per workbook)
`[fy, cutoff_month, release_id, part, source_file, country_iso2, country_name, hs_level, hs_code, description, value_usd, row_order]`
- `fy` is the short label (`2017-18`); `cutoff_month` 1..12 (July = 1); `release_id` is the number after `_r`; `part` the number after the release id.
- `hs_level` is 2, 4, 6 or 8. **Extension:** `hs_level = 0` marks the **country total row** (`hs_code = ''`), kept because validation and the KPI mart need the published totals.
- `row_order` is the row index in the sheet (lineage and tie-breaking).

### 3.2 State machine
Rows are read top to bottom from `Country Details` (columns A and B only; `dtype=object` so labels stay text). For each row:
1. Normalise the label (NFC, strip). Skip empty cells, `Total` (any case), `Value US$`, `Grand total`. (Row 3 column B holds the pivot-artefact header such as `AE:UNITED ARAB EMIRATES`; it is in column B and is ignored because we only match labels in column A.)
2. Match `^\s*(code)\s*:\s*(description)\s*$` with an **optional space after the colon** (`\s*:\s*`), where `code` is two letters or 2/4/6/8 digits. Anything else with content goes to the `unmatched` list (never dropped silently).
3. Two letters starts a **country block**: remember `(iso2, name)`; emit a level-0 row with the value as country total.
4. Digits set `hs_level = len(code)`; emit a row attached to the current country. A digit row before any country row raises an error (the first-row assumption is violated).
5. Coerce the value to float; non-numeric cells become NaN and are counted.

```python
# untested - run the profiling cells first
# Cell 3.1 - parser
ENGINE = {'.xls': 'xlrd', '.xlsx': 'openpyxl'}
LONG_COLS = ['fy', 'cutoff_month', 'release_id', 'part', 'source_file', 'country_iso2',
             'country_name', 'hs_level', 'hs_code', 'description', 'value_usd', 'row_order']
SKIP_LABELS = {'total', 'value us$', 'grand total'}

def parse_country_details(path: Path, meta: dict):
    xl = pd.ExcelFile(path, engine=ENGINE[path.suffix.lower()])
    sheet = next((s for s in xl.sheet_names if nfc(s).strip().lower() == CFG['parse']['sheet'].lower()), None)
    if sheet is None:
        raise ValueError(f'no {CFG["parse"]["sheet"]} sheet; sheets={xl.sheet_names}')
    raw = xl.parse(sheet, header=None, dtype=object)
    assert raw.shape[1] >= 2, f'expected at least 2 columns, got {raw.shape}'
    labels, vals = raw.iloc[:, 0].tolist(), raw.iloc[:, 1].tolist()

    rows, unmatched, cur = [], [], None
    for i, (a, b) in enumerate(zip(labels, vals)):
        if not isinstance(a, str):
            continue
        s = nfc(a).strip()
        if s == '' or s.lower() in SKIP_LABELS:
            continue
        m = LABEL_RE.match(s)
        if not m:
            unmatched.append((i, s[:80]))
            continue
        code, desc = m.group(1).upper(), m.group(2)
        try:
            v = float(b)
        except (TypeError, ValueError):
            v = np.nan
        if code.isalpha():
            cur = (code, desc)
            rows.append((cur[0], cur[1], 0, '', desc, v, i))
        else:
            if cur is None:
                raise ValueError(f'HS row before any country row at sheet row {i}: {s[:60]}')
            rows.append((cur[0], cur[1], len(code), code, desc, v, i))
    df = pd.DataFrame(rows, columns=['country_iso2', 'country_name', 'hs_level', 'hs_code',
                                     'description', 'value_usd', 'row_order'])
    df.insert(0, 'fy', meta['fy'])
    df.insert(1, 'cutoff_month', np.int8(meta['cutoff_month']))
    df.insert(2, 'release_id', np.int32(meta['report_id']))
    df.insert(3, 'part', np.int8(meta['part']))
    df.insert(4, 'source_file', meta['file'])
    df['hs_level'] = df['hs_level'].astype('int8')
    df['row_order'] = df['row_order'].astype('int32')
    df = df[LONG_COLS]
    info = dict(n_rows=len(df), n_countries=int((df.hs_level == 0).sum()),
                n_unmatched=len(unmatched), unmatched_sample=str(unmatched[:5]),
                n_nonnumeric=int(df.value_usd.isna().sum()), sheet=sheet)
    assert info['n_countries'] > 0, 'no country rows found - layout differs from the inspected .xlsx'
    return df, info
```

### 3.3 Per-file validation
Why: the hierarchy gives free redundancy. In a clean workbook the HS-2 values of a country add up to its total, and the same holds for each deeper level. A failure shows missing lines, suppression, or a parser error. Tolerance: values are rounded to 2 decimals (ASSUMPTION), so the allowed gap is `tol_abs_per_row * (n_children + 1) + tol_rel * |parent|`.

Checks written per file (these rows feed the dashboard **data-quality** page):
- `duplicate_country_blocks`: a country with more than one level-0 row.
- `level_vs_total_L` for L in 2, 4, 6, 8: sum of level-L rows per country against the country total.
- `child_vs_parent_L` for (4,2), (6,4), (8,6): children sum per parent against the parent row (includes orphan children and parents without children).
- `nonnumeric_values`, `unmatched_labels`.
```python
# untested - run the profiling cells first
# Cell 3.2 - validation
PARENT_OF = {4: 2, 6: 4, 8: 6}

def _status(n_fail, n_checked):
    if n_fail == 0:
        return 'ok'
    return 'warn' if n_fail / max(n_checked, 1) <= CFG['parse']['warn_share'] else 'fail'

def validate_parsed(df: pd.DataFrame, info: dict) -> pd.DataFrame:
    ta, tr = CFG['parse']['tol_abs_per_row'], CFG['parse']['tol_rel']
    out = []
    def add(check, level, n_checked, n_fail, max_abs, gap_sum=np.nan):
        out.append(dict(check=check, level=level, n_checked=int(n_checked), n_fail=int(n_fail),
                        max_abs_diff=float(max_abs) if pd.notna(max_abs) else np.nan,
                        sum_abs_gap=float(gap_sum) if pd.notna(gap_sum) else np.nan,
                        status=_status(n_fail, n_checked)))
    tot = df[df.hs_level == 0].groupby('country_iso2').value_usd.agg(total='sum', n_blocks='count')
    add('duplicate_country_blocks', 0, len(tot), (tot.n_blocks > 1).sum(), np.nan)
    for L in (2, 4, 6, 8):
        g = df[df.hs_level == L].groupby('country_iso2').value_usd.agg(s='sum', n='count')
        j = tot.join(g, how='left').fillna({'s': 0.0, 'n': 0})
        gap = (j.s - j.total).abs()
        tol = ta * (j.n + 1) + tr * j.total.abs()
        add(f'level_vs_total_{L}', L, len(j), (gap > tol).sum(), gap.max(), gap.sum())
    for L, P in PARENT_OF.items():
        ch = df[df.hs_level == L].assign(pk=lambda d: d.hs_code.str[:P])
        cs = ch.groupby(['country_iso2', 'pk']).value_usd.agg(s='sum', n='count')
        par = (df[df.hs_level == P].rename(columns={'hs_code': 'pk'})
                 .groupby(['country_iso2', 'pk']).value_usd.sum().rename('par'))
        j = cs.join(par, how='outer')
        orphan = j.par.isna() & j.s.notna()
        j = j.fillna({'s': 0.0, 'n': 0, 'par': 0.0})
        gap = (j.s - j.par).abs()
        tol = ta * (j.n + 1) + tr * j.par.abs()
        add(f'child_vs_parent_{L}', L, len(j), ((gap > tol) | orphan).sum(), gap.max(), gap.sum())
    add('nonnumeric_values', -1, len(df), info['n_nonnumeric'], np.nan)
    add('unmatched_labels', -1, len(df), info['n_unmatched'], np.nan)
    rep = pd.DataFrame(out)
    rep.insert(0, 'source_file', df.source_file.iloc[0])
    return rep
```

### 3.4 Run loop with checkpointing and failure report
```python
# untested - run the profiling cells first
# Cell 3.3 - parse every workbook (resumable)
import traceback, time
PARSED = ROOT / 'interim' / 'parsed'
VALID = ROOT / 'interim' / 'validation'
LOGD = ROOT / 'interim' / 'parse_log'
LOGD.mkdir(exist_ok=True)

def run_parse(inv, force=False):
    todo = inv[inv.ext.isin(['.xls', '.xlsx']) & (inv.parse_status == 'ok')]
    for r in todo.itertuples():
        out = PARSED / f'{r.sha12}.parquet'
        if out.exists() and not force:
            continue
        t0 = time.time()
        meta = dict(fy=r.fy, cutoff_month=int(r.cutoff_month), report_id=int(r.report_id),
                    part=int(r.part), file=r.file)
        try:
            df, info = parse_country_details(LOCAL_RAW / r.rel_path, meta)
            rep = validate_parsed(df, info)
            df.to_parquet(out, index=False, compression='zstd')
            rep.to_parquet(VALID / f'{r.sha12}.parquet', index=False)
            pd.DataFrame([dict(source_file=r.file, sha12=r.sha12, ok=True, secs=round(time.time() - t0, 1),
                               **info, error='')]).to_parquet(LOGD / f'{r.sha12}.parquet', index=False)
        except Exception as e:                              # never abort the whole run
            pd.DataFrame([dict(source_file=r.file, sha12=r.sha12, ok=False, secs=round(time.time() - t0, 1),
                               error=f'{type(e).__name__}: {e}'[:300])]).to_parquet(LOGD / f'{r.sha12}.parquet', index=False)
            print('FAILED', r.file, e)

run_parse(inv)
log = pd.concat([pd.read_parquet(p) for p in LOGD.glob('*.parquet')], ignore_index=True)
vrep = pd.concat([pd.read_parquet(p) for p in VALID.glob('*.parquet')], ignore_index=True)
log.to_csv(ROOT / 'reports' / 'parse_log.csv', index=False)
vrep.to_parquet(ROOT / 'interim' / 'validation_report.parquet', index=False)
print('parsed ok:', int(log.ok.sum()), ' failed:', int((~log.ok).sum()), ' of', len(log))
print(log[~log.ok][['source_file', 'error']].to_string())
print(vrep.groupby(['check', 'status']).size().unstack(fill_value=0).to_string())
```
Reading guide: (i) any `ok=False` file gets a layout-specific reader or is documented as unparseable; (ii) `level_vs_total_8` failing in many files means 8-digit lines are not complete (rounding or suppressed lines); (iii) `child_vs_parent_*` failing for HS-6 or HS-8 but not HS-2 means deeper levels are partial, so the modelling levels are limited to HS-2/4 for those years; (iv) the failure table is the seed of the dashboard data-quality mart (Section 7.7). Optional cross-check: the `8 Digit` sheet holds unrounded values; comparing its sums with `Country Details` quantifies the rounding assumption, but it is not part of the default path.

---

## 4. Cleaning (what, why, code, check)

Cleaning works **FY by FY** on the cumulative long table (never loading everything at once), reading from the interim Parquet files with `pyarrow.dataset`. Output: `interim/clean/fy=<FY>.parquet`, still *cumulative*, with explicit flags.
```python
# untested - run the profiling cells first
# Cell 4.0 - dataset handle
import pyarrow.dataset as pads
dset = pads.dataset(str(PARSED), format='parquet')
FYS = sorted(inv[inv.ext.isin(['.xls', '.xlsx'])].fy.dropna().unique())
def load_fy(fy):
    return dset.to_table(filter=pads.field('fy') == fy).to_pandas()
```

### 4.1 Non-data rows (what / why)
Already removed in the parser: `Total`, `Value US$`, empty cells, header strings. Remaining rule here: drop rows whose `hs_code` is not 2/4/6/8 digits (should be none), drop rows with NaN value (cannot be repaired), and drop exact duplicates. Each removal is **counted and stored** in `reports/cleaning_counts.csv`.

### 4.2 Repeated releases and parts (what / why / rule)
Several files can describe one (FY, cut-off): different **parts** of one report, or **repeated releases** with different report ids. Keys: `(fy, cutoff_month, country_iso2, hs_level, hs_code)`.
- **Rule (ASSUMPTION - confirm with Section 2.4 output and by asking EPB if possible):** within one (FY, cut-off), the **highest `release_id` wins as a whole release** (no mixing rows from different vintages). All parts of the winning release are unioned. Superseded rows go to `interim/superseded/` for the revision report.
- Within the winning release, identical keys with equal values are de-duplicated; identical keys with different values are kept once (last part) and flagged `part_conflict`.
- Alternatives if the profiling contradicts the assumption: `first_release_wins` (original vintage, useful for real-time evaluation) or `keep_all_vintages` (store `release_id` as a vintage column; needed for revision analysis). The config key `cleaning.release_rule` switches between them.
```python
# untested - run the profiling cells first
# Cell 4.1 - resolve releases and parts
KEY = ['cutoff_month', 'country_iso2', 'hs_level', 'hs_code']
(ROOT / 'interim' / 'superseded').mkdir(exist_ok=True)

def resolve_releases(df: pd.DataFrame, rule: str):
    kept, sup = [], []
    for cut, g in df.groupby('cutoff_month'):
        rids = np.sort(g.release_id.unique())
        if len(rids) > 1 and rule != 'keep_all_vintages':
            win = rids[-1] if rule == 'latest_release_wins' else rids[0]
            sup.append(g[g.release_id != win]); g = g[g.release_id == win]
        kept.append(g)
    d = pd.concat(kept, ignore_index=True)
    mx = d.groupby(KEY).value_usd.transform('max'); mn = d.groupby(KEY).value_usd.transform('min')
    d['part_conflict'] = ((mx - mn).abs() > 1e-9) & d.duplicated(KEY, keep=False)
    n_dup = int(d.duplicated(KEY).sum())
    d = d.sort_values(['part', 'row_order']).drop_duplicates(KEY, keep='last')
    sup = pd.concat(sup, ignore_index=True) if sup else df.iloc[0:0]
    return d, sup, n_dup

def revision_summary(latest: pd.DataFrame, sup: pd.DataFrame) -> pd.DataFrame:
    """size of revisions between superseded and winning release (levels 0 and 2 only, to keep it light)"""
    if sup.empty:
        return pd.DataFrame()
    cols = KEY + ['value_usd']
    a = latest[latest.hs_level.isin([0, 2])][cols].rename(columns={'value_usd': 'v_new'})
    b = sup[sup.hs_level.isin([0, 2])][cols + ['release_id']].rename(columns={'value_usd': 'v_old'})
    j = b.merge(a, on=KEY, how='inner')
    j['abs_rel_diff'] = ((j.v_new - j.v_old).abs() / j.v_old.abs().replace(0, np.nan))
    return (j.groupby(['cutoff_month', 'hs_level'])
              .agg(n=('abs_rel_diff', 'size'), n_changed=('abs_rel_diff', lambda s: int((s > 0).sum())),
                   median_abs_rel=('abs_rel_diff', 'median'), p95_abs_rel=('abs_rel_diff', lambda s: s.quantile(.95)),
                   max_abs_rel=('abs_rel_diff', 'max')).reset_index())
```
Check: after resolution, `df.duplicated(KEY).sum() == 0` and the number of distinct `cutoff_month` per FY equals the coverage matrix row.

### 4.3 Negatives, zeros and missing values: delete, fill, keep
| Situation | Action | Why |
|---|---|---|
| Cell not numeric / NaN value on a code row | **DELETE the row**, count it | No value to model; guessing would invent data. |
| Row with a malformed code (not 2/4/6/8 digits) | **DELETE**, list in report | Level unknown. |
| `Total` / header rows | **DELETE** (done in parser) | Not data. |
| Exact duplicate rows | **DELETE** (keep one) | Double counting. |
| Rows of a country flagged as an aggregate (after manual review, 4.4) | **DELETE from the bottom level** (keep in a side table) | Would double count against its members. |
| Cumulative value `< 0` | **KEEP, flag `neg_cum`** | A negative cumulative export is suspicious (returns or adjustments); never clip. |
| Cumulative value `== 0` | **KEEP** (real zero is information) | Distinguishes zero from missing. |
| Series absent in releases *before its first appearance* in an FY | **FILL cumulative with 0**, flag `is_filled_zero` | Cumulative sums start at 0 at 1 July; absence before the first line is consistent with 0 (ASSUMPTION: only non-zero lines are listed; test: children sum equals parent in 3.3). |
| Series absent *after its first appearance* in the same FY | **Do NOT fill; value = NaN, flag `gap`** | Cumulative values cannot fall; a disappearing line means suppression or revision, not zero. |
| Series absent for a whole month that is *resolved* (release for cut-off m and m-1 both exist) and the series exists (born) | **FILL monthly value with 0**, flag `zero_filled` | Same non-zero-lines assumption; applied only when the month is resolved (4.6). |
| Month inside a release gap | **Leave missing** (`span_months > 1` block) | Cannot be split without a rule. |
| Any case | **No forward fill of values, no interpolation** | Would fabricate smooth export histories. Forward fill is allowed only for static labels (latest description, country name) and for external covariates with a staleness limit (6.1). |

The test of the zero-fill assumption is automatic: if `level_vs_total_L` and `child_vs_parent_L` pass for most files (3.3), absent lines carry zero; if they fail widely, the zero-fill rows must be re-flagged `uncertain_zero` and models should drop them (config switch).

### 4.4 Countries: ISO harmonisation and aggregates
Why: the model panel needs one stable key per destination; aggregates such as "other countries" or regional totals would double count.
- Extract all `(country_iso2, country_name)` pairs across the clean data; count the names per code and the codes per name (renamed or merged territories).
- Validate codes with `pycountry`. Some codes (for example `XK` for Kosovo) are user-assigned and not in ISO lists, so "invalid" means "needs a manual decision", not "delete".
- Flag aggregate candidates by name pattern (total, other, unspecified, world, region words, EU).
- Write `interim/country_review.csv`; the analyst edits `configs/country_map.csv` (columns `iso2_raw, iso2_clean, name_clean, is_aggregate, region, income_group, note`). `region` and `income_group` come from an external reference (for example the World Bank country classification; **EXTERNAL / UNVERIFIED**, cite the file and date used).
```python
# untested - run the profiling cells first
# Cell 4.2 - country review
import pycountry
pairs = []
for fy in FYS:
    d = load_fy(fy)
    pairs.append(d[d.hs_level == 0].groupby(['country_iso2', 'country_name']).size().rename('n').reset_index())
pairs = pd.concat(pairs).groupby(['country_iso2', 'country_name']).n.sum().reset_index()
valid = {c.alpha_2 for c in pycountry.countries}
AGG_RE = re.compile(r'total|other|unspecif|world|region|union|asia|europe|africa|america|oceania|not\s+specified', re.I)
rev = pairs.assign(iso_valid=pairs.country_iso2.isin(valid),
                   agg_name_hint=pairs.country_name.str.contains(AGG_RE))
rev['n_names_for_code'] = rev.groupby('country_iso2').country_name.transform('nunique')
rev['n_codes_for_name'] = rev.groupby('country_name').country_iso2.transform('nunique')
rev.to_csv(ROOT / 'interim' / 'country_review.csv', index=False)
print('distinct codes:', rev.country_iso2.nunique(), '| invalid ISO:', int((~rev.iso_valid).sum()),
      '| aggregate hints:', int(rev.agg_name_hint.sum()))
print(rev[(~rev.iso_valid) | rev.agg_name_hint | (rev.n_names_for_code > 1) | (rev.n_codes_for_name > 1)].to_string())

def load_country_map():
    p = ROOT / 'configs' / 'country_map.csv'
    if not p.exists():                      # first run: identity map seeded from the review file
        m = (rev.drop_duplicates('country_iso2')[['country_iso2', 'country_name', 'agg_name_hint']]
               .rename(columns={'country_iso2': 'iso2_raw', 'country_name': 'name_clean', 'agg_name_hint': 'is_aggregate'}))
        m['iso2_clean'] = m.iso2_raw; m['region'] = ''; m['income_group'] = ''; m['note'] = 'auto-seeded: REVIEW'
        m[['iso2_raw', 'iso2_clean', 'name_clean', 'is_aggregate', 'region', 'income_group', 'note']].to_csv(p, index=False)
    return pd.read_csv(p, keep_default_na=False).assign(is_aggregate=lambda d: d.is_aggregate.astype(str).str.lower().isin(['true', '1', 'yes']))
```
Manual step (cannot be automated): open `country_map.csv`, set `is_aggregate`, fix codes and fill region/income. Re-run the cleaning loop afterwards. Check: no `iso2_clean` is empty; every `is_aggregate=True` row is understood.

### 4.5 HS hygiene and HS-6 concordance
Hygiene: codes stay **strings** (leading zeros), chapter in 01..97 (flag others `hs_chapter_odd`), level equals code length, a code's description may differ across years (keep the latest, store all in `dim_hs`).

Concordance: the HS edition per year is **ASSUMPTION** (the earlier profiling suggests HS2012, HS2017 and HS2022 may all occur, and Bangladesh's national eight-digit lines are national extensions). Product histories break where codes are split, merged or renumbered. Plan:
1. **EXTERNAL / UNVERIFIED:** download the official HS correspondence tables (for example from the UN Statistics Division) for the editions that occur, one CSV per transition, and save under `external/hs_concordance/`; cite source and date.
2. Build connected components over 6-digit codes; each component gets a stable group id; a component with a split or merge (any code with more than one counterpart) is `concordance_ambiguous`.
3. `use_concordance: false` by default: first run all panels on raw codes and report, per FY, how many codes appear or disappear at edition boundaries (the break signature). Switch to grouped codes only after reviewing that report.
4. HS-8 is **not** harmonised (national lines can change independently); it is used only for the explorer's current-year detail.
```python
# untested - run the profiling cells first
# Cell 4.3 - concordance groups (needs external/hs_concordance/*.csv with columns from_code,to_code)
import glob
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

def build_hs6_groups(conc_dir=ROOT / 'external' / 'hs_concordance'):
    files = glob.glob(str(conc_dir / '*.csv'))
    if not files:
        print('no concordance files: concordance stays OFF (EXTERNAL data missing)'); return None
    e = pd.concat([pd.read_csv(f, dtype=str)[['from_code', 'to_code']] for f in files]).dropna().drop_duplicates()
    codes = pd.Index(pd.unique(pd.concat([e.from_code, e.to_code])))
    ix = {c: i for i, c in enumerate(codes)}
    a = e.from_code.map(ix).to_numpy(); b = e.to_code.map(ix).to_numpy()
    n_comp, lab = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(len(codes),) * 2), directed=False)
    g = pd.DataFrame({'hs6': codes, 'comp': lab})
    g['hs6_group'] = g.groupby('comp').hs6.transform('min')
    out_deg = e.groupby('from_code').to_code.nunique(); in_deg = e.groupby('to_code').from_code.nunique()
    odd = set(out_deg[out_deg > 1].index) | set(in_deg[in_deg > 1].index)
    g['node_split_merge'] = g.hs6.isin(odd)
    g['concordance_ambiguous'] = g.groupby('comp').node_split_merge.transform('any')
    return g[['hs6', 'hs6_group', 'concordance_ambiguous']]
```

### 4.6 De-cumulation to monthly values
Why: the files are cumulative from 1 July, so a monthly value is the difference of consecutive cumulative values. For a series with cumulative `C(m)` at available cut-offs `m_1 < m_2 < ...` and `C(0) = 0`:

`value_period(m_k) = C(m_k) - C(m_{k-1})`, and `span_months(m_k) = m_k - m_{k-1}` (with `m_0 = 0`).

- If `span_months == 1`, `value_period` is a **true month** (the value for that fiscal month).
- If `span_months > 1` (a missing release), `value_period` is a **block** covering several months. It is stored with its span and **not** split into months. An explicit option `block_spread` (equal split, flagged `spread`) exists only for sensitivity runs.
- **Negative differences** (a later cumulative value is smaller): flagged `revision_negative` when below `-neg_tol`; kept in a separate flag column, never clipped. Hypothetical example: C(Aug)=100, C(Sep)=160, C(Oct)=150 gives v(Sep)=60 and v(Oct)=-10, flagged.
- **Leading absence** is cumulative 0 (rule in 4.3); a **gap** after the first appearance gives NaN for that month and the next (a difference with a missing end).
- **Unrecoverable months:** a month is "resolved" only if its cut-off and the previous cut-off both exist (or it is July). The `resolved_months` table records this per (FY, fiscal month) and is what the panel builder uses to decide where zero-fill is allowed.
- The cumulative value is always kept (`value_cum`) because the nowcast uses it directly.
```python
# untested - run the profiling cells first
# Cell 4.4 - de-cumulation (generic over series)
def decumulate(cum: pd.DataFrame, avail: dict, neg_tol: float) -> pd.DataFrame:
    """cum columns: series_id, fy, cutoff_month, value_cum (one row per key, asserted)."""
    outs = []
    for fy, g in cum.groupby('fy', sort=True):
        cuts = sorted(avail[fy])
        assert not g.duplicated(['series_id', 'cutoff_month']).any(), f'duplicate keys in {fy}'
        w = g.set_index(['series_id', 'cutoff_month']).value_cum.unstack().reindex(columns=cuts)
        seen = w.notna().cummax(axis=1)
        filled = w.mask(~seen, 0.0)                         # leading absence = 0 (cumulative)
        prev = filled.shift(1, axis=1); prev.iloc[:, 0] = 0.0
        per = filled - prev                                 # NaN where either end is a gap
        lead = (~seen)
        span = pd.Series(np.diff([0] + cuts), index=cuts)
        def tidy(frame, name):
            t = frame.reset_index().melt(id_vars='series_id', var_name='cutoff_month', value_name=name)
            t['cutoff_month'] = t.cutoff_month.astype('int8'); return t
        o = tidy(filled, 'value_cum').merge(tidy(per, 'value_period'), on=['series_id', 'cutoff_month'])
        o = o.merge(tidy(lead.astype(float), 'lead_zero'), on=['series_id', 'cutoff_month'])
        o['fy'] = fy
        o['span_months'] = o.cutoff_month.map(span).astype('int8')
        o['is_filled_zero'] = o.lead_zero.astype(bool); o = o.drop(columns='lead_zero')
        o['gap'] = o.value_cum.isna()
        o['revision_negative'] = o.value_period < -neg_tol
        outs.append(o)
    res = pd.concat(outs, ignore_index=True)
    res['fy_start'] = res.fy.str[:4].astype(int)
    res['fiscal_month'] = res.cutoff_month                     # month index of the period END
    res['ds'] = month_start(res.fy_start, res.fiscal_month)    # calendar month of the cut-off
    return res

def month_start(fy_start, fiscal_month):
    cal = (fiscal_month + 5) % 12 + 1                          # 1->7(Jul) ... 7->1(Jan) ... 12->6(Jun)
    year = fy_start + (cal <= 6).astype(int) if hasattr(cal, 'astype') else fy_start + int(cal <= 6)
    return pd.to_datetime(dict(year=year, month=cal, day=1))

# unit test of the arithmetic on the hypothetical example (must pass before use)
_t = pd.DataFrame({'series_id': 'x', 'fy': '2099-00', 'cutoff_month': [2, 3, 4], 'value_cum': [100., 160., 150.]})
_r = decumulate(_t, {'2099-00': [1, 2, 3, 4]}, 1.0).sort_values('cutoff_month')
print(_r[['cutoff_month', 'value_cum', 'value_period', 'span_months', 'revision_negative']])
# expected: cutoff 1 (July) filled 0 -> value_period 0 ; Aug 100 ; Sep 60 ; Oct -10 flagged
assert _r.value_period.tolist() == [0.0, 100.0, 60.0, -10.0] and bool(_r.revision_negative.iloc[-1])
```

### 4.7 Fiscal year (July to June) and calendar mapping
`fy` `2017-18` runs July 2017 to June 2018. Fiscal month `m` maps to calendar month `((m + 5) mod 12) + 1` and to calendar year `fy_start` for months 1..6 and `fy_start + 1` for months 7..12 (see `month_start`). The panel column `ds` is the **first day of the calendar month**; `fy`, `fy_start` and `fiscal_month` are kept for seasonality and annual aggregation. Check: `month_start(2017, 1)` is 2017-07-01 and `month_start(2017, 12)` is 2018-06-01.

### 4.8 Outlier policy: flag, do not drop
- **Event flags** from config dates (`covid`, `disruption_2024`): boolean columns `ev_covid`, `ev_disruption_2024` (dates are ASSUMPTION).
- **Robust flag** `outlier_mad`: on `log1p(max(y,0))` of each monthly series, `|x - rolling median| / (1.4826 * rolling MAD) > mad_thr`, with the **trailing** window (so the flag is usable as a feature without leakage); a centred version is allowed only for display.
- Nothing is removed. Models train on unmasked data with event dummies; a sensitivity run masks flagged months (implementation_plan.md Step 3.8). The dashboard offers the mask toggle.
```python
# untested - run the profiling cells first
# Cell 4.5 - outlier and event flags on a wide monthly frame (index ds, columns series_id)
def mad_flags(Y: pd.DataFrame, window: int, thr: float) -> pd.DataFrame:
    L = np.log1p(Y.clip(lower=0))
    med = L.rolling(window, min_periods=window // 2).median()
    mad = (L - med).abs().rolling(window, min_periods=window // 2).median()
    z = (L - med).abs() / (1.4826 * mad.replace(0, np.nan))
    return (z > thr).fillna(False)

def event_flags(index: pd.DatetimeIndex) -> pd.DataFrame:
    f = pd.DataFrame(index=index)
    for k, (a, b) in CFG['events'].items():
        f['ev_' + k] = (index >= pd.Timestamp(a)) & (index <= pd.Timestamp(b))
    return f
```

### 4.9 Cleaning loop (writes `interim/clean/fy=<FY>.parquet`)
```python
# untested - run the profiling cells first
# Cell 4.6 - clean each FY (cumulative long table with flags)
cmap = load_country_map()
CTRY = cmap.set_index('iso2_raw')
rev_all, counts = [], []
for fy in FYS:
    out = ROOT / 'interim' / 'clean' / f'fy={fy}.parquet'
    d = load_fy(fy)
    if d.empty:
        continue
    d, sup, n_dup = resolve_releases(d, CFG['cleaning']['release_rule'])
    if len(sup):
        sup.to_parquet(ROOT / 'interim' / 'superseded' / f'fy={fy}.parquet', index=False)
        rs = revision_summary(d, sup)
        if len(rs): rev_all.append(rs.assign(fy=fy))
    n0 = len(d)
    d = d[d.hs_level.isin([0, 2, 4, 6, 8])]
    d = d[d.value_usd.notna()]
    n_nan = n0 - len(d)
    d = d.assign(iso2_raw=d.country_iso2)
    d['country_iso2'] = d.iso2_raw.map(CTRY.iso2_clean).fillna(d.iso2_raw)
    d['is_aggregate'] = d.iso2_raw.map(CTRY.is_aggregate).fillna(False).astype(bool)
    d['neg_cum'] = d.value_usd < 0
    d['hs_chapter_odd'] = (d.hs_level > 0) & ~d.hs_code.str[:2].between('01', '97')
    if CFG['cleaning']['exclude_aggregates']:
        d.loc[d.is_aggregate].to_parquet(ROOT / 'interim' / f'aggregates_fy={fy}.parquet', index=False)
        d = d[~d.is_aggregate]
    d = d.rename(columns={'value_usd': 'value_cum'})
    d['fy_start'] = int(fy[:4])
    d.to_parquet(out, index=False, compression='zstd')
    counts.append(dict(fy=fy, rows_in=n0, rows_out=len(d), dropped_nan_value=n_nan, key_duplicates=n_dup,
                       superseded_rows=len(sup), neg_cum=int(d.neg_cum.sum()), part_conflict=int(d.part_conflict.sum())))
pd.DataFrame(counts).to_csv(ROOT / 'reports' / 'cleaning_counts.csv', index=False)
if rev_all:
    pd.concat(rev_all).to_parquet(ROOT / 'interim' / 'revision_summary.parquet', index=False)
print(pd.DataFrame(counts).to_string())
```

---

## 5. Organising the data

### 5.1 Hierarchy tables
- `dim_country`: `iso2, name, region, income_group, is_aggregate, first_fy, last_fy` (from `country_map.csv` and the clean data).
- `dim_hs`: `hs_code, hs_level, parent_code, description_latest, first_fy, last_fy, n_fy, concordance_ambiguous`. Parent rule: `parent = hs_code[:-2]` for levels 4, 6, 8; chapters (level 2) have the root `ALL` as parent. Parent-child maps for HS-2/4/6/8 are therefore one table with a `parent_code` column.
```python
# untested - run the profiling cells first
# Cell 5.1 - dimension tables
rows = []
for fy in FYS:
    p = ROOT / 'interim' / 'clean' / f'fy={fy}.parquet'
    if p.exists():
        d = pd.read_parquet(p, columns=['fy', 'hs_level', 'hs_code', 'description', 'country_iso2', 'country_name'])
        rows.append(d)
allc = pd.concat(rows, ignore_index=True)
hs = allc[allc.hs_level > 0]
dim_hs = (hs.sort_values('fy').groupby(['hs_code', 'hs_level'])
            .agg(description_latest=('description', 'last'), first_fy=('fy', 'min'), last_fy=('fy', 'max'),
                 n_fy=('fy', 'nunique')).reset_index())
dim_hs['parent_code'] = np.where(dim_hs.hs_level == 2, 'ALL', dim_hs.hs_code.str[:-2])
g6 = build_hs6_groups()
if g6 is not None:
    dim_hs = dim_hs.merge(g6.rename(columns={'hs6': 'hs_code'}), on='hs_code', how='left')
else:
    dim_hs['hs6_group'] = None; dim_hs['concordance_ambiguous'] = pd.NA
dim_hs.to_parquet(ROOT / 'processed' / 'hierarchy' / 'dim_hs.parquet', index=False)
cm = load_country_map()
dim_country = (allc[allc.hs_level == 0].sort_values('fy').groupby('country_iso2')
                 .agg(country_name_raw=('country_name', 'last'), first_fy=('fy', 'min'), last_fy=('fy', 'max')).reset_index()
                 .merge(cm[['iso2_clean', 'name_clean', 'region', 'income_group', 'is_aggregate']]
                        .drop_duplicates('iso2_clean').rename(columns={'iso2_clean': 'country_iso2'}), on='country_iso2', how='left'))
dim_country.to_parquet(ROOT / 'processed' / 'hierarchy' / 'dim_country.parquet', index=False)
print(dim_hs.hs_level.value_counts().sort_index().to_dict(), '| countries:', len(dim_country))
orph = dim_hs[(dim_hs.hs_level > 2) & ~dim_hs.parent_code.isin(dim_hs.hs_code)]
print('HS codes whose parent code never appears:', len(orph))       # expect 0; otherwise hierarchy has holes
```

### 5.2 Panels at several aggregation levels (cumulative first, then de-cumulate)
Aggregation is done on the **cumulative** values, FY by FY, from the rows the files already publish (the country total for `total` and `country`; HS-2/4/6 rows for product levels; the same rows by country for cross-cuts). Then each aggregate cumulative series is de-cumulated. Sums use `min_count=1` so an all-missing group stays missing.

| Panel | Rows used | `series_id` form |
|---|---|---|
| `total` | level 0, summed over countries | `T` |
| `country` | level 0 | `C|US` |
| `hs2`, `hs4`, `hs6` | level 2/4/6 summed over countries | `H2|61`, `H4|6109`, `H6|610910` |
| `country_hs2`, `country_hs4` | level 2/4 by country | `CH2|US|61`, `CH4|US|6109` |
| `country_hs6` (optional, large) | level 6 by country | `CH6|US|610910` |
| HS-8 | explorer only (current/latest FY), not a modelling panel | |

```python
# untested - run the profiling cells first
# Cell 5.2 - cumulative aggregation per FY and panel
PANELS = {'total': (0, []), 'country': (0, ['country_iso2']), 'hs2': (2, ['hs_code']), 'hs4': (4, ['hs_code']),
          'hs6': (6, ['hs_code']), 'country_hs2': (2, ['country_iso2', 'hs_code']),
          'country_hs4': (4, ['country_iso2', 'hs_code'])}
PREF = {'total': 'T', 'country': 'C', 'hs2': 'H2', 'hs4': 'H4', 'hs6': 'H6', 'country_hs2': 'CH2', 'country_hs4': 'CH4'}

def sid(df, panel):
    if panel == 'total':
        return pd.Series('T', index=df.index)
    cols = PANELS[panel][1]
    s = PREF[panel] + '|' + df[cols[0]].astype(str)
    for c in cols[1:]:
        s = s + '|' + df[c].astype(str)
    return s

for panel in CFG['panel']['levels']:
    L, by = PANELS[panel]
    (ROOT / 'processed' / 'cum' / panel).mkdir(parents=True, exist_ok=True)
    for fy in FYS:
        src = ROOT / 'interim' / 'clean' / f'fy={fy}.parquet'
        out = ROOT / 'processed' / 'cum' / panel / f'fy={fy}.parquet'
        if out.exists() or not src.exists():
            continue
        d = pd.read_parquet(src, columns=['fy', 'fy_start', 'cutoff_month', 'country_iso2', 'hs_level', 'hs_code', 'value_cum'])
        d = d[d.hs_level == L]
        g = (d.groupby(['fy', 'fy_start', 'cutoff_month'] + by, as_index=False, observed=True)
               .value_cum.sum(min_count=1))
        g['series_id'] = sid(g, panel)
        g[['series_id', 'fy', 'fy_start', 'cutoff_month', 'value_cum']].to_parquet(out, index=False)
print('cumulative panels written')
```
```python
# untested - run the profiling cells first
# Cell 5.3 - monthly panel with birth rule, zero-fill rule, flags
def resolved_table(avail):
    rows = []
    for fy, cuts in avail.items():
        cs = set(cuts)
        for m in range(1, 13):
            rows.append(dict(fy=fy, fiscal_month=m, resolved=(m in cs) and (m == 1 or (m - 1) in cs)))
    return pd.DataFrame(rows)

def build_monthly(panel):
    cum = pd.concat([pd.read_parquet(p) for p in sorted((ROOT / 'processed' / 'cum' / panel).glob('fy=*.parquet'))], ignore_index=True)
    dec = decumulate(cum[['series_id', 'fy', 'cutoff_month', 'value_cum']], avail, CFG['cleaning']['neg_tol'])
    res = resolved_table(avail)
    # grid: every series from its birth FY to the last FY with data; months of FYs without any release stay absent
    birth = dec.groupby('series_id').fy_start.min().rename('birth_fy')
    fy_list = sorted(avail.keys())
    grid = pd.MultiIndex.from_product([dec.series_id.unique(), fy_list, range(1, 13)],
                                      names=['series_id', 'fy', 'fiscal_month']).to_frame(index=False)
    grid['fy_start'] = grid.fy.str[:4].astype(int)
    grid = grid.merge(birth, on='series_id'); grid = grid[grid.fy_start >= grid.birth_fy]
    m = grid.merge(dec.rename(columns={'cutoff_month': 'fiscal_month'})
                      .drop(columns=['fy_start', 'ds'], errors='ignore'),
                   on=['series_id', 'fy', 'fiscal_month'], how='left', indicator=True)
    m = m.merge(res, on=['fy', 'fiscal_month'], how='left')
    absent = (m._merge == 'left_only')
    z = absent & m.resolved.fillna(False)                    # resolved month, series born, no row -> 0
    m.loc[z, ['value_period', 'span_months']] = [0.0, 1]
    m['zero_filled'] = z
    m['span_months'] = m.span_months.fillna(0).astype('int8')   # 0 = month not covered by any release
    m['is_month'] = (m.span_months == 1)
    m['y'] = np.where(m.is_month, m.value_period, np.nan)    # monthly value only when truly a month
    m['ds'] = month_start(m.fy_start, m.fiscal_month)
    m['data_version'] = None
    keep = ['series_id', 'ds', 'fy', 'fy_start', 'fiscal_month', 'y', 'value_period', 'value_cum', 'span_months',
            'is_month', 'is_filled_zero', 'zero_filled', 'gap', 'revision_negative']
    m = m[keep].sort_values(['series_id', 'ds'])
    for c in ['is_filled_zero', 'zero_filled', 'gap', 'revision_negative']:
        m[c] = m[c].fillna(False).astype(bool)
    return m

for panel in CFG['panel']['levels']:
    out = ROOT / 'processed' / 'monthly' / f'{panel}.parquet'
    if out.exists():
        continue
    mp = build_monthly(panel)
    mp.to_parquet(out, index=False, compression='zstd')
    print(panel, mp.shape, '| series:', mp.series_id.nunique(), '| share month-resolved:', round(float(mp.is_month.mean()), 3),
          '| negatives:', int(mp.revision_negative.sum()))
```
Note on size: `country_hs4` can have many series; if the grid exceeds RAM, process by series blocks (hash of `series_id` modulo k) and write partitioned files. The monthly column `y` is NaN for blocks, so models never mistake a multi-month block for a month. `value_period` keeps the block value for annual or nowcast use. **The decision on monthly versus annual modelling comes from `is_month` coverage per FY (Section 2.6).**

### 5.3 Annual panel and the summing-matrix idea
Annual value of a series for FY `f` is `value_cum` at cut-off 12 (Jul-Jun), available only for **complete** FYs; the current partial FY has `complete_fy = False`.
```python
# untested - run the profiling cells first
# Cell 5.4 - annual panels
for panel in CFG['panel']['levels']:
    mp = pd.read_parquet(ROOT / 'processed' / 'monthly' / f'{panel}.parquet', columns=['series_id', 'fy', 'fy_start', 'fiscal_month', 'value_cum', 'gap'])
    a = mp[(mp.fiscal_month == 12)].rename(columns={'value_cum': 'annual_value'})[['series_id', 'fy', 'fy_start', 'annual_value', 'gap']]
    full = {fy for fy, c in avail.items() if 12 in c}
    a['complete_fy'] = a.fy.isin(full) & ~a.gap
    a.loc[~a.complete_fy, 'annual_value'] = np.nan
    a.drop(columns='gap').to_parquet(ROOT / 'processed' / 'annual' / f'{panel}.parquet', index=False)
    print(panel, 'annual rows', len(a), '| complete FYs:', sorted(full))
```
**Summing matrix `S`** (implementation_plan.md Step 4.1 / 5.6): for reconciliation, every aggregate series is a 0/1 sum of bottom series. Choose bottom = `country_hs4` (ASSUMPTION: HS-6 by country is too sparse for the first pass). Aggregates: total, country, hs2, hs4, country_hs2. The matrix has one row per series in the hierarchy and one column per bottom series. A check confirms that summing the bottom values reproduces the published aggregates, which is the **reconciliation test of the data itself** (and exposes where children do not add to parents, e.g. missing HS-4 lines).

```python
# untested - run the profiling cells first
# Cell 5.5 - summing matrix and coherence check
import scipy.sparse as sp

def build_S(bottom_ids: pd.Series):
    """bottom_ids: series_ids like 'CH4|US|6109'. Returns S (csr), tags DataFrame (row order = S rows)."""
    parts = bottom_ids.str.split('|', expand=True); parts.columns = ['p', 'c', 'h4']
    parts['h2'] = parts.h4.str[:2]
    n = len(parts)
    blocks, tags = [], []
    def add(keys, name, prefix):
        codes, uniq = pd.factorize(keys)
        blocks.append(sp.csr_matrix((np.ones(n), (codes, np.arange(n))), shape=(len(uniq), n)))
        tags.extend(dict(series_id=prefix + str(u), level=name) for u in uniq)
    add(pd.Series('T', index=parts.index), 'total', '')
    add(parts.c, 'country', 'C|')
    add(parts.h2, 'hs2', 'H2|')
    add(parts.h4, 'hs4', 'H4|')
    add('CH2|' + parts.c + '|' + parts.h2, 'country_hs2', '')
    blocks.append(sp.identity(n, format='csr', dtype=float))
    tags.extend(dict(series_id=s, level='country_hs4') for s in bottom_ids)
    S = sp.vstack(blocks).tocsr()
    t = pd.DataFrame(tags); t.loc[t.level.isin(['total']), 'series_id'] = 'T'
    return S, t

def coherence_check(S, tags, monthly_by_panel: dict, ds):
    """compare S @ bottom with the published aggregates for one month"""
    mb = monthly_by_panel['country_hs4']; mb = mb[mb.ds == ds].set_index('series_id').y
    bottom = tags[tags.level == 'country_hs4'].series_id
    yb = mb.reindex(bottom).fillna(0.0).to_numpy()
    yagg = S @ yb
    agg = pd.Series(yagg, index=tags.series_id.values)
    rows = []
    for lvl, panel in [('total', 'total'), ('country', 'country'), ('hs2', 'hs2'), ('hs4', 'hs4'), ('country_hs2', 'country_hs2')]:
        pub = monthly_by_panel[panel]; pub = pub[pub.ds == ds].set_index('series_id').y
        ids = tags[tags.level == lvl].series_id
        a = agg.reindex(ids); p = pub.reindex(ids)
        ok = p.notna()
        rows.append(dict(level=lvl, n=int(ok.sum()), max_abs_gap=float((a[ok] - p[ok]).abs().max()),
                         rel_gap=float((a[ok] - p[ok]).abs().sum() / max(p[ok].abs().sum(), 1))))
    return pd.DataFrame(rows)

mpanels = {p: pd.read_parquet(ROOT / 'processed' / 'monthly' / f'{p}.parquet', columns=['series_id', 'ds', 'y'])
           for p in ['total', 'country', 'hs2', 'hs4', 'country_hs2', 'country_hs4']}
S, tags = build_S(pd.Series(mpanels['country_hs4'].series_id.unique()))
sp.save_npz(ROOT / 'processed' / 'hierarchy' / 'S_country_hs4.npz', S)
tags.to_parquet(ROOT / 'processed' / 'hierarchy' / 'S_tags.parquet', index=False)
ds_probe = mpanels['total'].dropna().ds.iloc[-1]
print(S.shape, '| probe month', ds_probe); print(coherence_check(S, tags, mpanels, ds_probe))
```
Interpretation: a large `rel_gap` means that bottom series do not sum to published aggregates, for instance because HS-4 lines are missing. The implementation-plan remedy is an explicit residual child `OTHER` per parent (implementation_plan.md Step 3.5) so roll-ups stay exact; add residual rows in the bottom table (`series_id` `CH4|<iso>|OTH<chapter>`) when `rel_gap` is not negligible. Choose the tolerance after looking at the output.

### 5.4 Nowcast dataset (partial-year features to full-year target)
One row per `(series, FY, cut-off)`: features known at the cut-off, target = the FY's final annual value (known only for complete FYs). Rows of the current FY have no target and are the scoring rows the dashboard needs. The historical share `s_m` (share of annual value reached by cut-off m) uses **only earlier complete FYs** (leakage rule).
```python
# untested - run the profiling cells first
# Cell 5.6 - nowcast dataset (levels: total, country, hs2, hs4)
def build_nowcast(panel: str) -> pd.DataFrame:
    cum = pd.concat([pd.read_parquet(p) for p in sorted((ROOT / 'processed' / 'cum' / panel).glob('fy=*.parquet'))], ignore_index=True)
    ann = pd.read_parquet(ROOT / 'processed' / 'annual' / f'{panel}.parquet')
    ann = ann[ann.complete_fy][['series_id', 'fy_start', 'annual_value']]
    c = cum.merge(ann, on=['series_id', 'fy_start'], how='left').rename(columns={'annual_value': 'target_annual'})
    c['share'] = c.value_cum / c.target_annual.replace(0, np.nan)
    prev = c[['series_id', 'fy_start', 'cutoff_month', 'value_cum', 'target_annual']].copy()
    prev['fy_start'] += 1
    c = c.merge(prev.rename(columns={'value_cum': 'cum_prev_fy', 'target_annual': 'annual_prev_fy'}),
                on=['series_id', 'fy_start', 'cutoff_month'], how='left')
    c = c.sort_values(['series_id', 'cutoff_month', 'fy_start'])
    c['share_hist_med'] = (c.groupby(['series_id', 'cutoff_month']).share
                             .transform(lambda s: s.shift(1).expanding(min_periods=2).median()))
    c['nowcast_A'] = c.value_cum / c.share_hist_med                       # progress-share nowcast
    c['ytd_growth'] = c.value_cum / c.cum_prev_fy.replace(0, np.nan) - 1
    c['prev_share_at_m'] = c.cum_prev_fy / c.annual_prev_fy.replace(0, np.nan)
    c['panel'] = panel
    c['is_current_fy'] = c.target_annual.isna()
    return c[['panel', 'series_id', 'fy', 'fy_start', 'cutoff_month', 'value_cum', 'cum_prev_fy', 'annual_prev_fy',
              'prev_share_at_m', 'share_hist_med', 'ytd_growth', 'nowcast_A', 'target_annual', 'is_current_fy']]

nc = pd.concat([build_nowcast(p) for p in ['total', 'country', 'hs2', 'hs4']], ignore_index=True)
nc.to_parquet(ROOT / 'processed' / 'nowcast' / 'nowcast_dataset.parquet', index=False)
print(nc.shape, '| train rows (target known):', int((~nc.is_current_fy).sum()))
# leakage check: share_hist_med for FY f must not change if FY f's target is altered
```
Methods B and C (LightGBM nowcast, remaining-year forecast) are in the modelling notebooks (implementation_plan.md Step 5.7); this table is their input. Because only about 16 FYs exist, the rolling-origin definition for nowcasts is by FY: `initial_fy` (config) FYs of history, then one FY at a time (Section 6.3).

### 5.5 Segment and clustering tables
Built in Section 6.5; stored under `processed/clustering/`.

---

## 6. Training-ready datasets for THIS paper

### 6.1 Forecasting table (monthly)
**What:** one row per `(series_id, origin month t)` with features available at `t` and direct targets for horizons 1 to 12. Direct multi-horizon (one model per horizon, or horizon as a feature) follows implementation_plan.md Step 5.2.
**Target:** `log1p(max(y, 0))` (negatives are flagged and floored for the log target only; `y` raw is kept in the panel). Evaluation uses `expm1` back to US$ and the raw `y` from the panel.
**Features at origin `t`:** `lag0..lag12` of the log target (lag0 = value at `t`), rolling mean and std over 3, 6, 12 months (windows include `t`), `yoy` (`lag0 - lag12`), `mom`, `zero_share_12`, `fiscal_month`, `cal_month`, event dummies, series age in months, plus **static columns** (`hs2`, `country`, `region`, `panel`). Segment labels are added only from a fit window that ends before the origin (6.5). Series are placed on a **regular monthly grid**, so a missing month is NaN and `shift` always means "same calendar distance" (no forward fill).
**External covariates (EXTERNAL / UNVERIFIED, not in the raw data):**
- BDT per US$ monthly (for example from Bangladesh Bank), partner GDP annual (for example World Bank or IMF), partner or domestic prices (CPI). Save as tidy CSVs under `external/` with columns `ds, <name>` (monthly) or `year, iso2, <name>` (annual), plus a `source_note.md` with URL, retrieval date and licence.
- Merge rule: monthly covariates are shifted by `ext_lag_months` (publication delay, ASSUMPTION) so the value at origin `t` is the latest value that would have been known; annual covariates use the **previous** calendar year. A stale carry-forward of at most 3 months is allowed and flagged `ext_stale`; beyond that the value is NaN. LDC-graduation (November 2026) is a **scenario flag**, never a learned effect.
```python
# untested - run the profiling cells first
# Cell 6.1 - monthly feature + target tables
LAGS, WINS, HOR = CFG['features']['lags'], CFG['features']['windows'], CFG['features']['horizons']

def wide(panel_df: pd.DataFrame) -> pd.DataFrame:
    """regular monthly grid, index ds, columns series_id, values raw y (NaN where not a resolved month)"""
    Y = panel_df.pivot(index='ds', columns='series_id', values='y')
    full = pd.date_range(Y.index.min(), Y.index.max(), freq='MS')
    return Y.reindex(full)

def make_features(Y: pd.DataFrame, ext: pd.DataFrame | None = None):
    """returns (features, targets) as DataFrames indexed by (series_id, ds). Features use data <= ds only."""
    L = np.log1p(Y.clip(lower=0))
    F = {f'lag{k}': L.shift(k) for k in LAGS}
    for w in WINS:
        r = L.rolling(w, min_periods=max(2, w // 2))
        F[f'rmean{w}'] = r.mean(); F[f'rstd{w}'] = r.std()
    F['yoy'] = L - L.shift(12); F['mom'] = L - L.shift(1)
    F['zero_share_12'] = ((Y == 0).where(Y.notna())).rolling(12, min_periods=6).mean()
    F['age_months'] = L.notna().cumsum().where(L.notna())
    feats = pd.DataFrame({k: v.unstack() for k, v in F.items()})
    feats = feats.rename_axis(['series_id', 'ds'])
    ds = feats.index.get_level_values('ds')
    feats['fiscal_month'] = ((ds.month - 7) % 12 + 1).astype('int8')
    feats['cal_month'] = ds.month.astype('int8')
    ev = event_flags(pd.DatetimeIndex(sorted(set(ds))))
    feats = feats.join(ev.astype('int8'), on='ds')
    if ext is not None:                                        # ext: index ds, already lagged by ext_lag_months
        feats = feats.join(ext, on='ds')
    T = pd.DataFrame({f'target_h{h}': L.shift(-h).unstack() for h in HOR}).rename_axis(['series_id', 'ds'])
    keep = feats['lag0'].notna()                               # an origin needs an observed value
    return feats[keep].astype('float32', errors='ignore'), T.loc[feats.index[keep]]

def load_ext_monthly():
    p = ROOT / 'external' / 'fx_bdt_usd_monthly.csv'           # EXTERNAL / UNVERIFIED; columns: ds,bdt_per_usd
    if not p.exists():
        print('no external covariates found: continuing without them'); return None
    e = pd.read_csv(p, parse_dates=['ds']).set_index('ds').sort_index()
    e = e.shift(CFG['features']['ext_lag_months'])
    e['ext_stale'] = 0
    return e

ext = load_ext_monthly()
for panel in CFG['panel']['levels']:
    mp = pd.read_parquet(ROOT / 'processed' / 'monthly' / f'{panel}.parquet', columns=['series_id', 'ds', 'y'])
    Y = wide(mp)
    # eligibility (implementation_plan.md Step 4.4): history length, zero share, ADI, CV2
    n_obs = Y.notna().sum(); zero_sh = (Y == 0).sum() / n_obs.replace(0, np.nan)
    def adi_cv2(s):
        s = s.dropna(); nz = s[s > 0]
        adi = len(s) / len(nz) if len(nz) else np.inf
        cv2 = (nz.std(ddof=0) / nz.mean()) ** 2 if len(nz) > 1 else np.nan
        return adi, cv2
    ac = Y.apply(adi_cv2, result_type='expand'); ac.columns = ['adi', 'cv2']
    elig = pd.DataFrame({'n_obs': n_obs, 'zero_share': zero_sh}).join(ac)
    elig['eligible'] = (elig.n_obs >= CFG['panel']['min_months']) & (elig.zero_share <= CFG['panel']['max_zero_share'])
    elig['demand_class'] = np.select([(elig.adi < 1.32) & (elig.cv2 < 0.49), (elig.adi < 1.32), (elig.cv2 < 0.49)],
                                     ['smooth', 'erratic', 'intermittent'], 'lumpy')   # standard ADI/CV2 cut-offs (general knowledge)
    elig.index.name = 'series_id'; elig.reset_index().to_parquet(ROOT / 'processed' / 'forecasting' / f'eligibility_{panel}.parquet', index=False)
    Y = Y.loc[:, elig.index[elig.eligible]]
    if Y.shape[1] == 0:
        print(panel, 'no eligible series'); continue
    X, T = make_features(Y, ext)
    out = X.join(T).reset_index()
    out['panel'] = panel
    out.to_parquet(ROOT / 'processed' / 'forecasting' / f'fc_monthly_{panel}.parquet', index=False, compression='zstd')
    json.dump(dict(feature_cols=[c for c in X.columns], target_cols=list(T.columns), key=['series_id', 'ds']),
              open(ROOT / 'processed' / 'forecasting' / f'feature_manifest_{panel}.json', 'w'))
    print(panel, out.shape, '| eligible series:', Y.shape[1], '| demand classes:', elig[elig.eligible].demand_class.value_counts().to_dict())
```
The feature manifest lists `feature_cols` and `target_cols` separately: **trainers must select columns from the manifest, never by position or by "all but y"**. Training rows for horizon `h` at origin `T0` are those with `ds + h months <= T0` and a non-NaN `target_h{h}` (6.3).

**Annual table** (used when monthly coverage is poor, implementation_plan.md Step 4.2 option A): one row per `(series, FY f)` with `lag1..lag3` of log annual value, growth, `n_fy_history`, and target = log annual value of FY `f+1`; built from `processed/annual/<panel>.parquet` with the same pattern (groupby `shift`), keeping only `complete_fy` rows. Rolling origins are FYs.
```python
# untested - run the profiling cells first
# Cell 6.2 - annual feature table
def make_annual(panel):
    a = pd.read_parquet(ROOT / 'processed' / 'annual' / f'{panel}.parquet')
    a = a[a.complete_fy].sort_values(['series_id', 'fy_start']).copy()
    a['la'] = np.log1p(a.annual_value.clip(lower=0))
    g = a.groupby('series_id').la
    for k in (1, 2, 3):
        a[f'alag{k}'] = g.shift(k)
    a['growth1'] = a.la - a.alag1
    a['n_fy_hist'] = g.cumcount() + 1
    a['target_next'] = g.shift(-1)
    a['target_fy_start'] = a.fy_start + 1
    # a row is valid only if the next FY is exactly fy_start+1 (no skipped FY)
    nxt = g.transform(lambda s: s.shift(-1).notna()); a['has_target'] = a.groupby('series_id').fy_start.shift(-1) == a.fy_start + 1
    a.loc[~a.has_target, 'target_next'] = np.nan
    return a.drop(columns=['has_target', 'complete_fy'])
for panel in CFG['panel']['levels']:
    make_annual(panel).to_parquet(ROOT / 'processed' / 'forecasting' / f'fc_annual_{panel}.parquet', index=False)
```

### 6.2 Leakage rules (enforced, with a test)
1. A feature at origin `t` may use only values with `ds <= t` (rolling windows include `t`, never `t+1`).
2. Target columns are never in the feature list (manifest).
3. Training rows for horizon `h` at outer origin `T0` need `ds + h months <= T0`.
4. Anything fitted (scaler, cluster model, segment labels, share `s_m`, eligibility thresholds, hyperparameters) is fitted on rows up to the origin only; the segment label used as a feature is "as of" the origin FY.
5. Random k-fold is not used (rolling origin only, per research_plan.md Section 13).
6. External covariates are lagged by publication delay.
7. The hold-out FY(s) are never touched during tuning.
```python
# untested - run the profiling cells first
# Cell 6.3 - leakage test: change the future, features at/before the origin must not move
def leak_test(Y: pd.DataFrame, origin: pd.Timestamp):
    X1, _ = make_features(Y)
    Y2 = Y.copy(); Y2.loc[Y2.index > origin] = Y2.loc[Y2.index > origin] * 7 + 1000
    X2, _ = make_features(Y2)
    a = X1[X1.index.get_level_values('ds') <= origin]; b = X2[X2.index.get_level_values('ds') <= origin]
    assert a.index.equals(b.index), 'row set changed'
    assert np.allclose(a.to_numpy(float), b.to_numpy(float), equal_nan=True), 'LEAKAGE: features depend on the future'
    print('leak_test passed at', origin.date())
Ytest = wide(pd.read_parquet(ROOT / 'processed' / 'monthly' / 'hs2.parquet', columns=['series_id', 'ds', 'y']))
leak_test(Ytest.iloc[:, :50], Ytest.index[len(Ytest) // 2])
```

### 6.3 Rolling-origin split definitions
Stored as a table so every model notebook and the dashboard's backtest page use the **same** folds. `train_end` = origin; test months are `origin+1 .. origin+horizon`. The last complete FY is held out and excluded from tuning (`role = 'holdout'` for origins whose test window touches it).
```python
# untested - run the profiling cells first
# Cell 6.4 - split tables
def monthly_splits(ds_index: pd.DatetimeIndex, last_complete_fy_start: int):
    c = CFG['split']['monthly']
    ds = pd.DatetimeIndex(sorted(ds_index.unique()))
    first, last = ds[0], ds[-1]
    rows, k = [], 0
    origin = first + pd.DateOffset(months=c['initial_months'] - 1)
    hold_from = pd.Timestamp(year=last_complete_fy_start, month=7, day=1)
    while origin + pd.DateOffset(months=1) <= last:
        test_end = min(origin + pd.DateOffset(months=c['horizon']), last)
        rows.append(dict(fold_id=k, origin=origin, test_start=origin + pd.DateOffset(months=1), test_end=test_end,
                         n_test_months=(test_end.year - origin.year) * 12 + test_end.month - origin.month,
                         role='holdout' if test_end >= hold_from else 'tune_eval'))
        origin += pd.DateOffset(months=c['step_months']); k += 1
    s = pd.DataFrame(rows)
    assert (s.test_start > s.origin).all()
    return s

def annual_splits(fy_starts, horizon=1):
    c = CFG['split']['annual']; fy = sorted(fy_starts)
    rows = [dict(fold_id=i, origin_fy_start=fy[i], test_fy_start=fy[i] + horizon,
                 role='holdout' if i == len(fy) - 1 - horizon else 'tune_eval')
            for i in range(c['initial_fy'] - 1, len(fy) - horizon)]
    return pd.DataFrame(rows)

def train_mask(df: pd.DataFrame, h: int, origin: pd.Timestamp):
    """rows usable to train horizon h at this origin: target observed by the origin (rule 3)"""
    t_end = df['ds'] + pd.DateOffset(months=h)
    return (t_end <= origin) & df[f'target_h{h}'].notna()

tot = pd.read_parquet(ROOT / 'processed' / 'monthly' / 'total.parquet', columns=['ds', 'y']).dropna()
last_complete = max(int(fy[:4]) for fy, c in avail.items() if 12 in c)
ms = monthly_splits(tot.ds, last_complete)
ans = annual_splits(sorted({int(fy[:4]) for fy, c in avail.items() if 12 in c}))
ms.to_parquet(ROOT / 'processed' / 'splits' / 'splits_monthly.parquet', index=False)
ans.to_parquet(ROOT / 'processed' / 'splits' / 'splits_annual.parquet', index=False)
print('monthly folds:', len(ms), '| annual folds:', len(ans)); print(ms.head(3).to_string()); print(ans.to_string())
```
The nowcast splits are by FY: for test FY `f`, train on rows of `fy_start < f` (config `nowcast.initial_fy`), all cut-offs.

### 6.4 LSTM / GRU windowing (optional, gated model)
Windows `(N, L, F)` with `L = 24` past months, features per step (log value, fiscal-month sine and cosine, event dummies, a missing-flag), target `(N, H)` for 12 horizons, built **per series**, scaled by the series' **training-period** mean and std (no global scaling), and only for the top-N value series (implementation_plan.md Step 5.3).
```python
# untested - run the profiling cells first
# Cell 6.5 - LSTM windows
def make_windows(Y: pd.DataFrame, train_end: pd.Timestamp, L=None, H=None, max_nan_share=0.2):
    L, H = L or CFG['lstm']['window'], H or CFG['lstm']['horizon']
    Xs, Ys, meta = [], [], []
    for sid_ in Y.columns:
        s = np.log1p(Y[sid_].clip(lower=0))
        tr = s[s.index <= train_end].dropna()
        if len(tr) < L + H:
            continue
        mu, sd = tr.mean(), tr.std() or 1.0
        z = (s - mu) / sd
        miss = z.isna().astype('float32').to_numpy(); zv = z.fillna(0).to_numpy('float32')
        fm = ((s.index.month - 7) % 12 + 1).to_numpy()
        feat = np.stack([zv, np.sin(2 * np.pi * fm / 12), np.cos(2 * np.pi * fm / 12), miss], axis=1).astype('float32')
        for t in range(L - 1, len(s) - H):
            end_target = s.index[t + H]
            if s.index[t] > train_end or end_target > train_end:      # train windows: whole target inside train period
                continue
            win = feat[t - L + 1:t + 1]; tgt = z.iloc[t + 1:t + H + 1].to_numpy('float32')
            if np.isnan(tgt).any() or win[:, 3].mean() > max_nan_share:
                continue
            Xs.append(win); Ys.append(tgt); meta.append((sid_, s.index[t], mu, sd))
    X = np.stack(Xs) if Xs else np.empty((0, L, 4), 'float32')
    Yt = np.stack(Ys) if Ys else np.empty((0, H), 'float32')
    return X, Yt, pd.DataFrame(meta, columns=['series_id', 'origin', 'mu', 'sd'])
# np.savez_compressed(ROOT/'processed'/'forecasting'/'lstm_windows_<origin>.npz', X=X, Y=Y); meta -> parquet. Write one file per outer origin.
```

### 6.5 Clustering feature matrix (product and market segments, RQ4)
Entities: HS-4 products (and optionally HS-6) and destination countries. Features (implementation_plan.md Step 5.5): log level, growth (CAGR over the fit window), volatility (std of annual log growth), seasonality strength, **destination concentration** (HHI and top-destination share for products; for countries, product HHI and top-chapter share), number of active partners (destinations or products), intermittency (ADI, CV2).
- **Fit window:** only FYs `<= fit_last_fy` (config, default the last complete FY). If segments are used as model features, use an as-of window per outer origin.
- Preparation: need at least `min_fy` complete FYs; log or log1p skewed counts; winsorise at 1 and 99 percent; standardise (z-score); rows with missing features are **kept out and labelled `unclustered_short_history`**, not imputed.
- Selecting k: KMeans for `k = k_min..k_max` with silhouette, Davies-Bouldin, inertia, and **bootstrap stability** (adjusted Rand index between fits on resampled data); choose k by silhouette and stability, then review interpretability by eye (known products such as HS 61 and 62 should land sensibly). Ward linkage on the same matrix gives the dendrogram for the dashboard.
```python
# untested - run the profiling cells first
# Cell 6.6 - clustering matrix and k selection
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, davies_bouldin_score, adjusted_rand_score
from scipy.cluster.hierarchy import linkage, fcluster

def hhi(x): 
    s = x / x.sum() if x.sum() > 0 else x; return float((s ** 2).sum())

def cluster_matrix(entity: str, fit_last_fy: int) -> pd.DataFrame:
    ann_panel = 'hs4' if entity == 'hs4' else 'country'
    cross = 'country_hs4'
    a = pd.read_parquet(ROOT / 'processed' / 'annual' / f'{ann_panel}.parquet')
    a = a[a.complete_fy & (a.fy_start <= fit_last_fy)].copy()
    a['code'] = a.series_id.str.split('|').str[-1]
    a['la'] = np.log1p(a.annual_value.clip(lower=0)); a = a.sort_values(['code', 'fy_start'])
    rows = []
    for code, g in a.groupby('code'):
        if len(g) < CFG['cluster']['min_fy']:
            continue
        v = g.annual_value.to_numpy(float); gr = np.diff(g.la.to_numpy())
        first, last = v[0], v[-1]; n = g.fy_start.iloc[-1] - g.fy_start.iloc[0]
        cagr = (last / first) ** (1 / n) - 1 if first > 0 and last > 0 and n > 0 else np.nan
        rows.append(dict(entity_id=code, log_level=float(np.log1p(v[-3:].mean())), cagr=cagr,
                         vol=float(gr.std(ddof=1)) if len(gr) > 1 else np.nan, n_fy=len(g)))
    m = pd.DataFrame(rows)
    # concentration and partner counts from the cross panel in the last fit FY
    x = pd.read_parquet(ROOT / 'processed' / 'annual' / f'{cross}.parquet')
    x = x[x.complete_fy & (x.fy_start == fit_last_fy)].dropna(subset=['annual_value'])
    parts = x.series_id.str.split('|', expand=True); x['country'], x['h4'] = parts[1], parts[2]
    key, other = ('h4', 'country') if entity == 'hs4' else ('country', 'h4')
    conc = x.groupby(key).annual_value.agg(hhi=hhi, top_share=lambda s: s.max() / s.sum() if s.sum() > 0 else np.nan,
                                           n_partners='size').reset_index().rename(columns={key: 'entity_id'})
    m = m.merge(conc, on='entity_id', how='left')
    # seasonality strength and intermittency from the monthly panel
    mpnl = pd.read_parquet(ROOT / 'processed' / 'monthly' / f'{ann_panel}.parquet', columns=['series_id', 'ds', 'fiscal_month', 'y'])
    mpnl = mpnl[mpnl.ds < pd.Timestamp(year=fit_last_fy + 1, month=7, day=1)].dropna(subset=['y'])
    mpnl['code'] = mpnl.series_id.str.split('|').str[-1]; mpnl['ly'] = np.log1p(mpnl.y.clip(lower=0))
    def seas(g):
        tot = g.ly.var(ddof=0)
        return np.nan if len(g) < 24 or tot == 0 else float(g.groupby('fiscal_month').ly.mean().var(ddof=0) / tot)
    sea = mpnl.groupby('code').apply(seas).rename('seasonality').reset_index().rename(columns={'code': 'entity_id'})
    zs = mpnl.groupby('code').y.apply(lambda s: float((s == 0).mean())).rename('zero_share').reset_index().rename(columns={'code': 'entity_id'})
    m = m.merge(sea, on='entity_id', how='left').merge(zs, on='entity_id', how='left')
    m['fit_last_fy'] = fit_last_fy; m['entity'] = entity
    return m

FEATS = ['log_level', 'cagr', 'vol', 'hhi', 'top_share', 'n_partners', 'seasonality', 'zero_share']

def prepare(M: pd.DataFrame):
    X = M[FEATS].copy(); X['n_partners'] = np.log1p(X.n_partners)
    lo, hi = CFG['cluster']['winsor']
    for c in FEATS:
        a, b = X[c].quantile(lo), X[c].quantile(hi); X[c] = X[c].clip(a, b)
    ok = X.notna().all(axis=1)
    sc = StandardScaler().fit(X[ok]); Z = sc.transform(X[ok])
    return Z, ok, sc

def select_k(Z, seed=SEED):
    res = []
    rng = np.random.default_rng(seed)
    for k in range(CFG['cluster']['k_min'], CFG['cluster']['k_max'] + 1):
        km = KMeans(k, n_init=20, random_state=seed).fit(Z)
        aris = []
        for b in range(CFG['cluster']['n_boot']):
            i1 = rng.choice(len(Z), len(Z), replace=True); i2 = rng.choice(len(Z), len(Z), replace=True)
            l1 = KMeans(k, n_init=5, random_state=seed + b).fit(Z[i1]).predict(Z)
            l2 = KMeans(k, n_init=5, random_state=seed + 1000 + b).fit(Z[i2]).predict(Z)
            aris.append(adjusted_rand_score(l1, l2))
        res.append(dict(k=k, silhouette=silhouette_score(Z, km.labels_), davies_bouldin=davies_bouldin_score(Z, km.labels_),
                        inertia=km.inertia_, stability_ari=float(np.mean(aris))))
    return pd.DataFrame(res)

fit_fy = last_complete
for entity in ['hs4', 'country']:
    M = cluster_matrix(entity, fit_fy)
    M.to_parquet(ROOT / 'processed' / 'clustering' / f'cluster_features_{entity}.parquet', index=False)
    Z, ok, sc = prepare(M)
    print(entity, 'entities:', len(M), '| clusterable:', int(ok.sum()), '| unclustered:', int((~ok).sum()))
    if ok.sum() > 3 * CFG['cluster']['k_max']:
        ks = select_k(Z); ks.assign(entity=entity).to_parquet(ROOT / 'processed' / 'clustering' / f'k_selection_{entity}.parquet', index=False)
        print(ks.round(3).to_string())
```
Final labels (after choosing `k`) are written by the clustering notebook as `segments_<entity>` with columns `entity, entity_id, fit_last_fy, k, kmeans_label, ward_label, segment_name, clusterable` plus a centroid table in original units (inverse scaling) and the Ward linkage matrix (`.npy`, limited to the top entities by value if there are more than a few thousand). **Segment names are a human interpretation, written after inspecting centroids, never invented in advance.**

### 6.6 Evaluation tables (schema, so the dashboard can show errors)
All models, baselines, reconciled or not, write to **one long table** with this schema. Dashboard pages read it without knowing which model produced it.

| Table | Columns |
|---|---|
| `eval_forecasts` | `run_id, data_version, panel, series_id, model, reconciled (bool), fold_id, origin (date), horizon (int), target_ds (date), y_true, y_pred, lo_50, hi_50, lo_80, hi_80, interval_method, is_holdout (bool)` |
| `forecast_quantiles` (optional long form) | `run_id, series_id, model, origin, horizon, q (float), value` |
| `mase_scale` | `series_id, origin, m (1 or 12), scale` (in-sample naive MAE on training data up to origin) |
| `eval_metrics` | `run_id, panel, model, reconciled, horizon, segment, demand_class, n, mae, rmse, smape, mase, wape, coverage_80, mean_width_80, pinball_10, pinball_90` |
| `model_selection` | `run_id, series_id, selected_model, score_inner_mase, score_snaive, margin, tie_broken_simple (bool), low_confidence (bool)` |
| `nowcast_eval` | `run_id, panel, series_id, fy_start, cutoff_month, method (A/B/C), y_true, y_pred, lo_80, hi_80` |

Prediction intervals are stored **wide** in `eval_forecasts` for the dashboard (50 and 80 percent) and, if more quantiles are needed, in the long `forecast_quantiles`. The `interval_method` column says how they were made (quantile LightGBM, split-conformal on rolling residuals, ETS analytic).
```python
# untested - run the profiling cells first
# Cell 6.7 - empty schemas and the metric helpers (formulas follow implementation_plan.md Step 8.1)
EVAL_DTYPES = {'run_id': 'string', 'data_version': 'string', 'panel': 'string', 'series_id': 'string', 'model': 'string',
               'reconciled': 'bool', 'fold_id': 'int32', 'origin': 'datetime64[ns]', 'horizon': 'int16',
               'target_ds': 'datetime64[ns]', 'y_true': 'float64', 'y_pred': 'float64', 'lo_50': 'float64', 'hi_50': 'float64',
               'lo_80': 'float64', 'hi_80': 'float64', 'interval_method': 'string', 'is_holdout': 'bool'}
def new_eval_frame(): return pd.DataFrame({c: pd.Series(dtype=t) for c, t in EVAL_DTYPES.items()})
def check_eval(df):
    assert list(df.columns) == list(EVAL_DTYPES), 'column order/names differ from schema'
    assert (df.target_ds > df.origin).all(), 'target must be after the origin'
    assert not df.duplicated(['run_id', 'series_id', 'model', 'reconciled', 'fold_id', 'horizon']).any()
    assert ((df.lo_80 <= df.hi_80) | df.lo_80.isna()).all()

def mase_scale_table(Y: pd.DataFrame, origins, m=12):
    rows = []
    for o in origins:
        tr = Y[Y.index <= o]
        d = (tr - tr.shift(m)).abs().mean()
        rows += [dict(series_id=s, origin=o, m=m, scale=float(v)) for s, v in d.items() if pd.notna(v) and v > 0]
    return pd.DataFrame(rows)

def metrics(ev: pd.DataFrame, scale: pd.DataFrame, by=('panel', 'model', 'reconciled', 'horizon')):
    e = ev.merge(scale[['series_id', 'origin', 'scale']], on=['series_id', 'origin'], how='left')
    e['ae'] = (e.y_true - e.y_pred).abs(); e['se'] = (e.y_true - e.y_pred) ** 2
    e['ase'] = e.ae / e.scale
    e['in80'] = (e.y_true >= e.lo_80) & (e.y_true <= e.hi_80)
    e['w80'] = e.hi_80 - e.lo_80
    g = e.groupby(list(by))
    out = g.agg(n=('ae', 'size'), mae=('ae', 'mean'), rmse=('se', lambda s: float(np.sqrt(s.mean()))),
                mase=('ase', 'mean'), coverage_80=('in80', 'mean'), mean_width_80=('w80', 'mean'),
                sum_ae=('ae', 'sum'), sum_abs_y=('y_true', lambda s: s.abs().sum())).reset_index()
    out['wape'] = out.sum_ae / out.sum_abs_y.replace(0, np.nan)
    return out.drop(columns=['sum_ae', 'sum_abs_y'])

# unit test with the hypothetical worked example in implementation_plan.md Step 8.2 (made-up numbers)
_ev = pd.DataFrame({'series_id': 'x', 'origin': pd.Timestamp('2020-01-01'), 'panel': 'p', 'model': 'm', 'reconciled': False,
                    'horizon': 1, 'y_true': [100., 120, 90, 110], 'y_pred': [110., 115, 100, 100],
                    'lo_80': [100., 105, 95, 105], 'hi_80': [120., 125, 110, 115]})
_sc = pd.DataFrame({'series_id': ['x'], 'origin': [pd.Timestamp('2020-01-01')], 'scale': [8.4]})
_m = metrics(_ev, _sc).iloc[0]
assert abs(_m.mae - 8.75) < 1e-9 and abs(_m.wape - 35 / 420) < 1e-9 and abs(_m.mase - 8.75 / 8.4) < 1e-9 and abs(_m.coverage_80 - 0.75) < 1e-9
print('metric helper reproduces the worked example (MAE 8.75, WAPE 8.33%, MASE 1.04, coverage 75%)')
```
(The MASE in this test uses the pre-computed scale 8.4 from the worked example; sMAPE and pinball loss are computed in the model-evaluation notebook.)

---

## 7. Dashboard data layer

### 7.1 Principles
- The app reads only `marts/*.parquet` and `marts/manifest.json`. It never parses spreadsheets and never trains.
- **Size and format:** Parquet with zstd, `float32` for values, `category`/dictionary for codes, dates as `date32`. Target at most `marts.max_file_mb` (ASSUMPTION: 40 MB) per file and a total of a few hundred MB, so a laptop or Colab-hosted app loads quickly. Hosted free tiers have memory limits (about 1 GB is commonly quoted for Streamlit Community Cloud; **unverified here**, check before deploying), and GitHub rejects files over 100 MB.
- **Reduce, do not stream raw:** product series only for HS-2/4/6 and for eligible country x HS-2/4 series; HS-6 by country only for the latest FYs; HS-8 only as a per-chapter file for the latest FY.
- **Caching:** the app wraps loaders in `st.cache_data` keyed on the file's `data_version` so a refresh invalidates cleanly.
- **Versioning:** `data_version = <YYYYMMDD>_<first 8 hex of hash(inventory hashes + config hash)>` is stamped into every mart row-group file (column `data_version`) and `manifest.json`; forecast and model marts also carry `run_id` and the `data_version` they were trained on, so the app can warn "forecasts were produced from an older data version".

### 7.2 Mart overview
| Mart | Feeds page | Grain | Source |
|---|---|---|---|
| `mart_kpi_overview` | Overview KPIs | one row per KPI | cum panels, nowcast |
| `mart_product_series` | Product explorer | `level, code, ds` (+ annual) | monthly/annual panels, `dim_hs` |
| `mart_forecast` | Forecast viewer | `series_id, model, origin, horizon` | models output (latest origin) |
| `mart_backtest` | Forecast viewer (past accuracy), Explain | `series_id, model, horizon` summary | `eval_forecasts` |
| `mart_market` | Market view | `country, hs, fy` and top-destination lists | annual panels, `dim_country` |
| `mart_segments` | Segment view | `entity, entity_id` | clustering outputs |
| `mart_explain` | Model-explanation view | model/global and series/local SHAP | SHAP outputs |
| `mart_dq` | Data-quality view | per file and per check | validation, cleaning counts, revisions |
| `mart_nowcast` | Overview, Forecast viewer | `series_id, fy, cutoff, method` | nowcast outputs |
| `dim_hs`, `dim_country` | all | dimensions | hierarchy |

### 7.3 Schemas
| Mart | Columns |
|---|---|
| `mart_kpi_overview` | `kpi_id, label, value, unit, comparison_value, comparison_label, as_of_fy, as_of_cutoff_month, data_version` |
| `mart_product_series` | `level (hs2/hs4/hs6), code, description, ds, fy, y, y_cum, outlier_flag, ev_covid, ev_disruption_2024, revision_negative, zero_filled, span_months, is_month, data_version` and an annual sibling `mart_product_annual(level, code, fy_start, annual_value, complete_fy, yoy, share_of_total)` |
| `mart_forecast` | `run_id, data_version, panel, series_id, level, code, country, model, selected (bool), reconciled (bool), origin, horizon, target_ds, y_pred, lo_50, hi_50, lo_80, hi_80, low_confidence (bool)` |
| `mart_backtest` | `run_id, series_id, model, horizon, n, mase, wape, coverage_80, skill_vs_snaive, demand_class, segment_name` |
| `mart_market` | `country_iso2, country_name, region, hs_level, hs_code, fy, annual_value, fytd_value, fytd_prior_year, share_of_product, share_of_country, rank_in_product, yoy` |
| `mart_segments` | `entity, entity_id, label_text, fit_last_fy, k, kmeans_label, ward_label, segment_name, log_level, cagr, vol, hhi, top_share, n_partners, seasonality, zero_share, clusterable` |
| `mart_explain` | global: `run_id, model, level, feature, mean_abs_shap, rank`; local: `run_id, series_id, origin, horizon, feature, feature_value, shap_value, rank_abs`; text: `series_id, driver_text` |
| `mart_dq` | `kind (file/check/revision/cleaning/coverage), source_file, fy, cutoff_month, check, level, n_checked, n_fail, status, value, note, data_version` |
| `mart_nowcast` | `run_id, panel, series_id, fy, cutoff_month, method, y_pred, lo_80, hi_80, y_ytd, share_hist_med, is_current_fy, data_version` |

### 7.4 Refresh logic
1. New or changed file in `raw/`: re-run inventory; files whose SHA is unseen are the only ones re-parsed (N02); parse and validation sidecars are keyed by the hash.
2. Re-clean only FYs that contain a new or changed file (N03 skips `fy=` outputs whose input set is unchanged: compare the set of `sha12` per FY stored in `interim/clean/_inputs_fy=<FY>.json`).
3. Rebuild panels, nowcast dataset, features and clustering for the new `data_version` (cheap relative to modelling).
4. Models: re-run only when the new data adds a **complete** month/FY or the user asks; partial-year releases refresh the *nowcast* and KPIs without retraining.
5. Rebuild marts and write `manifest.json`; the app shows the data version and the model data version side by side.

### 7.5 Mart builders and writer with schema check
```python
# untested - run the profiling cells first
# Cell 7.1 - data_version, manifest, mart writer
MARTS = ROOT / 'marts'
DATA_VERSION = pd.Timestamp.today().strftime('%Y%m%d') + '_' + hashlib.sha256(
    (''.join(sorted(inv.sha256)) + CFG_HASH).encode()).hexdigest()[:8]
print('data_version', DATA_VERSION)

MART_COLS = {
 'mart_kpi_overview': ['kpi_id', 'label', 'value', 'unit', 'comparison_value', 'comparison_label', 'as_of_fy', 'as_of_cutoff_month', 'data_version'],
 'mart_product_series': ['level', 'code', 'description', 'ds', 'fy', 'y', 'y_cum', 'outlier_flag', 'ev_covid', 'ev_disruption_2024',
                         'revision_negative', 'zero_filled', 'span_months', 'is_month', 'data_version'],
 'mart_product_annual': ['level', 'code', 'fy_start', 'annual_value', 'complete_fy', 'yoy', 'share_of_total', 'data_version'],
 'mart_market': ['country_iso2', 'country_name', 'region', 'hs_level', 'hs_code', 'fy', 'annual_value', 'fytd_value', 'fytd_prior_year',
                 'share_of_product', 'share_of_country', 'rank_in_product', 'yoy', 'data_version'],
 'mart_dq': ['kind', 'source_file', 'fy', 'cutoff_month', 'check', 'level', 'n_checked', 'n_fail', 'status', 'value', 'note', 'data_version'],
 'mart_forecast': ['run_id', 'data_version', 'panel', 'series_id', 'level', 'code', 'country', 'model', 'selected', 'reconciled', 'origin',
                   'horizon', 'target_ds', 'y_pred', 'lo_50', 'hi_50', 'lo_80', 'hi_80', 'low_confidence'],
 'mart_backtest': ['run_id', 'series_id', 'model', 'horizon', 'n', 'mase', 'wape', 'coverage_80', 'skill_vs_snaive', 'demand_class', 'segment_name'],
 'mart_segments': ['entity', 'entity_id', 'label_text', 'fit_last_fy', 'k', 'kmeans_label', 'ward_label', 'segment_name', 'log_level', 'cagr', 'vol',
                   'hhi', 'top_share', 'n_partners', 'seasonality', 'zero_share', 'clusterable'],
 'mart_nowcast': ['run_id', 'panel', 'series_id', 'fy', 'cutoff_month', 'method', 'y_pred', 'lo_80', 'hi_80', 'y_ytd', 'share_hist_med',
                  'is_current_fy', 'data_version'],
}
def write_mart(df: pd.DataFrame, name: str, part: str = ''):
    cols = MART_COLS[name]
    missing = [c for c in cols if c not in df.columns]
    assert not missing, f'{name}: missing columns {missing}'
    df = df[cols].copy()
    for c in df.select_dtypes('float64').columns:
        df[c] = df[c].astype('float32')
    for c in df.select_dtypes('object').columns:
        if df[c].nunique() < 0.5 * max(len(df), 1):
            df[c] = df[c].astype('category')
    p = MARTS / f'{name}{part}.parquet'
    df.to_parquet(p, index=False, compression='zstd')
    mb = p.stat().st_size / 1e6
    assert mb <= CFG['marts']['max_file_mb'], f'{p.name} is {mb:.1f} MB > limit: split by level/chapter or drop columns'
    print(f'{p.name}: {df.shape}, {mb:.1f} MB'); return p

def write_manifest(extra=None):
    files = {p.name: dict(mb=round(p.stat().st_size / 1e6, 2), rows=int(pd.read_parquet(p, columns=[pd.read_parquet(p).columns[0]]).shape[0]))
             for p in sorted(MARTS.glob('*.parquet'))}
    man = dict(data_version=DATA_VERSION, config_hash=CFG_HASH, built=pd.Timestamp.now().isoformat(), files=files, **(extra or {}))
    (MARTS / 'manifest.json').write_text(json.dumps(man, indent=2)); return man
```
```python
# untested - run the profiling cells first
# Cell 7.2 - data-driven marts that need no models: KPI, product series/annual, market, data quality
cum_tot = pd.concat([pd.read_parquet(p) for p in sorted((ROOT / 'processed' / 'cum' / 'total').glob('fy=*.parquet'))])
latest_fy = cum_tot.fy_start.max(); latest_cut = int(cum_tot[cum_tot.fy_start == latest_fy].dropna(subset=['value_cum']).cutoff_month.max())
cur = cum_tot[(cum_tot.fy_start == latest_fy) & (cum_tot.cutoff_month == latest_cut)].value_cum.iloc[0]
pri = cum_tot[(cum_tot.fy_start == latest_fy - 1) & (cum_tot.cutoff_month == latest_cut)].value_cum
fy_lbl = f'{latest_fy}-{str(latest_fy + 1)[2:]}'
kpis = [dict(kpi_id='fytd_total', label='Fiscal-year-to-date exports (US$)', value=float(cur), unit='USD',
             comparison_value=float(pri.iloc[0]) if len(pri) else np.nan, comparison_label='same cut-off, prior FY')]
if len(pri) and pri.iloc[0] > 0:
    kpis.append(dict(kpi_id='fytd_yoy', label='Year-to-date change', value=float(cur / pri.iloc[0] - 1), unit='ratio', comparison_value=np.nan, comparison_label=''))
cc = pd.concat([pd.read_parquet(p) for p in sorted((ROOT / 'processed' / 'cum' / 'country').glob('fy=*.parquet'))])
cc = cc[(cc.fy_start == latest_fy) & (cc.cutoff_month == latest_cut)].dropna(subset=['value_cum'])
h2 = pd.concat([pd.read_parquet(p) for p in sorted((ROOT / 'processed' / 'cum' / 'hs2').glob('fy=*.parquet'))])
h2 = h2[(h2.fy_start == latest_fy) & (h2.cutoff_month == latest_cut)].dropna(subset=['value_cum'])
for nm, d in [('destination', cc), ('chapter', h2)]:
    sh = d.value_cum / d.value_cum.sum()
    kpis += [dict(kpi_id=f'top_{nm}_share', label=f'Share of top {nm}', value=float(sh.max()), unit='ratio', comparison_value=np.nan, comparison_label=d.loc[sh.idxmax(), 'series_id']),
             dict(kpi_id=f'hhi_{nm}', label=f'Concentration (HHI) of {nm}s', value=float((sh ** 2).sum()), unit='index', comparison_value=np.nan, comparison_label='')]
kpi = pd.DataFrame(kpis).assign(as_of_fy=fy_lbl, as_of_cutoff_month=latest_cut, data_version=DATA_VERSION)
write_mart(kpi, 'mart_kpi_overview')

# product series: hs2/hs4/hs6 monthly (resolved months only) + annual
dh = pd.read_parquet(ROOT / 'processed' / 'hierarchy' / 'dim_hs.parquet').set_index('hs_code').description_latest
parts, ann_parts = [], []
for lvl in ['hs2', 'hs4', 'hs6']:
    mp = pd.read_parquet(ROOT / 'processed' / 'monthly' / f'{lvl}.parquet')
    mp = mp[mp.is_month]
    Yw = wide(mp[['series_id', 'ds', 'y']])
    flag = mad_flags(Yw, CFG['outliers']['window'], CFG['outliers']['mad_thr']).unstack().rename('outlier_flag').reset_index()
    mp = mp.merge(flag, on=['series_id', 'ds'], how='left')
    ev = event_flags(pd.DatetimeIndex(sorted(mp.ds.unique()))).reset_index().rename(columns={'index': 'ds'})
    mp = mp.merge(ev, on='ds', how='left')
    mp['level'] = lvl; mp['code'] = mp.series_id.str.split('|').str[-1]; mp['description'] = mp.code.map(dh)
    mp['y_cum'] = mp.value_cum; mp['data_version'] = DATA_VERSION
    write_mart(mp, 'mart_product_series', part=f'_{lvl}')
    a = pd.read_parquet(ROOT / 'processed' / 'annual' / f'{lvl}.parquet').sort_values(['series_id', 'fy_start'])
    a['level'] = lvl; a['code'] = a.series_id.str.split('|').str[-1]
    a['yoy'] = a.groupby('series_id').annual_value.pct_change(fill_method=None)
    tot_a = pd.read_parquet(ROOT / 'processed' / 'annual' / 'total.parquet').set_index('fy_start').annual_value
    a['share_of_total'] = a.annual_value / a.fy_start.map(tot_a); a['data_version'] = DATA_VERSION
    ann_parts.append(a)
write_mart(pd.concat(ann_parts), 'mart_product_annual')

# data quality mart from validation, cleaning counts, revisions, coverage
vr = pd.read_parquet(ROOT / 'interim' / 'validation_report.parquet').merge(inv[['file', 'fy', 'cutoff_month']], left_on='source_file', right_on='file', how='left')
dq = [vr.assign(kind='check', value=vr.max_abs_diff, note='')[['kind', 'source_file', 'fy', 'cutoff_month', 'check', 'level', 'n_checked', 'n_fail', 'status', 'value', 'note']]]
cl = pd.read_csv(ROOT / 'reports' / 'cleaning_counts.csv')
dq.append(cl.melt(id_vars='fy', var_name='check', value_name='value').assign(kind='cleaning', source_file='', cutoff_month=np.nan, level=np.nan, n_checked=np.nan, n_fail=np.nan, status='info', note=''))
pr = ROOT / 'interim' / 'revision_summary.parquet'
if pr.exists():
    rv = pd.read_parquet(pr); dq.append(rv.assign(kind='revision', source_file='', check='median_abs_rel_revision', level=rv.hs_level, n_checked=rv.n, n_fail=rv.n_changed, status='info', value=rv.median_abs_rel, note=''))
covm = pd.read_csv(ROOT / 'reports' / 'coverage_matrix.csv').melt(id_vars='fy', var_name='cutoff_month', value_name='value')
dq.append(covm.assign(kind='coverage', source_file='', check='files_per_cutoff', level=np.nan, n_checked=np.nan, n_fail=np.nan, status='info', note=''))
mdq = pd.concat(dq, ignore_index=True); mdq['data_version'] = DATA_VERSION
mdq['cutoff_month'] = pd.to_numeric(mdq.cutoff_month, errors='coerce'); mdq['fy'] = mdq.fy.astype(str)
write_mart(mdq, 'mart_dq')
```
```python
# untested - run the profiling cells first
# Cell 7.3 - market mart (country x chapter and country x HS4), top destinations per product
ch = pd.read_parquet(ROOT / 'processed' / 'annual' / 'country_hs2.parquet'); ch['hs_level'] = 2
ch4 = pd.read_parquet(ROOT / 'processed' / 'annual' / 'country_hs4.parquet'); ch4['hs_level'] = 4
mk = pd.concat([ch, ch4]); mk = mk[mk.complete_fy].copy()
p = mk.series_id.str.split('|', expand=True); mk['country_iso2'], mk['hs_code'] = p[1], p[2]
mk = mk.sort_values(['country_iso2', 'hs_code', 'fy_start'])
mk['yoy'] = mk.groupby(['country_iso2', 'hs_code']).annual_value.pct_change(fill_method=None)
mk['share_of_product'] = mk.annual_value / mk.groupby(['hs_code', 'fy_start']).annual_value.transform('sum')
mk['share_of_country'] = mk.annual_value / mk.groupby(['country_iso2', 'hs_level', 'fy_start']).annual_value.transform('sum')
mk['rank_in_product'] = mk.groupby(['hs_code', 'fy_start']).annual_value.rank(ascending=False, method='first')
mk = mk[mk.rank_in_product <= 20]                      # size control: top 20 destinations per product and FY
dc = pd.read_parquet(ROOT / 'processed' / 'hierarchy' / 'dim_country.parquet').rename(columns={'name_clean': 'country_name'})
mk = mk.merge(dc[['country_iso2', 'country_name', 'region']], on='country_iso2', how='left')
mk['fytd_value'] = np.nan; mk['fytd_prior_year'] = np.nan      # fill from cum panels for the current FY if wanted
mk['data_version'] = DATA_VERSION
for lv in (2, 4):
    write_mart(mk[mk.hs_level == lv], 'mart_market', part=f'_hs{lv}')
```
Builders for `mart_forecast`, `mart_backtest`, `mart_segments`, `mart_explain`, `mart_nowcast` are thin: they select, rename and cast the model notebooks' outputs (`eval_forecasts` latest origin; metrics by series; clustering tables; SHAP arrays converted to the long top-k table) and pass them through `write_mart`, which enforces the schema above.
```python
# untested - run the profiling cells first
# Cell 7.4 - example thin builder: latest-origin forecasts for the forecast viewer
def build_mart_forecast(ev: pd.DataFrame, selection: pd.DataFrame, labels: pd.DataFrame):
    last = ev.origin.max()
    f = ev[ev.origin == last].copy()          # NOTE: forecasts beyond data (future) come from the final-fit run, not the backtest; same schema
    f = f.merge(selection[['series_id', 'selected_model', 'low_confidence']], on='series_id', how='left')
    f['selected'] = f.model == f.selected_model
    s = f.series_id.str.split('|')
    f['level'] = s.str[0]; f['code'] = s.str[-1]; f['country'] = np.where(s.str.len() == 3, s.str[1], '')
    return f[MART_COLS['mart_forecast']]
```
**Loading in the dashboard** (for the later app code, same file naming):
```python
# untested - run the profiling cells first
# Streamlit loader sketch (not run here)
# import streamlit as st, pandas as pd, json
# @st.cache_data(show_spinner=False)
# def load_mart(name, data_version, columns=None, filters=None):
#     return pd.read_parquet(f'marts/{name}.parquet', columns=columns, filters=filters)
# man = json.load(open('marts/manifest.json'))
# df = load_mart('mart_product_series_hs4', man['data_version'], filters=[('code', '==', '6109')])
```
`filters` pushes the predicate into Parquet so only the selected product is read. DuckDB over the same files is an alternative if joins get heavy.

---

## 8. Final outputs, data dictionary, checks, definition of done

### 8.1 Final outputs
| File | Content | Grain / schema (short) |
|---|---|---|
| `interim/inventory.parquet` | file inventory | `file, rel_path, ext, size_bytes, sha256, sha12, fy, fy_start, period_raw, start_cal_month, end_cal_month, cutoff_month, report_id, part, parse_status, flags` |
| `interim/parsed/<sha12>.parquet` | long table per workbook | 12 columns of 3.1 |
| `interim/validation_report.parquet`, `reports/parse_log.csv` | validation and failures | `source_file, check, level, n_checked, n_fail, max_abs_diff, sum_abs_gap, status` |
| `interim/clean/fy=<FY>.parquet` | clean cumulative table | long table + `value_cum, fy_start, neg_cum, part_conflict, is_aggregate, hs_chapter_odd, iso2_raw` |
| `processed/cum/<panel>/fy=<FY>.parquet` | cumulative panels | `series_id, fy, fy_start, cutoff_month, value_cum` |
| `processed/monthly/<panel>.parquet` | monthly panels | `series_id, ds, fy, fy_start, fiscal_month, y, value_period, value_cum, span_months, is_month, is_filled_zero, zero_filled, gap, revision_negative` |
| `processed/annual/<panel>.parquet` | annual panels | `series_id, fy, fy_start, annual_value, complete_fy` |
| `processed/hierarchy/` | `dim_hs`, `dim_country`, `S_country_hs4.npz`, `S_tags` | 5.1, 5.3 |
| `processed/nowcast/nowcast_dataset.parquet` | nowcast dataset | 5.4 |
| `processed/forecasting/fc_monthly_<panel>.parquet`, `feature_manifest_<panel>.json`, `eligibility_<panel>.parquet` | **forecasting training table** | key `series_id, ds`; features; `target_h1..h12` |
| `processed/forecasting/fc_annual_<panel>.parquet` | annual training table | `series_id, fy_start, alag1..3, growth1, target_next` |
| `processed/forecasting/lstm_windows_*.npz` | LSTM windows | `X (N,24,4), Y (N,12)` + meta |
| `processed/clustering/cluster_features_<entity>.parquet`, `k_selection_<entity>.parquet` | **clustering matrix** | 6.5 |
| `processed/splits/splits_monthly.parquet`, `splits_annual.parquet` | rolling-origin folds | 6.3 |
| `processed/` (written by models) | `eval_forecasts`, `eval_metrics`, `model_selection`, `nowcast_eval`, `segments_<entity>` | 6.6 |
| `marts/*.parquet`, `marts/manifest.json` | **dashboard marts** | 7.3 |
| `reports/` | requirements, coverage, cleaning counts, run manifests | |

### 8.2 Data dictionary (key columns and flags)
| Column / flag | Meaning |
|---|---|
| `fy`, `fy_start` | Fiscal year label (`2017-18`) and its first calendar year (2017); FY runs July to June. |
| `cutoff_month` / `fiscal_month` | Last month of a cumulative release in fiscal order, July = 1 ... June = 12. |
| `release_id`, `part` | Number after `_r` and the part number in the file name; meaning ASSUMPTION until verified. |
| `hs_level` | 0 country-total row, else 2/4/6/8. |
| `value_cum` | Cumulative US$ from 1 July to the cut-off, as released. |
| `value_period` | Difference of consecutive cumulative values; may cover several months (`span_months`). |
| `y` | Monthly US$ value, present only for resolved single months (`is_month`). |
| `span_months` | Months covered by `value_period`; 0 = month not covered by any release. |
| `is_filled_zero` | Cumulative zero before the series' first appearance in the FY. |
| `zero_filled` | Monthly zero inserted for a resolved month with no row (non-zero-lines ASSUMPTION). |
| `gap` | Series disappeared after first appearing in the FY; value left missing. |
| `revision_negative` | Period value below `-neg_tol` (later cumulative smaller than earlier). Kept. |
| `neg_cum`, `part_conflict`, `hs_chapter_odd`, `is_aggregate` | Cleaning flags (4.1 to 4.4). |
| `outlier_flag`, `ev_covid`, `ev_disruption_2024` | Robust outlier flag (trailing window) and event windows from config (ASSUMPTION dates). |
| `concordance_ambiguous` | Code involved in an HS split or merge (needs external concordance). |
| `eligible`, `demand_class` | History and zero-share rule; ADI/CV2 class (smooth, erratic, intermittent, lumpy). |
| `target_h{h}` | `log1p` of the value `h` months after the origin. |
| `data_version`, `run_id` | Data build stamp; model run stamp. |

### 8.3 Shapes to print and sanity checks
```python
# untested - run the profiling cells first
# Cell 8.1 - final audit (prints shapes, asserts invariants; expected values are NOT asserted because none are known)
def audit():
    print('inventory', pd.read_parquet(ROOT / 'interim' / 'inventory.parquet').shape)
    for panel in CFG['panel']['levels']:
        m = pd.read_parquet(ROOT / 'processed' / 'monthly' / f'{panel}.parquet')
        a = pd.read_parquet(ROOT / 'processed' / 'annual' / f'{panel}.parquet')
        print(f'{panel:12s} monthly {m.shape} series {m.series_id.nunique()} | annual {a.shape}')
        assert not m.duplicated(['series_id', 'ds']).any(), f'{panel}: duplicate (series, ds)'
        assert m.ds.is_monotonic_increasing or m.groupby('series_id').ds.apply(lambda s: s.is_monotonic_increasing).all()
        assert (m.ds.dt.day == 1).all()
        assert (m.loc[m.is_month, 'span_months'] == 1).all()
        assert m.loc[~m.is_month, 'y'].isna().all(), 'y must be NaN outside resolved months'
        assert not np.isinf(m.y.dropna()).any()
    # additivity: total = sum of countries for resolved months (tolerance 1 US$ per country as rounding allowance)
    t = pd.read_parquet(ROOT / 'processed' / 'monthly' / 'total.parquet').set_index('ds').y
    c = pd.read_parquet(ROOT / 'processed' / 'monthly' / 'country.parquet').groupby('ds').y.sum(min_count=1)
    j = pd.concat([t, c], axis=1, keys=['total', 'sum_countries']).dropna()
    gap = (j.total - j.sum_countries).abs()
    print('total vs sum of countries: months', len(j), 'max abs gap', float(gap.max()))
    # annual total = last cumulative value; FY coverage
    fc = pd.read_parquet(ROOT / 'processed' / 'forecasting' / 'fc_monthly_total.parquet')
    print('fc_monthly_total', fc.shape, '| feature NaN share (top 5):'); print(fc.isna().mean().sort_values(ascending=False).head(5).round(3).to_string())
    man = json.load(open(ROOT / 'processed' / 'forecasting' / 'feature_manifest_total.json'))
    assert not set(man['feature_cols']) & set(man['target_cols']), 'target in feature list'
    mfiles = sorted(MARTS.glob('*.parquet')); print('marts:', [(p.name, round(p.stat().st_size / 1e6, 1)) for p in mfiles])
    for name, cols in MART_COLS.items():
        for p in MARTS.glob(f'{name}*.parquet'):
            assert list(pd.read_parquet(p).columns) == cols, f'{p.name} schema drift'
    print('audit passed')
audit()
```
Additional checks to do by hand and record in `reports/profile_notes.md`: the number of files parsed versus 229; the fraction of (FY, cut-off) pairs that are resolved months; the share of `revision_negative` months; the count of codes flagged `hs_chapter_odd`; the countries flagged as aggregates; HS-code births/deaths at FY boundaries (concordance need); whether `Country Summary` totals agree with `Country Details`.

### 8.4 Definition of done
- [ ] Inventory parses all 229 spreadsheets (zero `ERROR:` rows); `.jpg` flagged excluded.
- [ ] Coverage matrix and release/part profile saved; **decision table (2.6) filled in and the frequency decision (monthly versus annual) written down with its evidence**.
- [ ] One `.xls` and one `.xlsx` profiled; layout differences recorded; parser passes on a sample of every FY.
- [ ] Parse failures = 0 or each failure has a documented reader or exclusion.
- [ ] Validation report saved; failing checks understood (missing lines versus parser bug).
- [ ] Release/part rule confirmed (or replaced) and revision summary produced.
- [ ] `country_map.csv` reviewed (aggregates, invalid ISO, regions); `dim_country`, `dim_hs` built; no orphan HS parents (or explained).
- [ ] De-cumulation test (100, 160, 150) passes; negative and gap shares reported.
- [ ] Monthly and annual panels for all configured levels; audit passes (no duplicates, additivity gap understood).
- [ ] Summing matrix built and coherence check reviewed; residual-child decision made.
- [ ] Nowcast dataset built; leakage check passed.
- [ ] `fc_monthly_*` / `fc_annual_*`, feature manifests, eligibility, splits written; leak test passes; metric helper reproduces the worked example.
- [ ] Clustering matrices and k-selection tables written; unclustered entities labelled.
- [ ] External covariates sourced and documented, or explicitly omitted.
- [ ] Marts written within the size limit with schema check; `manifest.json` carries `data_version`.
- [ ] `config.yaml`, `requirements_frozen.txt`, run manifest and data hash saved to `reports/`.
- [ ] EPB terms of use checked before any public release of derived data (not verified).

---

## 9. Colab runbook

### 9.1 Notebooks and cells (run in order; each is resumable)
| Notebook | Cells (sections) | Writes | Expected RAM / time (ASSUMPTION, replace with measured values) |
|---|---|---|---|
| `N00_setup` | 1.1 to 1.3 | folders, config, frozen requirements | seconds; low RAM |
| `N01_inventory` | 2.1 to 2.3 (profiling), decision table | `inventory.parquet`, coverage | hashing 421 MB takes minutes at most; low RAM |
| `N02_parse` | 3.1 to 3.4 | per-file parsed + validation + logs | the long step: dominated by reading about 229 workbooks (`.xlsx` via openpyxl is slower than `.xls`); expect tens of minutes to hours; one workbook in RAM at a time |
| `N03_clean` | 4.0 to 4.6 | `interim/clean/`, counts, revisions, country review | one FY in RAM at a time; moderate |
| `N04_panels` | 5.1 to 5.4 | cum, monthly, annual panels, dims | the grid for `country_hs4` is the RAM risk; block by series hash if it exceeds about 8 GB |
| `N05_hierarchy_nowcast` | 5.5, 5.6 | `S`, tags, nowcast dataset | moderate |
| `N06_training_tables` | 6.1 to 6.7 | features, manifests, splits, windows, cluster matrices | feature wide frames: restrict to eligible series; moderate to high |
| `N07_models` (later) | baselines, GBM, nowcast, reconciliation | `eval_*`, `forecasts`, models | outside this file |
| `N08_explain_segments` (later) | SHAP, final clusters | `mart_explain`, `segments_*` | outside this file |
| `N09_marts` | 7.1 to 7.4, 8.1 | `marts/`, manifest, audit | low |

Free Colab sessions have limited RAM (about 12 GB as stated in the brief), disconnect when idle and cap run time; hence Drive-backed checkpoints and one-unit-at-a-time processing.

### 9.2 Failure handling
- **Disconnect or timeout:** re-run from the first cell of the notebook; steps skip finished units (parsed files, FY outputs, panels).
- **A workbook fails to parse:** the loop logs and continues; open the file in profiling (2.5), adapt `parse_country_details` or add a layout-specific reader, then `run_parse(inv)` again (only the failures re-run).
- **Out of memory:** process by FY (already), by series hash for the grid, restrict panels to eligible series, cast to `float32`, delete frames with `del` and call `gc.collect()`.
- **Unmapped month label:** `inventory` assertion fails with the file name; extend `BN_STEMS`; never drop silently.
- **Validation failures widespread:** do not proceed to modelling levels deeper than the last level that passes; record it in the paper's limitations.
- **Drive quota or slow I/O:** keep `LOCAL_RAW` on local disk and write outputs to Drive only per unit.

### 9.3 Reproducibility record
```python
# untested - run the profiling cells first
# Cell 9.1 - run manifest and data hash
def dataset_hash(paths):
    h = hashlib.sha256()
    for p in sorted(paths):
        h.update(str(p.relative_to(ROOT)).encode()); h.update(sha256_file(p).encode())
    return h.hexdigest()
import platform
manifest = dict(
    data_version=DATA_VERSION, config_hash=CFG_HASH, seed=SEED,
    raw_inventory_hash=hashlib.sha256(''.join(sorted(inv.sha256)).encode()).hexdigest(),
    processed_hash=dataset_hash(list((ROOT / 'processed').rglob('*.parquet'))),
    python=platform.python_version(), pandas=pd.__version__, numpy=np.__version__, pyarrow=pyarrow.__version__,
    xlrd=xlrd.__version__, openpyxl=openpyxl.__version__,
    n_files=int(len(inv)), n_parsed=int(len(list(PARSED.glob('*.parquet')))),
    built=pd.Timestamp.now().isoformat())
(ROOT / 'reports' / f'run_manifest_{DATA_VERSION}.json').write_text(json.dumps(manifest, indent=2))
print(json.dumps(manifest, indent=2))
```
Keep the code in Git (`code/`, `configs/`, without data), record the Git commit hash next to the manifest, and save one copy of `config.yaml` per run.

---

## 10. Risks and assumptions

| # | Assumption / risk | How to test | Fallback |
|---|---|---|---|
| 1 | Old `.xls` files use the same sheet names and A:B layout as the inspected `.xlsx` | Cell 2.3 on first, last and several `.xls` files; parse log | Layout-specific reader with the same 12-column output; exclude unparseable FYs and report |
| 2 | Label format `CODE: description`, optional space; HS codes only 2/4/6/8 digits; country codes 2 letters | `unmatched_labels` count in validation; profiling unmatched list | Extend `LABEL_RE`; log odd labels; per-FY rules |
| 3 | Files are cumulative from 1 July (all periods start in July) | `non_july_start` flag; cut-offs per FY; monotone check of `value_cum` | Treat non-cumulative files separately; no de-cumulation for them |
| 4 | Meaning of `r` numbers and parts `_01`..`_06` (split vs duplicate vs different content) | Cell 2.2 (ids and parts per cut-off), key-overlap check between parts of one release | Union / dedupe / select one part per Section 2.6; ask EPB if possible |
| 5 | Latest release id wins for repeated periods | Compare superseded and winning releases (revision summary); look at how ids relate to dates | `first_release_wins` or `keep_all_vintages` (config) |
| 6 | Absent line means zero (only non-zero lines listed) | Children-sum equals parent for most files (3.3) | Mark `uncertain_zero`; do not zero-fill; drop such months from models |
| 7 | Values rounded to 2 decimals; tolerance suffices | Compare `Country Details` with the `8 Digit` sheet sums; failing-check sizes | Widen tolerance; use `8 Digit` sheet values |
| 8 | `Country Summary` is misaligned or unreliable | Compare totals with level-0 rows on several files | Ignore it (default); rely on `Country Details` |
| 9 | Aggregates or regions are among country rows | Country review (4.4), name patterns, totals gap in additivity audit | Remove flagged rows from the bottom level; keep a side table |
| 10 | Monthly cut-offs exist for most FYs (monthly modelling possible) | Coverage matrix; share of `is_month` | Annual model plus nowcast checkpoints (implementation_plan.md Step 4.2 option A); block-spread sensitivity only |
| 11 | Negative differences are revisions, not errors | Share of `revision_negative`; revision summary by cut-off | Keep flagged; mask in a sensitivity run; model cumulative-consistent values |
| 12 | HS edition changes cause product breaks (HS2012/2017/2022 assumed) | Codes born/dying at FY boundaries; concordance files | Use concordance groups (6.1/4.5) or model at HS-2/HS-4 only |
| 13 | HS-8 histories are unstable | Count HS-8 codes present in all FYs | Explorer-only use of HS-8 |
| 14 | Quantity is not available | Profiling of extra columns (2.5) | Value-only analysis; list as limitation |
| 15 | External covariates (BDT/USD, partner GDP, prices) can be sourced and aligned | Download, check coverage and units, document source and date | Run without covariates (they are optional features) |
| 16 | Event windows (2020 shock, 2024 disruption) | Inspect aggregate series around the dates | Adjust config dates; event dummies only |
| 17 | RAM suffices for `country_hs4` grid | Watch RAM during N04 | Block by series hash; restrict to eligible series |
| 18 | Colab sessions persist enough to finish `N02` | Resume behaviour of the loop | Re-run; checkpoint per file |
| 19 | Zip upload can garble Bengali file names | Inventory shows parse errors or odd names | Upload folder directly (Drive for desktop) |
| 20 | Hosted dashboard memory/file limits (about 1 GB, 100 MB per GitHub file) are as remembered | Check provider documentation before deployment | Smaller marts; DuckDB; local demo |
| 21 | EPB data may be redistributed in derived form | Read EPB terms of use | Publish code and aggregates only after checking; keep raw private |
| 22 | The 16 FYs give enough rolling origins | Count folds in `splits_*` | Pooled evaluation across series; report limitation |
