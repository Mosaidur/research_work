# Dataset Preprocessing Plan (Google Colab): EPB Country-Wise Export Files to a Training-Ready Table

Paper 3: A Predictive Analytics Framework for Identifying High-Growth Export Products in Bangladesh Using Product-Level Trade Data.
Companion files in this folder: `implementation_plan.md`, `research_plan.md`. Project-level plan: `C:\Resreach\IMPLEMENTATION_PLAN.md`.

## How to read this document

- **Verified facts** are only those established by file names and by one inspected .xlsx (listed in 0.2). Everything else is labelled **ASSUMPTION** and has a test in Section 2 or Section 9.
- **No code in this file has been executed.** Python is not installed on the author's PC. Every code block is labelled "untested - run the profiling cells first". Run Section 2 (profiling) before Sections 3 to 6, read the printed output, and apply the decision table in 2.5 before trusting any parser.
- **No results are claimed.** Worked examples are hypothetical and labelled so. Counts such as "number of origins" are arithmetic on an assumed set of years and must be recomputed by the code.
- Notation: `fy` is the fiscal-year START year as an integer (FY2017-18 = 2017). `cutoff_month` is the calendar month (1..12) in which a cumulative July-start release ends. `fiscal_month` = (cutoff_month - 7) mod 12 + 1 (July = 1, June = 12). `h` = forward horizon in years, `t` = forecast origin (a fiscal year).
- Parameter names follow `implementation_plan.md`: `g*` (absolute growth threshold), `q` (top share), `B_min` (minimum base value), `h`, `c*` (consistency), `L` (minimum history).

---

## 0. Purpose, inputs, outputs, flow

### 0.1 Purpose

Turn 229 raw EPB Excel files (plus one screenshot to exclude) into:

1. a clean long table (country x HS product x fiscal year),
2. a product x fiscal-year panel at HS-6 (main) and HS-8 (robustness) with market-breadth fields,
3. a leakage-safe training table with growth labels (YoY, CAGR, consistency, high-growth classes) and features computed only from data up to the forecast origin,
4. fold definitions and ranking-format data for Random Forest, Gradient Boosting, XGBoost and LightGBM, plus baselines.

### 0.2 Verified facts (everything else is an assumption)

- 230 files in `C:\Resreach\data\raw`: 131 .xls (binary), 98 .xlsx, 1 .jpg (screenshot, excluded). About 421 MB.
- File-name pattern: `<FY short>_<FY long>[-](<period>)_r<report id>_<NN part>_Country_Wise_Export_Goods[...]`, Bengali month names with spelling variants (জানুয়ারী/জানুয়ারি, ফ্রেবুয়ারি/ফেব্রুয়ারি, stray '্', trailing '-', a few English such as 'July-April').
- Files per FY (names only): 2010-11: 1; 2011-12: 12; 2012-13: 12; 2013-14: 1; 2014-15: 12; 2015-16: 72 (12 periods x 6 parts); 2016-17: 12; 2017-18: 12; 2018-19: 13; 2019-20: 12; 2020-21: 12; 2021-22: 12; 2022-23: 5; 2023-24: 12; 2024-25: 12; 2025-26: 13; 2026-27: 4. .xls up to FY2018-19, .xlsx afterwards.
- One .xlsx inspected (2017-18, Jul-Oct, r167_01): sheets `Country Details`, `Country Summary`, `2 Digit`, `4 Digit`, `6 Digit`, `8 Digit`. `Country Details` has 28,658 rows and only columns A:B. A1 = 'Value US$'. B3 holds a header-like string ('AE:UNITED ARAB EMIRATES'). From row 4, column A is a label and B the US$ value: country row (country total), then HS chapter (2), heading (4), subheading (6), tariff line (8) rows, then the next country; last row 'Total'. Label format `CODE: description`, with inconsistent spacing after the colon. Level is the code length (2 letters = country). The `8 Digit` sheet has unrounded floats per country; `Country Details` is rounded to 2 decimals. `Country Summary` (183 rows) looked misaligned in that file ('AF:AFGHANISTAN' showed the UAE total), so it is not used.
- NOT verified: old .xls layout; meaning of r-numbers and parts _01.._06; whether a period appears in several files; monthly figures; quantity; HS edition per year; aggregate or regional rows among countries; whether all values are US$.

### 0.3 What the file names imply for the series length (state this in the paper)

By file names alone, a July-June (fiscal_month 12, cutoff_month 6) release can be expected for FY2011-12 to FY2021-22 (11 years, assuming the single FY2013-14 file is the Jul-Jun release), FY2023-24 and FY2024-25: **about 13 complete fiscal years at most**, 14 if FY2025-26 turns out to be complete. FY2010-11 (1 file, probably Jul-Mar), FY2022-23 (5 files, probably Jul to Jul-Nov) and FY2026-27 (4 files) are partial or missing as full years.

Consequences (all to be confirmed by the profiling cells):

- Using `fy` start years: observed complete years would be 2011..2021, 2023, 2024 (13 values), with a **hole at 2022**.
- Year-over-year (YoY) pairs: (2011,2012) ... (2020,2021) = 10 pairs, plus (2023,2024) = 1 pair, **at most 11 YoY observations per product**. YoY across the hole is undefined.
- CAGR over a window with a hole is still defined if both endpoints are observed: n = end year - start year (calendar distance), not the number of observations. Example: 2021 to 2023 gives n = 2.
- Label design must be built for **few forecast origins** (computed in 6.7), so evaluation is a handful of cross-sections with many correlated products each. Metrics will be noisy; report per-origin results.

### 0.4 Outputs

| File (in `processed/` unless noted) | Content |
|---|---|
| `reports/inventory.csv` | One row per raw file with parsed FY, cutoff, release id, part, size, SHA-256, flags |
| `interim/<file_id>.parquet` | Per-file long table (Section 3) |
| `interim/core/core_<fy>_<cc>.parquet` | One (FY, cutoff) release after part concatenation, orphan repair, release resolution (levels 0 and 8 only) |
| `reports/fy_status.csv` | Per FY: complete / partial / missing, used by the panel |
| `long_clean_annual.parquet` | Cleaned annual (Jul-Jun) country x HS-8 x FY rows |
| `panel_hs6.parquet`, `panel_hs8.parquet` | Product x FY panel with value, market counts, flags |
| `train_hs6_h{h}.parquet` | Training-ready table (features at origin t, labels from t+1..t+h) |
| `folds_hs6_h{h}.json` | Expanding-window folds |
| `reports/*.csv`, `configs/config.yaml`, `reports/run_manifest.json` | Logs, config, hashes |

### 0.5 Flow

```
raw/*.xls, *.xlsx (229 files; .jpg excluded)
   |
   v  [2] inventory: parse FY / period / release id / part; sniff file type; SHA-256; coverage matrix
   v  [2] profiling: open ONE .xls and ONE .xlsx -> decision table
   |
   v  [3] parse each workbook (state machine: country -> HS 2/4/6/8) -> interim/<file_id>.parquet
   v  [3] per-file validation (children sums vs totals)
   |
   v  [4] per (FY, cutoff): concat parts -> repair orphan rows -> resolve repeated releases
   |        -> validate at release level -> keep levels 0 and 8   -> interim/core/
   v  [4] fy_status (complete / partial / missing) from cutoff-6 releases + checks
   |
   v  [4] annual rows only (cutoff 6, complete FYs): values/zeros/negatives, country harmonisation,
   |        HS hygiene, HS-edition concordance (HS-6 product families), outlier flags
   v  [5] panel: product x FY (value, n_markets, HHI, top share), observed vs unobserved years
   |
   v  [6] for each origin t and horizon h:
   |        features(t)  uses columns <= t ONLY
   |        labels(t,h)  uses V_t and V_(t+h); eligibility: V_t >= B_min, history >= L
   v  [6] expanding-window folds (train origins o with o+h <= test origin T), ranking groups
   |
   v  [7] train_hs6_h{h}.parquet + data dictionary + sanity checks  -->  models (separate step)
```

---

## 1. Colab setup

### 1.1 Why Colab, and the constraints

Python is not installed on the author's PC and pip may be blocked (see `Home_I_do.md` and `implementation_plan.md` Step 0). Colab gives Python, pandas and Parquet support without local installation. Constraints (ASSUMPTION about the free tier; check on the day): about 12 GB RAM, ephemeral local disk that is wiped when the runtime resets, sessions that disconnect after idle time, Drive mount is slow for many small reads. Therefore: **process file by file, write Parquet after each file, and skip files already done** (checkpointing).

### 1.2 Drive layout

```
MyDrive/paper3/
  raw/        # the 230 raw files (read-only by convention; do not edit)
  interim/    # per-file parquet, interim/core/ per release
  processed/  # panel_*.parquet, train_*.parquet
  reports/    # inventory.csv, parse_log.jsonl, validation reports, fy_status.csv, run_manifest.json
  code/       # optional: .py copies of the functions below
  configs/    # config.yaml, country_map.csv, hs_concordance.csv (external), deflator.csv (external, optional)
```

### 1.3 Uploading 421 MB (not via Git)

Do not put the raw files in the Git repository (size, and the EPB terms of use are not verified). Options, in order of preference:

1. Google Drive for Desktop: sync a local folder, then move `C:\Resreach\data\raw` into `paper3/raw`. File names keep their Unicode form.
2. Drive web interface: upload the folder (not a ZIP). A ZIP made on Windows can store non-ASCII names in a legacy encoding and break Bengali file names; if a ZIP is unavoidable, test-extract and compare the file count (must be 230) and sizes.
3. After upload, check in Colab: file count 230, total size about 421 MB, and that Bengali names print correctly (the inventory cell does this).

Copy to the local Colab disk before heavy reading (the Drive FUSE mount is slow for many files). Re-run the copy after every runtime reset:

```bash
# untested - run in a Colab cell (shell magic)
!mkdir -p /content/raw && rsync -a --info=progress2 "/content/drive/MyDrive/paper3/raw/" /content/raw/
!ls /content/raw | wc -l
!du -sh /content/raw
```

### 1.4 Mount, paths, packages, seeds, config

```python
# untested - run the profiling cells first
from google.colab import drive
drive.mount('/content/drive')

import os, re, json, math, random, hashlib, pathlib, unicodedata, warnings, datetime as dt
import numpy as np
import pandas as pd

ROOT = pathlib.Path('/content/drive/MyDrive/paper3')
DIRS = {k: ROOT / k for k in ['raw', 'interim', 'processed', 'reports', 'code', 'configs']}
for p in DIRS.values():
    p.mkdir(parents=True, exist_ok=True)
(DIRS['interim'] / 'core').mkdir(exist_ok=True)

RAW_LOCAL = pathlib.Path('/content/raw')          # local copy made in 1.3
RAW = RAW_LOCAL if RAW_LOCAL.exists() and any(RAW_LOCAL.iterdir()) else DIRS['raw']

SEED = 42
random.seed(SEED); np.random.seed(SEED)
os.environ['PYTHONHASHSEED'] = str(SEED)
pd.options.display.width = 200
pd.options.display.max_columns = 40
```

Packages. Colab usually ships pandas, numpy, scikit-learn, pyarrow and matplotlib (ASSUMPTION: verify with the version print). Install the rest:

```bash
# untested - run in a Colab cell
!pip -q install "xlrd>=2.0.1" openpyxl pyarrow xgboost lightgbm shap statsmodels pyyaml
```

`xlrd` 2.x reads only .xls (binary), which is exactly what is needed for the 131 old files; `openpyxl` reads .xlsx. Pinning: after the first fully successful run, execute the cell below and save its output as `configs/requirements_colab.txt`; on later sessions install from that file with `pip install -r`. Do not invent pins before that run.

```python
# untested - run the profiling cells first
import importlib, subprocess, sys
for m in ['pandas', 'numpy', 'pyarrow', 'xlrd', 'openpyxl', 'sklearn', 'xgboost', 'lightgbm', 'shap', 'statsmodels', 'matplotlib', 'scipy']:
    try:
        print(f'{m:12s}', importlib.import_module(m).__version__)
    except Exception as e:
        print(f'{m:12s}', 'MISSING', e)
print(sys.version)
freeze = subprocess.run([sys.executable, '-m', 'pip', 'freeze'], capture_output=True, text=True).stdout
(DIRS['configs'] / 'requirements_colab.txt').write_text(freeze, encoding='utf-8')
```

Central config (every threshold in one place; dumped to `configs/config.yaml`; see Section 8.3 for the field list):

```python
# untested - run the profiling cells first
import yaml
CFG = dict(
    seed=42,
    fy_convention='start_year',          # FY2017-18 -> 2017
    annual_cutoff_month=6,               # July-June release = full year (ASSUMPTION: confirm in profiling)
    complete_fy_override=None,           # e.g. [2011, 2012, ...] once fy_status is reviewed
    val_rel_tol=1e-4,                    # validation tolerance (relative)
    val_abs_tol_per_row=0.01,            # rounding to 2 decimals -> <= 0.005 per row; 0.01 used as margin
    release_rule='latest_release_id',    # ASSUMPTION: confirm in 4.2
    level_main='hs6', level_robust='hs8',
    non_modelling_chapters=['77', '98', '99'],   # ASSUMPTION: reserved/special chapters excluded from modelling, kept in totals
    rmg_chapters=['61', '62'],           # ASSUMPTION (garments); used for a robustness run only
    ed_of_fy=None,                       # fy -> HS edition, fill after churn analysis in 4.5
    # label and eligibility (reference configuration: choose BEFORE seeing model results)
    horizons=[1, 2, 3],
    h_ref=2,
    bmin_usd=5e5, bmin_grid=[1e5, 5e5, 1e6, 5e6],
    g_star=0.15, g_grid=[0.10, 0.15, 0.20],
    q_top=0.20,  q_grid=[0.10, 0.20, 0.30],
    c_star=None, c_grid=[None, 0.5, 0.6, 0.75],
    L=4, L_grid=[3, 4, 5],
    W=5,                                 # feature window length in years (calendar span)
    label_mode='rel',                    # 'abs' or 'rel'
    winsor=(0.01, 0.99),
    min_train_origins=3,
    outlier_z=4.0,
)
(DIRS['configs'] / 'config.yaml').write_text(yaml.safe_dump(CFG, allow_unicode=True), encoding='utf-8')
```

### 1.5 Checkpointing rules (apply everywhere)

- One output file per unit of work (per raw file, per release, per panel), written only after the unit finishes without error.
- Before doing a unit, check whether its output exists; if yes, skip.
- Append one JSON line per unit to `reports/parse_log.jsonl` (status, rows, seconds, error). A failure must never stop the loop.
- Save to Drive (not only `/content`). After a runtime reset, re-mount, re-copy raw (1.3), re-define functions (keep the code cells in a `code/` notebook or .py), and resume.

---

## 2. File inventory

### 2.1 Inventory code

What it does: lists files, normalises names to Unicode NFC, sniffs the real file type from the first bytes (a file named .xls could be OLE, HTML or xlsx; do not trust extensions), parses FY / period / release id / part, maps Bengali and English month names, computes SHA-256, and adds flags. Why: all later decisions (engine, which files are annual, which are duplicates) hang on this table.

Month map. Matching is by substring with the longest alternative first, because file names contain stray characters (a leading '্', a trailing '-'). The start month is the first month name found, the cutoff month the last one (period "জুলাই-অক্টোবর" = July to October). Keys are normalised to NFC at run time so the composed and decomposed forms of 'য়' both match; the final self-check prints any unmapped period so that missing variants are added rather than silently lost.

```python
# untested - run the profiling cells first
def nfc(s: str) -> str:
    """Unicode NFC; drop zero-width joiner/non-joiner that appear in some Bengali strings."""
    s = unicodedata.normalize('NFC', s)
    return s.replace('\u200c', '').replace('\u200d', '')

_MONTH_SRC = {
    # month number: list of spellings (Bengali variants first, then English)
    7:  ['জুলাই', 'july', 'jul'],
    8:  ['আগস্ট', 'আগষ্ট', 'august', 'aug'],
    9:  ['সেপ্টেম্বর', 'সেপ্টেমবর', 'september', 'sept', 'sep'],
    10: ['অক্টোবর', 'অক্টোবর', 'october', 'oct'],
    11: ['নভেম্বর', 'নভেমবর', 'november', 'nov'],
    12: ['ডিসেম্বর', 'ডিসেমবর', 'december', 'dec'],
    1:  ['জানুয়ারি', 'জানুয়ারী', 'জানুআরি', 'january', 'jan'],
    2:  ['ফেব্রুয়ারি', 'ফেব্রুয়ারী', 'ফ্রেবুয়ারি', 'ফ্রেবুয়ারী', 'ফেব্রয়ারি', 'february', 'feb'],
    3:  ['মার্চ', 'march', 'mar'],
    4:  ['এপ্রিল', 'april', 'apr'],
    5:  ['মে', 'may'],
    6:  ['জুন', 'june', 'jun'],
}
MONTHS = {nfc(sp).lower(): m for m, sps in _MONTH_SRC.items() for sp in sps}
_MONTH_RE = re.compile('|'.join(sorted((re.escape(k) for k in MONTHS), key=len, reverse=True)))

def period_to_months(period: str):
    """'জুলাই-অক্টোবর' -> (7, 10); 'July-April' -> (7, 4); single month -> (m, m); unknown -> (None, None)."""
    p = nfc(period).lower()
    hits = [(m.start(), MONTHS[m.group(0)]) for m in _MONTH_RE.finditer(p)]
    if not hits:
        return None, None
    return hits[0][1], hits[-1][1]

# pattern: <FY short>_<FY long>[-](<period>)_r<id>_<part>_...
FN = re.compile(
    r'^(?P<fy_short>\d{4}-\d{2})_(?P<fy_long>\d{4}-\d{4})[-\s]*\((?P<period>[^)]*)\)_r(?P<rid>\d+)_(?P<part>\d+)_',
    re.UNICODE)

def sniff(path) -> str:
    with open(path, 'rb') as f:
        h = f.read(8)
    if h == bytes.fromhex('D0CF11E0A1B11AE1'): return 'ole'      # binary .xls
    if h[:4] == b'PK\x03\x04':                  return 'zip'      # .xlsx
    if h[:3] == b'\xff\xd8\xff':                return 'jpeg'
    if h[:5].lower() in (b'<html', b'<?xml', b'<!doc'): return 'html_or_xml'
    return 'unknown'

def sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(chunk), b''):
            h.update(b)
    return h.hexdigest()

def build_inventory(raw_dir, with_hash=True) -> pd.DataFrame:
    recs = []
    for p in sorted(pathlib.Path(raw_dir).iterdir(), key=lambda q: nfc(q.name)):
        if not p.is_file():
            continue
        name, ext = nfc(p.name), p.suffix.lower()
        rec = dict(file_name=name, ext=ext, size_mb=round(p.stat().st_size / 2**20, 3), path=str(p),
                   magic=sniff(p), kind='data', reason='')
        if ext not in ('.xls', '.xlsx'):
            rec.update(kind='excluded', reason=f'extension {ext} (not a data workbook)')
            recs.append(rec); continue
        m = FN.match(name)
        if 'country_wise_export_goods' not in name.lower() or not m:
            rec.update(kind='unparsed', reason='file name does not match pattern'); recs.append(rec); continue
        s, e = period_to_months(m['period'])
        rec.update(fy_short=m['fy_short'], fy_long=m['fy_long'], fy=int(m['fy_long'][:4]),
                   period_raw=nfc(m['period']), start_month=s, cutoff_month=e,
                   release_id=int(m['rid']), part=int(m['part']),
                   engine={'ole': 'xlrd', 'zip': 'openpyxl'}.get(rec['magic']))
        if with_hash:
            rec['sha256'] = sha256(p)
        recs.append(rec)
    inv = pd.DataFrame(recs)
    inv['file_id'] = (inv['sha256'].str[:12] if 'sha256' in inv else
                      pd.Series([f'F{i:03d}' for i in range(len(inv))]))
    inv['fiscal_month'] = ((inv['cutoff_month'] - 7) % 12 + 1)
    # flags
    d = inv['kind'].eq('data')
    inv['flag_unmapped_period'] = d & inv['cutoff_month'].isna()
    inv['flag_start_not_july'] = d & inv['start_month'].notna() & inv['start_month'].ne(7)
    inv['flag_fy_inconsistent'] = d & (inv['fy_short'].str[:4] != inv['fy_long'].str[:4])
    inv['flag_ext_magic_mismatch'] = d & (
        ((inv['ext'] == '.xls') & (inv['magic'] != 'ole')) | ((inv['ext'] == '.xlsx') & (inv['magic'] != 'zip')))
    key = ['fy', 'cutoff_month', 'release_id', 'part']
    inv['flag_dup_key'] = d & inv.duplicated(key, keep=False)
    inv['flag_dup_hash'] = d & inv.duplicated('sha256', keep=False) if 'sha256' in inv else False
    return inv

inv = build_inventory(RAW)
inv.to_csv(DIRS['reports'] / 'inventory.csv', index=False, encoding='utf-8-sig')
D = inv[inv.kind == 'data']

# ---- self-checks (read the printout; do not skip) ----
print('files total:', len(inv), '| data:', len(D), '| excluded:', (inv.kind == 'excluded').sum(),
      '| unparsed:', (inv.kind == 'unparsed').sum())
print('extensions:', inv.ext.value_counts().to_dict(), '| size MB:', round(inv.size_mb.sum(), 1))
print('magic vs ext mismatches:', int(inv.flag_ext_magic_mismatch.sum()))
print('unmapped periods:', inv.loc[inv.flag_unmapped_period, ['file_name', 'period_raw']].to_string())
print('start month not July:', inv.loc[inv.flag_start_not_july, ['file_name', 'period_raw']].to_string())
print('duplicate (fy,cutoff,rid,part):', int(inv.flag_dup_key.sum()), '| identical-content duplicates:', int(inv.flag_dup_hash.sum()))
assert len(inv) == 230, 'expected 230 files; check the upload'
```

### 2.2 Coverage matrix and gap flags

```python
# untested - run the profiling cells first
FM = list(range(1, 13))
fm_label = {1: 'Jul', 2: 'Aug', 3: 'Sep', 4: 'Oct', 5: 'Nov', 6: 'Dec', 7: 'Jan', 8: 'Feb', 9: 'Mar', 10: 'Apr', 11: 'May', 12: 'Jun'}

def cov(values, agg):
    t = D.pivot_table(index='fy', columns='fiscal_month', values=values, aggfunc=agg, fill_value=0)
    return t.reindex(columns=FM, fill_value=0).rename(columns=fm_label)

print('FILES per (FY x cutoff):');          print(cov('file_id', 'count'))
print('DISTINCT release ids per cell:');    print(cov('release_id', 'nunique'))
print('DISTINCT parts per cell:');          print(cov('part', 'nunique'))

annual = (D[D.cutoff_month == CFG['annual_cutoff_month']]
          .groupby('fy').agg(n_files=('file_id', 'count'), rids=('release_id', lambda s: sorted(set(s))),
                             parts=('part', lambda s: sorted(set(s)))))
print('Jul-Jun candidates by FY:'); print(annual)
all_fy = sorted(D.fy.dropna().unique())
print('FY with NO Jul-Jun file name:', [y for y in all_fy if y not in annual.index])
# first-pass gap list
gap_rows = []
for y in all_fy:
    present = set(D.loc[D.fy == y, 'fiscal_month'].dropna().astype(int))
    missing = [fm_label[m] for m in FM if m not in present]
    if missing:
        gap_rows.append((y, len(present), ','.join(missing)))
print(pd.DataFrame(gap_rows, columns=['fy', 'n_cutoffs_present', 'missing_cutoffs']))
```

What to look for: FY2015-16 should show 12 cutoffs with several parts each; FY2022-23 should stop at Jul-Nov; FY2010-11 and FY2013-14 have a single file whose cutoff must be confirmed by the totals check in 4.6 (a file name is not proof that the content is Jul-Jun). Files flagged `flag_dup_key` or `flag_dup_hash` are handled in 4.2.

### 2.3 Profiling cell: open ONE .xls and ONE .xlsx

This cell confirms the unverified facts. Run it first and **read the printed output** before writing any parser changes.

```python
# untested - run the profiling cells first
def profile_one(path, engine, head=8, tail=3):
    print('=' * 100); print(path, '| engine:', engine)
    xl = pd.ExcelFile(path, engine=engine)
    print('sheets:', xl.sheet_names)
    for sn in xl.sheet_names:
        df = xl.parse(sn, header=None)
        print('-' * 80); print(f'sheet {sn!r}: shape={df.shape}, non-null per column={df.notna().sum().tolist()[:8]}')
        print(df.head(head).to_string(max_colwidth=45))
        print('... tail:'); print(df.tail(tail).to_string(max_colwidth=45))

# one old .xls (earliest year) and one mid-era .xls, then one .xlsx
xls_rows  = D[D.ext == '.xls'].sort_values(['fy', 'cutoff_month', 'release_id', 'part'])
xlsx_rows = D[D.ext == '.xlsx'].sort_values(['fy', 'cutoff_month', 'release_id', 'part'])
profile_one(xls_rows.iloc[0].path, 'xlrd')
profile_one(xls_rows[xls_rows.fy == 2015].iloc[0].path, 'xlrd')     # FY2015-16, multi-part era
profile_one(xlsx_rows.iloc[0].path, 'openpyxl')
```

Questions the printout must answer (write the answers into `reports/profile_notes.md` by hand):

1. Does the .xls have the sheet `Country Details` with the same A:B label/value layout? Are there other sheets, and are they different?
2. Is the row count in `Country Details` close to 65,536 (the maximum rows of the binary .xls format)? If yes, large releases must have been split into parts (see 4.2).
3. Where does a part begin: at a country boundary, or mid-country? (Look at the first rows of `_02` vs the last rows of `_01`: a first row that is an HS row and not a country row means the country block straddles two parts.)
4. Is the period or FY written anywhere inside the workbook (title cell, other sheet)? If yes, parse it and compare with the file name.
5. Is the value column US$ everywhere? Any quantity column?

Second profiling pass after Section 3 is written: compare, for the same (FY, cutoff), the country sets of files with different `release_id` or `part` (code in 4.2).

### 2.4 Cross-check sample for the `8 Digit` sheet (optional)

For one .xlsx, compare the country totals computed from `Country Details` with the totals computed from the `8 Digit` sheet (unrounded). Differences should be of the order of rounding only. If they are not, document which sheet is trusted. (Layout of the `8 Digit` sheet beyond "per country, 8-digit rows, unrounded floats" is not verified; read it with `header=None` first.)

### 2.5 Decision table: if profiling shows X, then Y

| Profiling shows (X) | Then (Y) |
|---|---|
| Old .xls has `Country Details` with labels in A and values in B | Reuse the parser from Section 3 unchanged |
| Old .xls sheet names differ (for example 'Country Wise Details') | Add the name to `SHEET_ALIASES` in 3.1 |
| Old .xls has the code in one column and the description in another, or values in column C or later | Do not patch the regex; write a second layout function (`parse_layout_B`) returning the same long-table schema; choose by era in `parse_file` |
| `magic` is `html_or_xml` for some .xls | Such a file is not binary Excel; read with `pd.read_html` or an XML parser; add a branch in `iter_rows` |
| `ext` .xls but `magic` 'zip' (or the reverse) | Use the engine from `magic` (already stored in `inv.engine`), not from the extension |
| Row count in `Country Details` near 65,536 and parts exist | Parts are probably splits; concatenate parts of one release (4.2), expect orphan rows at the top of continuation parts and repair them |
| Part n starts with an HS row (no country row) | Orphan rows: repair by carrying the last country of part n-1 (4.2 `repair_orphans`); validate at release level, not per file |
| Same (FY, cutoff) has several release ids with the SAME country set | Release ids are revisions or re-issues; apply the release rule in 4.2 and quantify revisions |
| Same (FY, cutoff) has several release ids with DISJOINT country sets | Release ids are splits; concatenate (no revision logic) |
| Identical SHA-256 for two files | Exact duplicates; keep one |
| 8-digit sums do not equal country totals beyond tolerance for many countries | Check for missing parts first, then for tariff lines absent from the sheet; do not use the file for the panel until explained |
| Jul-Jun file total smaller than the Jul-May total of the same FY | The cutoff in the name is wrong or a release was revised downwards; treat the FY as partial until explained (4.6) |
| FY2022-23 has no cutoff-6 file | Annual value NaN, `year_observed=False`; windows crossing it are gap-aware (4.6, 6.2) |
| FY2025-26 has a Jul-Jun release that passes validation | Treat as complete: 14 years (set in `complete_fy_override` or let `fy_status` decide) |
| A quantity column exists | Out of scope for the first version; record it for future unit-value work |
| Values are not US$ or are in thousands | Stop and rescale with a documented factor before anything else |
| HS labels of length other than 2/4/6/8 appear (for example 10) | Extend the regex in 3.1 and the level logic |
| Country labels not 2 letters | Extend the country pattern, and inspect which codes are aggregates |

---

## 3. Parsing to a long table

### 3.1 Target schema

`[fy, cutoff_month, release_id, part, source_file, country_iso2, country_name, hs_level, hs_code, description, value_usd, row_order]` plus `file_id`.

- `hs_level` is 0 for the country-total row (hs_code = ''), and 2, 4, 6 or 8 for HS rows.
- `row_order` is the zero-based row index in the sheet; it is needed to repair parts and to keep the original order.
- Keep `hs_code` as a string (leading zeros: chapters 01 to 09 would be lost as integers).

### 3.2 Parser (state machine)

Logic: read column A (label) and B (value) row by row. A country row (2 letters) sets the current country and records its total; HS rows (2/4/6/8 digits) are attached to the current country; `Total` is stored as the grand total and skipped; all other rows (A1 'Value US$', the B3 pivot-style string row) fail the regex and are skipped but counted. The regex allows an optional space after the colon (`03061700:Other shrimps` and `03038990: Other fish`). Rows seen before any country row (possible in continuation parts) are kept with country NaN and flagged as orphans, not discarded.

```python
# untested - run the profiling cells first
import time, traceback

SHEET_ALIASES = ['country details']          # compared after strip().lower(); extend per decision table

LABEL = re.compile(r'^\s*(?P<code>[A-Za-z]{2}|\d{8}|\d{6}|\d{4}|\d{2})\s*:\s*(?P<desc>.*?)\s*$', re.S)

def to_num(v):
    if v is None or v == '':
        return np.nan
    if isinstance(v, bool):
        return np.nan
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).replace(',', '').strip()
    try:
        return float(s)
    except ValueError:
        return np.nan

def resolve_sheet(names):
    for n in names:
        if n.strip().lower() in SHEET_ALIASES:
            return n
    raise KeyError(f'no Country Details sheet among {names}')

def iter_rows(path, engine, ncols=2):
    """Yield (A, B) tuples from the Country Details sheet. Streaming for xlsx, row access for xls."""
    if engine == 'openpyxl':
        import openpyxl
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        try:
            ws = wb[resolve_sheet(wb.sheetnames)]
            try:
                ws.reset_dimensions()          # guard against a wrong <dimension> tag in read-only mode
            except Exception:
                pass
            for row in ws.iter_rows(min_col=1, max_col=ncols, values_only=True):
                row = tuple(row) + (None,) * (ncols - len(row))
                yield row
        finally:
            wb.close()
    elif engine == 'xlrd':
        import xlrd
        wb = xlrd.open_workbook(path, on_demand=True)
        try:
            sh = wb.sheet_by_name(resolve_sheet(wb.sheet_names()))
            for r in range(sh.nrows):
                vals = tuple(sh.row_values(r, 0, ncols))
                yield vals + (None,) * (ncols - len(vals))
        finally:
            wb.release_resources()
    else:
        raise ValueError(f'unsupported engine {engine!r}')

LONG_COLS = ['fy', 'cutoff_month', 'release_id', 'part', 'source_file', 'country_iso2', 'country_name',
             'hs_level', 'hs_code', 'description', 'value_usd', 'row_order']

def parse_file(meta: pd.Series):
    """Parse ONE workbook. Returns (DataFrame in LONG_COLS + file_id, info dict)."""
    t0 = time.time()
    country = cname = None
    rows, unparsed = [], []
    grand = np.nan
    n_numeric_a = n_orphans = 0
    for i, (a, b) in enumerate(iter_rows(meta['path'], meta['engine'])):
        if isinstance(a, (int, float)) and not (isinstance(a, float) and math.isnan(a)):
            n_numeric_a += 1                        # a numeric label in column A would mean a different layout
            continue
        if not isinstance(a, str):
            continue
        s = nfc(a).strip()
        if not s:
            continue
        if s.lower() == 'total':
            grand = to_num(b); continue
        m = LABEL.match(s)
        if not m:
            if i > 5:                               # first rows are headers by design; report only later rows
                unparsed.append((i, s[:60]))
            continue
        code, desc = m['code'], re.sub(r'\s+', ' ', m['desc'])
        val = to_num(b)
        if code.isalpha():
            country, cname = code.upper(), desc
            rows.append((country, cname, 0, '', desc, val, i))
        else:
            if country is None:
                n_orphans += 1
            rows.append((country, cname, len(code), code, desc, val, i))
    df = pd.DataFrame(rows, columns=['country_iso2', 'country_name', 'hs_level', 'hs_code',
                                     'description', 'value_usd', 'row_order'])
    df.insert(0, 'fy', int(meta['fy']));                       df.insert(1, 'cutoff_month', int(meta['cutoff_month']))
    df.insert(2, 'release_id', int(meta['release_id']));       df.insert(3, 'part', int(meta['part']))
    df.insert(4, 'source_file', meta['file_name'])
    df['hs_level'] = df['hs_level'].astype('int8')
    df['file_id'] = meta['file_id']
    info = dict(file_id=meta['file_id'], file=meta['file_name'], rows=len(df), n_countries=int((df.hs_level == 0).sum()),
                grand_total=grand, n_unparsed=len(unparsed), unparsed_sample=unparsed[:5], n_numeric_a=n_numeric_a,
                n_orphans=n_orphans, n_nan_value=int(df.value_usd.isna().sum()), seconds=round(time.time() - t0, 1))
    return df, info
```

### 3.3 Per-file validation

What: (a) the sum of 8-digit rows of each country equals the country total, (b) the sum of chapter (2-digit) rows equals the country total, (c) each level equals the sum of its children (8 to 6, 6 to 4, 4 to 2), (d) the sum of country totals equals the `Total` row. Why: this is the only internal check that the state machine attached rows to the right country and that no part is missing. Tolerance: values in `Country Details` are rounded to 2 decimals, so each row can be off by 0.005; the tolerance for a sum of n rows is therefore `max(rel_tol * |total|, abs_tol_per_row * n + 0.01)`.

```python
# untested - run the profiling cells first
def _cmp(parent, child, rel_tol, abs_tol_row):
    t = pd.concat([parent.rename('parent'), child['sum'].rename('child'), child['n'].rename('n')], axis=1)
    t['diff'] = t['child'] - t['parent']
    t['tol'] = np.maximum(rel_tol * t['parent'].abs(), abs_tol_row * t['n'].fillna(0) + 0.01)
    bad = t[(t['diff'].abs() > t['tol']) | t['child'].isna() | t['parent'].isna()]
    return t, bad

def validate(df, grand=np.nan, rel_tol=CFG['val_rel_tol'], abs_tol_row=CFG['val_abs_tol_per_row']):
    """Works on a per-file frame or on a concatenated release. Returns (summary dict, failures DataFrame)."""
    d = df[df.country_iso2.notna()]
    c0 = d[d.hs_level == 0]
    out = dict(n_country_rows=len(c0), dup_country_rows=int(c0.country_iso2.duplicated().sum()))
    ctot = c0.groupby('country_iso2').value_usd.sum()
    fails = []
    for lvl in (2, 8):
        g = d[d.hs_level == lvl].groupby('country_iso2').value_usd.agg(['sum', 'size']).rename(columns={'size': 'n'})
        t, bad = _cmp(ctot, g, rel_tol, abs_tol_row)
        out[f'countries_bad_vs_L{lvl}'] = len(bad)
        out[f'rel_gap_L{lvl}'] = float((t['diff'].abs().sum()) / max(ctot.abs().sum(), 1))
        if len(bad):
            fails.append(bad.assign(check=f'country_total_vs_L{lvl}').reset_index())
    for child, parent in [(8, 6), (6, 4), (4, 2)]:
        ch = d[d.hs_level == child].assign(pk=lambda x: x.hs_code.str[:parent])
        pa = d[d.hs_level == parent].assign(pk=lambda x: x.hs_code)
        g = ch.groupby(['country_iso2', 'pk']).value_usd.agg(['sum', 'size']).rename(columns={'size': 'n'})
        p = pa.groupby(['country_iso2', 'pk']).value_usd.sum()
        t, bad = _cmp(p, g, rel_tol, abs_tol_row)
        out[f'parents_bad_L{parent}'] = len(bad); out[f'parents_total_L{parent}'] = len(p)
        if len(bad):
            fails.append(bad.assign(check=f'L{parent}_vs_L{child}').reset_index().rename(columns={'pk': 'hs_code'}))
    if not (isinstance(grand, float) and math.isnan(grand)):
        out['grand_gap'] = float(ctot.sum() - grand)
        out['grand_ok'] = bool(abs(out['grand_gap']) <= max(rel_tol * abs(grand), abs_tol_row * len(c0) + 0.01))
    out['ok'] = (out['dup_country_rows'] == 0 and out['countries_bad_vs_L8'] == 0 and out['countries_bad_vs_L2'] == 0
                 and out.get('parents_bad_L6', 0) == 0 and out.get('grand_ok', True))
    return out, (pd.concat(fails, ignore_index=True) if fails else pd.DataFrame())
```

Note: for a file that is only one part of a split release, the checks may fail for the country at the boundary. Per-file results are therefore diagnostic; the decision uses the release-level validation in 4.2.

### 3.4 Run on all files with checkpointing

```python
# untested - run the profiling cells first
PARSE_LOG = DIRS['reports'] / 'parse_log.jsonl'
VAL_FILE_DIR = DIRS['reports'] / 'validation_files'; VAL_FILE_DIR.mkdir(exist_ok=True)

def run_parse(inv, limit=None):
    todo = inv[(inv.kind == 'data') & inv.engine.notna() & inv.cutoff_month.notna()]
    n_done = n_fail = 0
    for _, meta in todo.iterrows():
        out = DIRS['interim'] / f"{meta['file_id']}.parquet"
        if out.exists():
            continue
        try:
            df, info = parse_file(meta)
            v, fails = validate(df, info['grand_total'])
            info.update({f'val_{k}': val for k, val in v.items()}); info['status'] = 'ok'
            df.to_parquet(out, index=False)
            if len(fails):
                fails.to_csv(VAL_FILE_DIR / f"{meta['file_id']}.csv", index=False)
            n_done += 1
        except Exception as e:
            info = dict(file_id=meta['file_id'], file=meta['file_name'], status='error', error=repr(e),
                        trace=traceback.format_exc()[-400:]); n_fail += 1
        with open(PARSE_LOG, 'a', encoding='utf-8') as f:
            f.write(json.dumps(info, ensure_ascii=False, default=str) + '\n')
        if limit and n_done >= limit:
            break
    print('parsed:', n_done, '| failed:', n_fail)

# first run on a handful of files, read the log, then run on everything:
run_parse(inv, limit=5)
pl = pd.read_json(PARSE_LOG, lines=True)
print(pl[['file', 'status', 'rows', 'n_countries', 'n_unparsed', 'n_orphans', 'val_ok', 'seconds']].tail(10))
```

Checks after the full run (print and read):

```python
# untested - run the profiling cells first
pl = pd.read_json(PARSE_LOG, lines=True).drop_duplicates('file_id', keep='last')
print(pl.status.value_counts())
print('files with unparsed rows:', int((pl.n_unparsed > 0).sum()), '| with orphans:', int((pl.n_orphans > 0).sum()),
      '| with NaN values:', int((pl.n_nan_value > 0).sum()))
print('per-file validation failed:', int((~pl.val_ok.fillna(False)).sum()), 'of', len(pl))
print(pl.loc[pl.n_unparsed > 0, ['file', 'unparsed_sample']].head(10).to_string())
```

Expected (to be confirmed, not asserted): `unparsed_sample` should show only non-data rows. Anything that looks like a data row (code-like text) means the regex needs extending.

---

## 4. Cleaning

Each item: what, why, code, check.

### 4.1 Non-data rows

- What: headers, the pivot-style B3 string, `Total` and blank rows are skipped in the parser; unparsed rows are counted.
- Why: they have no code or no numeric value and would otherwise create phantom products.
- Check: `n_unparsed` per file (3.4) shows only header-like text; no HS row has a NaN value without being logged (4.3); `hs_level` takes only values 0, 2, 4, 6, 8.

### 4.2 Parts, repeated releases and orphan rows

Three situations may exist (meaning of r-numbers and `_01.._06` is NOT verified):

- **Splits:** parts of one release cover different countries (or a country straddles two parts). Combine them.
- **Revisions:** several release ids for the same (FY, cutoff) repeat the same countries with possibly different values.
- **Exact duplicates:** identical content (same SHA-256 or same values).

Diagnosis (run first, per (FY, cutoff) group with more than one file):

```python
# untested - run the profiling cells first
def diagnose_groups(inv):
    rows = []
    D = inv[(inv.kind == 'data') & inv.cutoff_month.notna()]
    for (fy, cm), g in D.groupby(['fy', 'cutoff_month']):
        if len(g) < 2:
            continue
        cs, tot = {}, {}
        for _, m in g.iterrows():
            p = DIRS['interim'] / f"{m['file_id']}.parquet"
            if not p.exists():
                continue
            x = pd.read_parquet(p, columns=['country_iso2', 'hs_level', 'value_usd'])
            c = x[x.hs_level == 0]
            cs[(m.release_id, m.part)] = set(c.country_iso2.dropna())
            tot[(m.release_id, m.part)] = c.value_usd.sum()
        keys = list(cs)
        for i in range(len(keys)):
            for j in range(i + 1, len(keys)):
                a, b = cs[keys[i]], cs[keys[j]]
                rows.append(dict(fy=fy, cutoff=cm, a=keys[i], b=keys[j], n_a=len(a), n_b=len(b),
                                 overlap=len(a & b), jaccard=len(a & b) / max(len(a | b), 1),
                                 total_a=tot[keys[i]], total_b=tot[keys[j]]))
    return pd.DataFrame(rows)

dg = diagnose_groups(inv)
dg['pattern'] = np.select([dg.jaccard == 1, dg.jaccard == 0], ['same_countries(revision/duplicate)', 'disjoint(split)'], 'partial_overlap')
print(dg.groupby('pattern').size())
print(dg.sort_values(['fy', 'cutoff']).head(30).to_string())
```

Interpretation: mostly 'disjoint' => parts are splits (combine). Mostly 'same_countries' with different totals => revisions. 'partial_overlap' => splits with a country straddling parts, or mixed cases; inspect by hand.

Repair of orphan rows and release resolution. **Rule (ASSUMPTION, confirm with the diagnosis): for each country in a (FY, cutoff) group, take the rows of the highest `release_id` that contains that country**, so a country's whole block comes from one release (avoids mixing lines of different revisions). If several parts of that release contain the same country (a straddling block), keep them all, then drop exact duplicate (country, hs_level, hs_code, value) rows; if the same (country, hs_code) appears twice with different values within the same release, flag it (`dup_conflict`) and keep the later part.

```python
# untested - run the profiling cells first
def repair_orphans(df):
    """Carry country identifiers (NOT values) across parts of the same release for rows with no country."""
    df = df.sort_values(['release_id', 'part', 'row_order']).copy()
    for c in ['country_iso2', 'country_name']:
        df[c] = df.groupby('release_id')[c].ffill()
    return df

def resolve_releases(g):
    """g: all rows of one (fy, cutoff) after repair. Returns (resolved rows, diagnostics dict)."""
    diag = dict(n_rids=g.release_id.nunique())
    rid_by_c = g.groupby('country_iso2').release_id.max().rename('keep_rid')
    multi = g.groupby('country_iso2').release_id.nunique()
    diag['countries_in_multiple_rids'] = int((multi > 1).sum())
    # revision size: country totals in lowest vs highest rid for countries present in more than one release
    c0 = g[g.hs_level == 0].groupby(['country_iso2', 'release_id']).value_usd.sum().unstack()
    if c0.shape[1] > 1:
        both = c0.dropna(thresh=2)
        diag['rev_total_abs_change_share'] = float((both.iloc[:, -1] - both.iloc[:, 0]).abs().sum() / max(both.iloc[:, 0].abs().sum(), 1))
    g = g.merge(rid_by_c, left_on='country_iso2', right_index=True, how='left')
    g = g[g.release_id == g.keep_rid].drop(columns='keep_rid')
    key = ['country_iso2', 'hs_level', 'hs_code']
    exact = g.duplicated(key + ['value_usd'], keep='first')
    g = g[~exact]
    conflict = g.duplicated(key, keep=False)
    diag['dup_conflict_rows'] = int(conflict.sum())
    g = g.sort_values(['part', 'row_order']).drop_duplicates(key, keep='last')
    return g, diag

def build_core(inv):
    """One core file per (FY, cutoff): levels 0 and 8 only (8-digit rows are the non-redundant base)."""
    D = inv[(inv.kind == 'data') & inv.cutoff_month.notna()]
    out_dir = DIRS['interim'] / 'core'
    val_rows, rev_rows = [], []
    for (fy, cm), g in D.groupby(['fy', 'cutoff_month']):
        f_out = out_dir / f'core_{int(fy)}_{int(cm):02d}.parquet'
        if f_out.exists():
            continue
        parts = [pd.read_parquet(DIRS['interim'] / f'{fid}.parquet') for fid in g.file_id
                 if (DIRS['interim'] / f'{fid}.parquet').exists()]
        if not parts:
            continue
        x = repair_orphans(pd.concat(parts, ignore_index=True))
        n_orph_left = int(x.country_iso2.isna().sum())
        x = x[x.country_iso2.notna()]
        x, diag = resolve_releases(x)
        v, fails = validate(x)                                # release-level validation
        v.update(fy=int(fy), cutoff=int(cm), orphans_unrepaired=n_orph_left, n_files=len(g))
        val_rows.append(v); rev_rows.append(dict(fy=int(fy), cutoff=int(cm), **diag))
        if len(fails):
            fails.assign(fy=int(fy), cutoff=int(cm)).to_csv(DIRS['reports'] / f'validation_release_{int(fy)}_{int(cm):02d}.csv', index=False)
        x = x[x.hs_level.isin([0, 8])].drop(columns=['description', 'source_file', 'file_id'])
        x.to_parquet(f_out, index=False)
    pd.DataFrame(val_rows).to_csv(DIRS['reports'] / 'validation_release_summary.csv', index=False)
    pd.DataFrame(rev_rows).to_csv(DIRS['reports'] / 'release_resolution_diag.csv', index=False)

build_core(inv)
vs = pd.read_csv(DIRS['reports'] / 'validation_release_summary.csv')
print(vs[['fy', 'cutoff', 'n_files', 'n_country_rows', 'countries_bad_vs_L8', 'orphans_unrepaired', 'ok']].to_string())
```

Descriptions are dropped from `core` to save memory; keep one description lookup instead (4.5). Check: the number of releases that fail validation must be zero or each failure explained in `reports/profile_notes.md`; `rev_total_abs_change_share` quantifies how much the "latest release wins" rule matters (a large value means the rule needs a substantive justification in the paper).

### 4.3 Negatives, zeros, missing values

| Case | Action | Reason |
|---|---|---|
| Value cannot be parsed (NaN) | **Delete the row**, log count | No information; never fill |
| Value = 0 | **Delete the row** at row level (absence = zero export, see below) | Rows with zero carry no information and inflate tables |
| Value < 0 | **Keep and flag** (`neg_flag`); at product-year aggregation, if the sum is negative set the product-year value to NaN and flag; never use in logs | A negative export is a revision artefact or an error; do not clip silently |
| Product absent in an OBSERVED complete year | **Fill 0** at panel level (5.2) | The file is a list of positive exports; absence means no recorded export (ASSUMPTION; test below) |
| Product-year in a year with NO complete release (e.g. FY2022-23) | **Leave NaN, no fill** | Unknown, not zero |
| Gap between observed years | **No forward fill, no interpolation of values** | Would create false growth signals (a filled year gives YoY = 0 or an invented trend) |
| Identifiers (country carried across parts) | Forward fill allowed | Only identifiers in 4.2, never values |

Zero vs NaN vs "renamed": a product that is "absent" in a year may be a true zero, a code that changed (HS edition, 4.5), or a country-level suppression. The concordance step in 4.5 removes the second case where a concordance exists. Test of the zero assumption: for products with large values in t-1 and t+1 but absent in t, list them; many such cases suggest a code change or a partial release rather than true zeros.

```python
# untested - run the profiling cells first
def clean_values(df, log):
    df = df.copy()
    log['rows_in'] = len(df)
    log['nan_value_rows_deleted'] = int(df.value_usd.isna().sum())
    df = df[df.value_usd.notna()]
    log['negative_rows_flagged'] = int((df.value_usd < 0).sum())
    df['neg_flag'] = df.value_usd < 0
    log['zero_rows_deleted'] = int((df.value_usd == 0).sum())
    df = df[df.value_usd != 0]
    log['rows_out'] = len(df)
    return df
```

Check: print the log; zero rows and negative rows should be a small share of rows (if not, investigate before continuing).

### 4.4 Country and ISO harmonisation

What: build the table of (iso2, name) pairs, find an ISO code with several names or one name with several codes, mark non-market rows (aggregates, unspecified, bunkers/stores), and map outliers by a manual CSV. Why: `n_markets` and HHI (6.4) count distinct destinations; a country split into two codes or an "Others" row counted as a market would distort breadth. ASSUMPTION: the files may contain aggregate or unspecified rows (not verified); the regex below only proposes candidates, they must be checked by eye.

```python
# untested - run the profiling cells first
def country_table(core_files):
    parts = []
    for f in core_files:
        x = pd.read_parquet(f, columns=['country_iso2', 'country_name', 'hs_level', 'value_usd'])
        parts.append(x[x.hs_level == 0].groupby(['country_iso2', 'country_name']).value_usd.agg(['sum', 'size']))
    t = pd.concat(parts).groupby(level=[0, 1]).sum().reset_index().rename(columns={'sum': 'value_sum', 'size': 'n_rows'})
    return t

core_files = sorted((DIRS['interim'] / 'core').glob('core_*_06.parquet'))      # annual releases are enough for markets
ct = country_table(core_files)
names_per_iso = ct.groupby('country_iso2').country_name.nunique()
iso_per_name = ct.groupby('country_name').country_iso2.nunique()
print('ISO with >1 name:', names_per_iso[names_per_iso > 1].to_dict())
print('names with >1 ISO:', iso_per_name[iso_per_name > 1].to_dict())
NONMARKET_RE = re.compile(r'OTHER|UNSPECIF|NOT SPEC|WORLD|TOTAL|STORES|BUNKER|UNKNOWN|N\.E\.S|NES\b', re.I)
cand = ct[ct.country_name.str.contains(NONMARKET_RE)]
print('candidate non-market rows (review manually):'); print(cand.to_string())
ct.to_csv(DIRS['reports'] / 'country_table.csv', index=False, encoding='utf-8-sig')
```

Then create `configs/country_map.csv` with columns `country_iso2, iso2_clean, name_clean, is_market` (written by hand after reviewing the printout; one row per ISO code that needs change or exclusion; unmapped codes keep their own code and `is_market=True`):

```python
# untested - run the profiling cells first
def apply_country_map(df):
    cm_path = DIRS['configs'] / 'country_map.csv'
    if cm_path.exists():
        cm = pd.read_csv(cm_path, dtype=str, keep_default_na=False)
        df = df.merge(cm[['country_iso2', 'iso2_clean', 'is_market']], on='country_iso2', how='left')
        df['iso2_clean'] = df['iso2_clean'].where(df['iso2_clean'].notna() & (df['iso2_clean'] != ''), df['country_iso2'])
        df['is_market'] = df['is_market'].map({'True': True, 'False': False, 'true': True, 'false': False}).fillna(True)
    else:
        df['iso2_clean'] = df['country_iso2']; df['is_market'] = True
    return df
```

Check: after mapping, no ISO has more than one clean name; the total value of non-market rows is reported (and still counted in product totals).

### 4.5 HS hygiene and HS-edition concordance

**Hygiene.** HS codes are read as strings; level-8 codes must match `^\d{8}$`; HS-6 = first 6 characters, chapter = first 2. Chapters 77 (reserved) and 98/99 (special) are flagged and excluded from modelling but kept in totals (ASSUMPTION: the national tariff uses these for special codes; check the data).

```python
# untested - run the profiling cells first
def hs_hygiene(df, log):
    d8 = df[df.hs_level == 8].copy()
    bad = ~d8.hs_code.str.fullmatch(r'\d{8}')
    log['hs8_bad_format'] = int(bad.sum()); d8 = d8[~bad]
    d8['hs6'] = d8.hs_code.str[:6]; d8['chapter'] = d8.hs_code.str[:2]
    d8['in_model_chapters'] = ~d8.chapter.isin(CFG['non_modelling_chapters'])
    d8['is_rmg_chapter'] = d8.chapter.isin(CFG['rmg_chapters'])
    log['chapters_seen'] = sorted(d8.chapter.unique())
    return d8
```

**Why HS editions break growth series.** The Harmonized System is revised by the World Customs Organization (editions effective 2012, 2017, 2022; ASSUMPTION: Bangladesh follows them, with unknown timing, to be verified from EPB and customs sources). When a code is split, merged or renumbered, the value of a product moves from one code to another. In a code-level growth series this appears as an exit (growth -100%) and an entry (undefined or huge growth) in the same year: pure artefacts that would be labelled high-growth or low-growth. Bangladesh tariff lines (HS-8) are extended nationally and change even more often; official HS-8 concordances across years are not assumed to exist.

**Detecting the edition boundaries (code churn).** For each pair of consecutive complete years compute the number and value share of HS-6 codes that appear (new) and disappear (gone). Spikes in churn identify the year in which the edition changed. Use this to fill `CFG['ed_of_fy']` (fy -> edition label); do not guess it.

```python
# untested - run the profiling cells first
def code_churn(panel_wide, years):
    """panel_wide: products x fy value matrix (observed years only). Returns churn table."""
    rows = []
    for a, b in zip(years[:-1], years[1:]):
        va, vb = panel_wide[a], panel_wide[b]
        new = (va.fillna(0) <= 0) & (vb.fillna(0) > 0)
        gone = (va.fillna(0) > 0) & (vb.fillna(0) <= 0)
        rows.append(dict(from_fy=a, to_fy=b, n_new=int(new.sum()), n_gone=int(gone.sum()),
                         value_share_new=float(vb[new].sum() / max(vb.sum(), 1)),
                         value_share_gone=float(va[gone].sum() / max(va.sum(), 1))))
    return pd.DataFrame(rows)
```

Run `code_churn` on the HS-6 wide panel of 5.2 (before concordance). A jump in `n_new` and `n_gone` at a fixed year pair suggests a code revision; if the jumps coincide with HS edition years, record it.

**Strategy.** (A) Main: HS-6 level, mapped to **product families** with an official concordance. (B) If no concordance is available: use only HS-6 codes that are stable across the whole window, aggregate unstable codes to HS-4, and report the value share covered. (C) HS-8: use only for robustness; roll lines that cannot be tracked up into their parent HS-6 family (so the HS-8 panel is "HS-8 where stable, family otherwise").

Strategy A, step by step:

1. Obtain WCO correlation tables (HS2007<->HS2012, HS2012<->HS2017, HS2017<->HS2022; external, not in the raw data; ASSUMPTION about availability and format). Convert them to `configs/hs_concordance.csv` with columns `from_ed, to_ed, from_hs6, to_hs6` (one row per code pair, including unchanged codes).
2. Assign an edition to each fiscal year in `CFG['ed_of_fy']` (from the churn analysis).
3. Build a graph whose nodes are `(edition, code)` and whose edges are the concordance pairs. Each connected component is a **product family**: splits and merges end up in one family because all their codes are connected. Aggregating value over a family removes entry/exit artefacts caused by re-coding, at the cost of coarser products.
4. Map each (fy, hs6) to its family through `(edition_of_fy, hs6)`. Codes not found in any concordance node become their own family and are counted as **unmatched**; report the unmatched value share per year.

```python
# untested - run the profiling cells first
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

def build_families(conc: pd.DataFrame):
    """conc columns: from_ed, to_ed, from_hs6, to_hs6. Returns DataFrame (edition, hs6, family_id, family_size)."""
    a = list(zip(conc.from_ed, conc.from_hs6.astype(str).str.zfill(6)))
    b = list(zip(conc.to_ed, conc.to_hs6.astype(str).str.zfill(6)))
    nodes = {n: i for i, n in enumerate(sorted(set(a) | set(b)))}
    r = [nodes[x] for x in a]; c = [nodes[x] for x in b]
    g = coo_matrix((np.ones(len(r)), (r, c)), shape=(len(nodes), len(nodes)))
    ncomp, lab = connected_components(g, directed=False)
    nd = pd.DataFrame([(e, h, lab[i]) for (e, h), i in nodes.items()], columns=['edition', 'hs6', 'comp'])
    # stable family id: smallest code of the latest edition in the component, else smallest code
    latest = sorted(nd.edition.unique())[-1]
    rep = (nd[nd.edition == latest].groupby('comp').hs6.min()
           .reindex(nd.comp.unique()).fillna(nd.groupby('comp').hs6.min()))
    nd['family_id'] = nd.comp.map(rep)
    nd['family_size'] = nd.groupby('comp').hs6.transform('size')
    return nd[['edition', 'hs6', 'family_id', 'family_size']]

def map_to_family(d8, fams, ed_of_fy, log):
    """d8 has fy, hs6. Adds product_id (family or own code) and matched flag."""
    d8 = d8.copy()
    d8['edition'] = d8.fy.map(ed_of_fy)
    d8 = d8.merge(fams, left_on=['edition', 'hs6'], right_on=['edition', 'hs6'], how='left')
    d8['matched'] = d8.family_id.notna()
    d8['product_id'] = d8.family_id.fillna(d8.hs6)
    tot = d8.groupby('fy').value_usd.sum(); mat = d8[d8.matched].groupby('fy').value_usd.sum()
    log['matched_value_share_by_fy'] = (mat / tot).round(4).to_dict()
    return d8
```

Check: report the matched share per year; re-run `code_churn` on the family panel and compare with the pre-concordance churn (a reduction in spikes at edition years supports the mapping); write the edition assumption in the paper. If no concordance file is available, set `d8['product_id'] = d8['hs6']` and state clearly that edition breaks are not corrected (Strategy B restrictions then apply in 5.3).

Description lookup (one description per code, taken from the per-file parquet of the latest annual file; descriptions are not needed in `core`):

```python
# untested - run the profiling cells first
def build_desc_lookup(inv, fy_latest, cutoff=6):
    ids = inv[(inv.fy == fy_latest) & (inv.cutoff_month == cutoff)].file_id
    x = pd.concat([pd.read_parquet(DIRS['interim'] / f'{i}.parquet', columns=['hs_level', 'hs_code', 'description'])
                   for i in ids if (DIRS['interim'] / f'{i}.parquet').exists()])
    x = x[x.hs_level.isin([2, 4, 6, 8])].drop_duplicates(['hs_code'])
    x.to_parquet(DIRS['processed'] / 'hs_descriptions.parquet', index=False)
    return x
```

### 4.6 Fiscal year, annual value and partial years

- Bangladesh fiscal year runs July to June (stated in the task; the files are July-start cumulative releases). The annual value for FY y is the cutoff-6 (July-June) release.
- `fy_status` decides, per FY, `complete` / `partial` / `missing` from: a cutoff-6 release exists, release validation passed, and the total is consistent with the cumulative sequence. A file name saying "June" is not proof; the totals check below is the evidence.
- Partial years (ASSUMPTION list, from file names: FY2010-11, FY2022-23, FY2026-27, and FY2025-26 unless a validated Jul-Jun release exists) are **excluded from CAGR and from labels**. They may only feed same-period features (optional, 6.4).
- Do not annualise a partial year (for example by scaling Jul-Nov) in the main analysis; a sensitivity variant may do so if stated.

```python
# untested - run the profiling cells first
def fy_totals_by_cutoff():
    rows = []
    for f in sorted((DIRS['interim'] / 'core').glob('core_*.parquet')):
        fy, cm = map(int, f.stem.split('_')[1:3])
        x = pd.read_parquet(f, columns=['hs_level', 'value_usd'])
        rows.append(dict(fy=fy, cutoff=cm, total_country_rows=x.loc[x.hs_level == 0, 'value_usd'].sum(),
                         total_hs8=x.loc[x.hs_level == 8, 'value_usd'].sum()))
    t = pd.DataFrame(rows)
    t['fiscal_month'] = (t.cutoff - 7) % 12 + 1
    return t.sort_values(['fy', 'fiscal_month'])

tot = fy_totals_by_cutoff()
print(tot.pivot(index='fy', columns='fiscal_month', values='total_country_rows').round(0).to_string())

def build_fy_status(tot, vs, override=None):
    st = []
    for fy, g in tot.groupby('fy'):
        g = g.sort_values('fiscal_month')
        has6 = (g.cutoff == CFG['annual_cutoff_month']).any()
        mono = bool(g.total_country_rows.is_monotonic_increasing)            # cumulative totals should not fall
        v = vs[(vs.fy == fy) & (vs.cutoff == CFG['annual_cutoff_month'])]
        val_ok = bool(len(v) and v.ok.iloc[0])
        status = 'complete' if (has6 and mono and val_ok) else ('partial' if len(g) else 'missing')
        st.append(dict(fy=fy, has_cutoff6=has6, monotonic=mono, validated=val_ok, n_cutoffs=len(g), status=status))
    st = pd.DataFrame(st)
    if override:
        st['status'] = np.where(st.fy.isin(override), 'complete', st.status)
    return st

fy_status = build_fy_status(tot, vs, CFG['complete_fy_override'])
fy_status.to_csv(DIRS['reports'] / 'fy_status.csv', index=False)
print(fy_status.to_string())
COMPLETE_FY = fy_status.loc[fy_status.status == 'complete', 'fy'].tolist()
print('complete years:', COMPLETE_FY, '| n =', len(COMPLETE_FY))
```

Check: for FY2013-14 and FY2010-11 (single file) the monotonicity test is vacuous; compare their annual total with neighbouring years by hand (a total near three quarters of the neighbours suggests a partial year) and decide via `complete_fy_override`. Write the result of this table into the paper's data section.

### 4.7 Inflation and price effects

Values are nominal US$. Growth in nominal US$ mixes price and quantity changes; quantities are not verified in the files. Main analysis stays nominal. An optional deflated sensitivity run needs an external annual index (for example a US price index; the source is the author's choice, nothing is assumed here): provide `configs/deflator.csv` with columns `fy, deflator` (base year = 1.0), then:

```python
# untested - run the profiling cells first
def add_real_value(panel):
    p = DIRS['configs'] / 'deflator.csv'
    if not p.exists():
        print('no deflator.csv: real-value run skipped'); return panel
    d = pd.read_csv(p).set_index('fy').deflator
    panel = panel.copy()
    panel['value_usd_real'] = panel.value_usd / panel.index.get_level_values('fy').map(d).to_numpy()
    return panel
```

Note: `B_min` in nominal US$ is easier to pass in later years; a variant defines `B_min` as a share of total exports at the origin (config option, to be reported if used).

### 4.8 Outliers and shocks: flag, never silently drop

- Known shock years to flag, not remove: FY2019-20 (COVID-19, ASSUMPTION from `IMPLEMENTATION_PLAN.md`) and FY2024-25 (disruption noted there for Jul-Aug 2024). The aggregate series shows the shock; the code below also checks it.
- Product-level one-off shipments: robust z-score of the log change per product (median and MAD over the product's own changes, at least 5 changes) plus a cross-sectional check per year.
- Policy: add flags `outlier_flag` (product-year) and `shock_year` (year level); keep all rows; run sensitivity analysis excluding flagged windows or winsorising (6.5). Relative (top-q) labels reduce the effect of market-wide shocks because the threshold moves with the cross-section.

```python
# untested - run the profiling cells first
def flag_outliers(V, z_thr=CFG['outlier_z']):
    """V: products x fy value matrix (observed years only; NaN elsewhere). Returns (dlog z-score matrix, flags, year table)."""
    L = np.log(V.where(V > 0)); dl = L.diff(axis=1)
    med = dl.median(axis=1); mad = (dl.sub(med, axis=0)).abs().median(axis=1)
    z = dl.sub(med, axis=0).div(1.4826 * mad.replace(0, np.nan), axis=0)
    z = z.where(dl.count(axis=1) >= 5)
    flags = z.abs() > z_thr
    yr = pd.DataFrame({'total_usd': V.sum(), 'total_yoy': V.sum().pct_change(),
                       'median_product_dlog': dl.median()})
    yr['shock_year'] = (yr.median_product_dlog - yr.median_product_dlog.median()).abs() > 3 * 1.4826 * \
        (yr.median_product_dlog - yr.median_product_dlog.median()).abs().median()
    return z, flags, yr
```

Check: list the top 30 flagged product-years by value and review by hand (one-off shipments, re-exports, code changes). Document the decision for each class; do not delete.

---

## 5. Panel building

### 5.1 Loading the annual rows

```python
# untested - run the profiling cells first
def load_annual_core(complete_fy, cutoff=CFG['annual_cutoff_month']):
    parts = []
    for fy in complete_fy:
        p = DIRS['interim'] / 'core' / f'core_{fy}_{cutoff:02d}.parquet'
        if p.exists():
            parts.append(pd.read_parquet(p, columns=['fy', 'country_iso2', 'country_name', 'hs_level', 'hs_code', 'value_usd']))
        else:
            print('missing annual core file for FY', fy)
    return pd.concat(parts, ignore_index=True)

cleanlog = {}
core = load_annual_core(COMPLETE_FY)
core = clean_values(core, cleanlog)                                   # 4.3
core = apply_country_map(core)                                        # 4.4
d8 = hs_hygiene(core, cleanlog)                                       # 4.5
d8 = apply_country_map(d8) if 'is_market' not in d8 else d8
# concordance (if configured); otherwise product_id = hs6
conc_path = DIRS['configs'] / 'hs_concordance.csv'
if conc_path.exists() and CFG['ed_of_fy']:
    fams = build_families(pd.read_csv(conc_path, dtype=str))
    d8 = map_to_family(d8, fams, {int(k): v for k, v in CFG['ed_of_fy'].items()}, cleanlog)
else:
    d8['product_id'] = d8['hs6']; d8['matched'] = False
    print('WARNING: no concordance applied; HS edition breaks are NOT corrected')
d8.to_parquet(DIRS['processed'] / 'long_clean_annual.parquet', index=False)
json.dump(cleanlog, open(DIRS['reports'] / 'cleaning_log.json', 'w'), ensure_ascii=False, indent=1, default=str)
print(cleanlog)
```

Check: `rows_in - rows_out` equals the logged deletions; 8-digit totals per FY still match the country totals within rounding after cleaning (zeros do not change sums; deleted NaN rows must be zero or explained).

### 5.2 Product x fiscal-year panel (HS-6 and HS-8)

Fields per product x FY: `value_usd` (all countries, including non-market rows), `n_markets` (distinct market countries with positive value), `top1_share` and `hhi` (concentration across market destinations), `year_observed`, `is_complete_year`. Levels: `level='hs6'` uses `product_id` (family or HS-6 code); `level='hs8'` uses the 8-digit `hs_code` (robustness).

HHI worked example (hypothetical): destination shares 0.6, 0.3, 0.1 give HHI = 0.36 + 0.09 + 0.01 = 0.46 and `top1_share` = 0.60.

The panel is reindexed to the full grid of products x all fiscal years 2010..2026. Value is 0 where the year is observed and the product is absent, and **NaN where the year is not observed** (no fill).

```python
# untested - run the profiling cells first
ALL_FY = list(range(2010, 2027))

def build_panel(d8, level='hs6', observed=COMPLETE_FY):
    key = 'product_id' if level == 'hs6' else 'hs_code'
    x = d8[[ 'fy', 'country_iso2', key, 'value_usd', 'is_market']].rename(columns={key: 'pid'})
    x = x.assign(iso=d8['iso2_clean'] if 'iso2_clean' in d8 else d8['country_iso2'])
    cp = x.groupby(['fy', 'pid', 'iso', 'is_market'], observed=True).value_usd.sum().reset_index()   # country x product x fy
    val = cp.groupby(['fy', 'pid']).value_usd.sum()
    val[val < 0] = np.nan                                                    # negative product-year (4.3)
    mk = cp[(cp.value_usd > 0) & cp.is_market]
    nm = mk.groupby(['fy', 'pid']).iso.nunique().rename('n_markets')
    s = mk.value_usd / mk.groupby(['fy', 'pid']).value_usd.transform('sum')
    hhi = (s ** 2).groupby([mk.fy, mk.pid]).sum().rename('hhi')
    top1 = s.groupby([mk.fy, mk.pid]).max().rename('top1_share')
    panel = pd.concat([val.rename('value_usd'), nm, hhi, top1], axis=1)
    prods = panel.index.get_level_values('pid').unique()
    grid = pd.MultiIndex.from_product([prods, ALL_FY], names=['pid', 'fy'])
    panel = panel.reorder_levels(['pid', 'fy']).reindex(grid)
    obs = panel.index.get_level_values('fy').isin(observed)
    panel['year_observed'] = obs
    panel['is_complete_year'] = obs
    for c in ['value_usd', 'n_markets']:
        panel.loc[obs, c] = panel.loc[obs, c].fillna(0)                     # absent in an observed year -> 0
    panel['chapter'] = panel.index.get_level_values('pid').str[:2]
    panel['in_model_chapters'] = ~panel.chapter.isin(CFG['non_modelling_chapters'])
    panel['is_rmg_chapter'] = panel.chapter.isin(CFG['rmg_chapters'])
    return panel

panel_hs6 = build_panel(d8, 'hs6'); panel_hs8 = build_panel(d8, 'hs8')
panel_hs6.to_parquet(DIRS['processed'] / 'panel_hs6.parquet'); panel_hs8.to_parquet(DIRS['processed'] / 'panel_hs8.parquet')
for nm_, p in [('hs6', panel_hs6), ('hs8', panel_hs8)]:
    print(nm_, p.shape, '| products:', p.index.get_level_values('pid').nunique(),
          '| observed FY:', sorted(p.index.get_level_values('fy')[p.year_observed].unique()))
# reconciliation: panel total per FY equals core total per FY
chk = panel_hs6.groupby('fy').value_usd.sum()
ref = d8.groupby('fy').value_usd.sum()
print(((chk.reindex(ref.index) - ref).abs() / ref).round(8).to_dict())
```

Note: the HS-6 panel built from 8-digit rows avoids double counting (levels 2/4/6 rows duplicate the same value and are not used). Cross-check with the 6-digit rows once: the HS-6 sums from 8-digit rows should match the file's 6-digit rows (the check in 3.3 already tests this per release).

The wide HS-6 matrix used by later code (columns = all fiscal years; NaN in unobserved years):

```python
# untested - run the profiling cells first
def wide(panel, col='value_usd'):
    w = panel[col].unstack('fy').reindex(columns=ALL_FY)
    return w

V6 = wide(panel_hs6); churn = code_churn(V6[COMPLETE_FY], COMPLETE_FY); print(churn.to_string())   # 4.5
```

### 5.3 Minimum-history rule, entry and exit

- **Minimum history `L`** (suggested 4; grid 3/4/5): a product is eligible at origin t if it has at least `L` observed years with positive value inside the window [t - W + 1, t] (W = 5 by default; gap-aware: the hole at 2022 reduces the count but does not forbid eligibility). Products failing this rule are not labelled 0; they are excluded from the training set and reported in a separate descriptive table "new or thin-history products".
- **Entry:** first observed year with positive value after observed zero years. At the entry year the CAGR start value is 0, so the CAGR is undefined: the product is excluded from the label set (guarding against division by zero) and tracked in a "newly active" list.
- **Exit:** value falling to 0. Keep the product in the training data up to the exit year (avoids survivorship bias). An exit shows as forward CAGR = -100% (a legitimate negative outcome) when V_t >= B_min.
- **Intermittency:** `zero_share` over the window (6.4) flags products that are positive only in some years.
- Under Strategy B (no concordance) additionally restrict the modelling set to HS-6 codes stable across all complete years, or to HS-4 aggregates for unstable ones, and report the value share covered.

```python
# untested - run the profiling cells first
def entry_exit_table(V, observed=COMPLETE_FY):
    O = V[observed]
    first = (O > 0).idxmax(axis=1).where((O > 0).any(axis=1))
    last = (O > 0).iloc[:, ::-1].idxmax(axis=1).where((O > 0).any(axis=1))
    t = pd.DataFrame({'first_pos_fy': first, 'last_pos_fy': last, 'n_pos_years': (O > 0).sum(axis=1),
                      'n_obs_years': O.notna().sum(axis=1)})
    t['entry_after_start'] = t.first_pos_fy > observed[0]
    t['exit_before_end'] = t.last_pos_fy < observed[-1]
    return t
ee = entry_exit_table(V6); print(ee[['entry_after_start', 'exit_before_end']].mean())
```

---

## 6. Labels and feature engineering

### 6.1 Definitions (V_t is the value in complete, observed fiscal year t)

- YoY_t = V_t / V_(t-1) - 1, defined only when both years are observed and V_(t-1) > 0. Across the hole (FY2022-23) it is undefined (NaN).
- CAGR over n years = (V_end / V_start)^(1/n) - 1, with n = end year - start year (calendar distance, not number of observations), both endpoints observed, V_start > 0.
- Consistency = (number of observed YoY > 0) / (number of observed YoY) in the window.
- Trend slope = OLS slope of ln V on the year over observed positive years (at least 3); exp(slope) - 1 approximates the average annual growth.

Hypothetical worked example (US$ million, same numbers as `implementation_plan.md`): V = 10.0, 11.0, 10.5, 12.6, 14.5 over five consecutive complete years. YoY: +10.0%, -4.5%, +20.0%, +15.1%. Consistency = 3/4 = 0.75. CAGR (n = 4) = 1.45^0.25 - 1 = 9.7%.

Hypothetical gap example: V(2021) = 8.0 and V(2023) = 10.0 (FY2022-23 not observed). YoY at 2022 and 2023 is undefined; CAGR 2021 to 2023 with n = 2 is (10/8)^(1/2) - 1 = 11.8%. The consistency of this window counts no pair across the hole.

Hypothetical label example (origin t, h = 3, B_min = US$0.5 million, g* = 15%): a product with V_t = 2.0 and V_(t+3) = 3.0 has forward CAGR = 1.5^(1/3) - 1 = 14.5%: label 0 under the absolute rule, although a top-20% rule might label it 1 at an origin where most products shrank. A product with V_t = 0.3 is below B_min and is **excluded**, not labelled 0. Small-base artefact (hypothetical, as in `implementation_plan.md`): US$0.01 million growing to US$0.05 million in 5 years is CAGR 5^(1/5) - 1 = 38.0%, against 2^(1/5) - 1 = 14.9% for US$1.00 to 2.00 million; B_min removes the first case from the label set.

### 6.2 Feature construction at origin t (no information after t)

Rule: `make_features(t, ...)` first cuts every input to columns `<= t` and computes everything from the cut matrices. A unit test (6.8, 7.5) removes the data after t and checks that features are unchanged.

| Feature | Definition |
|---|---|
| `lag_logv_k` (k = 0..3) | ln V_(t-k), NaN if unobserved or zero |
| `yoy_lag_k` (k = 0..2) | YoY at t-k |
| `cagr_past_m` (m = 2, 3) | CAGR from t-m to t, gap-aware |
| `volatility` | std of ln-differences over the last W years (at least 3 observed) |
| `trend_slope` | nan-aware OLS slope of ln V over the window |
| `momentum` | YoY_t minus the mean YoY of the earlier years in the window |
| `consistency_past` | share of positive YoY in the window (at least 2 observed) |
| `share_total`, `share_chapter`, `share_change2` | V_t / total exports; V_t / chapter total; change in total share over 2 years |
| `n_markets`, `n_markets_chg2` | destination count at t and its 2-year change |
| `top1_share`, `hhi` | destination concentration at t (market countries only) |
| `age` | t - first observed positive year (up to t) |
| `zero_share` | share of observed window years with V = 0 |
| `n_hist_pos` | observed positive years in the window (used for the L rule) |
| `chapter_id` | chapter as integer; encoded per fold if target encoding is used (6.6) |
| `v_t_usd` | raw V_t (meta column for eligibility, not a feature) |

A market-wide variable (total export growth at t) is constant within an origin, so with only a handful of origins a model can only memorise the origin; it is **not** used as a feature. Optional same-period features (growth of Jul-to-month-m of the latest partial year versus the same months last year) need matching releases and are left for a later extension.

```python
# untested - run the profiling cells first
import warnings
warnings.filterwarnings('ignore', category=RuntimeWarning)

def nan_slope(M: pd.DataFrame, x: np.ndarray, min_n=3):
    A = M.to_numpy(float); mask = ~np.isnan(A); n = mask.sum(1)
    xx = np.where(mask, x[None, :].astype(float), np.nan)
    xm = np.nanmean(xx, axis=1); ym = np.nanmean(A, axis=1)
    dx = xx - xm[:, None]
    num = np.nansum(dx * (A - ym[:, None]), axis=1); den = np.nansum(dx ** 2, axis=1)
    s = np.where((n >= min_n) & (den > 0), num / den, np.nan)
    return pd.Series(s, index=M.index)

def make_features(t, V, NM, HHI, TOP, chapter, cfg=CFG):
    """V, NM, HHI, TOP: products x fy (all fy columns, NaN if unobserved). chapter: Series. Uses columns <= t ONLY."""
    cols = [c for c in V.columns if c <= t]
    Vt, NMt, HHIt, TOPt = V[cols], NM[cols], HHI[cols], TOP[cols]
    W = cfg['W']; win = [c for c in cols if c >= t - W + 1]
    L = np.log(Vt.where(Vt > 0)); dl = L.diff(axis=1)
    prev = Vt.shift(1, axis=1)
    yoy = (Vt / prev - 1).where(prev > 0)
    X = pd.DataFrame(index=V.index)
    for k in range(4):
        X[f'lag_logv_{k}'] = L[t - k] if (t - k) in L.columns else np.nan
    for k in range(3):
        X[f'yoy_lag_{k}'] = yoy[t - k] if (t - k) in yoy.columns else np.nan
    for m in (2, 3):
        a, b = Vt.get(t - m), Vt[t]
        X[f'cagr_past_{m}'] = ((b / a) ** (1 / m) - 1).where((a > 0) & b.notna()) if a is not None else np.nan
    dlw = dl[[c for c in win if c != win[0]]]                 # differences whose both endpoints lie in the window
    X['volatility'] = dlw.std(axis=1, ddof=1).where(dlw.count(axis=1) >= 3)
    X['trend_slope'] = nan_slope(L[win], np.array(win))
    yw = yoy[[c for c in win if c != win[0]]]
    earlier = yw[[c for c in yw.columns if c < t]]
    X['momentum'] = yoy[t] - earlier.mean(axis=1)
    X['consistency_past'] = ((yw > 0).sum(axis=1) / yw.count(axis=1)).where(yw.count(axis=1) >= 2)
    tot = Vt.sum(axis=0)                                       # total exports computed from the same cut matrix
    chap_tot = Vt.groupby(chapter).transform('sum')
    X['share_total'] = Vt[t] / tot[t]
    X['share_chapter'] = Vt[t] / chap_tot[t].replace(0, np.nan)
    X['share_change2'] = X['share_total'] - (Vt[t - 2] / tot[t - 2] if (t - 2) in Vt.columns and tot[t - 2] > 0 else np.nan)
    X['n_markets'] = NMt[t]
    X['n_markets_chg2'] = NMt[t] - NMt[t - 2] if (t - 2) in NMt.columns else np.nan
    X['top1_share'] = TOPt[t]; X['hhi'] = HHIt[t]
    pos = (Vt > 0)
    first = pos.idxmax(axis=1).where(pos.any(axis=1))
    X['age'] = t - first
    obs_w = Vt[win].notna().sum(axis=1)
    X['zero_share'] = ((Vt[win] == 0).sum(axis=1) / obs_w).where(obs_w > 0)
    X['n_hist_pos'] = (Vt[win] > 0).sum(axis=1)
    X['chapter_id'] = chapter.astype(int)
    X['v_t_usd'] = Vt[t]
    return X
```

Check: `X.shape`, the share of NaN per column, and the leakage test of 7.5.

### 6.3 Labels (feature year t, label from t+1..t+h)

For a horizon h the label uses only V_t and V_(t+h) (and, for h >= 2, the YoY values inside (t, t+h]). Eligibility at origin t:

1. V_t observed and V_t >= B_min (US$; reference 0.5 million, grid in config);
2. history rule `n_hist_pos >= L`;
3. V_(t+h) observed (complete, not missing). Otherwise the row is **unlabelled**: it may be used for scoring at the final origin but never for training or testing.

Forward CAGR_h = (V_(t+h) / V_t)^(1/h) - 1. A product that falls to 0 at t+h gets CAGR = -1 (an observed exit). Labels:

- `label_abs` = 1 if forward CAGR >= g* (grid 10/15/20%).
- `label_rel` = 1 if forward CAGR is in the top q fraction among labelled products at the same origin (grid 10/20/30%). Computed per origin, so class balance is stable across years and market-wide booms or crashes do not move it. Ties at the cutoff may push the positive share slightly above q.
- Consistency condition (optional, `c_star`): AND the forward-window consistency >= c*. For h = 1 there is only one forward YoY, so the condition is meaningless and is skipped; it only applies for h >= 2.
- Products below B_min are never labelled 0.

The reading of `implementation_plan.md` 4.4 ("threshold g*, OR top q percent") used here: the two are alternative label modes, selected by `CFG['label_mode']` and compared in the sensitivity grid. A combined OR label is `label_abs | label_rel` and can be added without changing anything else.

```python
# untested - run the profiling cells first
def make_labels(t, h, V, cfg=CFG, g_star=None, q_top=None, bmin=None, c_star='cfg'):
    g_star = cfg['g_star'] if g_star is None else g_star
    q_top = cfg['q_top'] if q_top is None else q_top
    bmin = cfg['bmin_usd'] if bmin is None else bmin
    c_star = cfg['c_star'] if c_star == 'cfg' else c_star
    T = t + h
    out = pd.DataFrame(index=V.index)
    if t not in V.columns or T not in V.columns:
        raise KeyError('origin or target year outside the panel years')
    v0, v1 = V[t], V[T]
    ok = v0.notna() & v1.notna() & (v0 >= bmin)               # V_t >= B_min and both years observed
    out['fwd_ok'] = ok
    out['fwd_cagr'] = np.where(ok, (v1 / v0) ** (1.0 / h) - 1, np.nan)
    # forward consistency (h >= 2): share of positive observed YoY in (t, T]
    ys = []
    for y in range(t + 1, T + 1):
        a, b = V[y - 1], V[y]
        ys.append(((b / a - 1).where((a > 0) & b.notna())))
    Y = pd.concat(ys, axis=1)
    out['fwd_consistency'] = ((Y > 0).sum(axis=1) / Y.count(axis=1)).where(Y.count(axis=1) >= 1)
    lab_abs = out.fwd_cagr >= g_star
    cut = out.loc[ok, 'fwd_cagr'].quantile(1 - q_top) if ok.sum() > 10 else np.nan
    lab_rel = out.fwd_cagr >= cut
    if c_star is not None and h >= 2:
        cons = out.fwd_consistency >= c_star
        lab_abs, lab_rel = lab_abs & cons, lab_rel & cons
    out['label_abs'] = np.where(ok, lab_abs.astype(float), np.nan)
    out['label_rel'] = np.where(ok, lab_rel.astype(float), np.nan)
    out['label'] = out['label_' + cfg['label_mode']]
    # graded relevance (0..4, within-origin quintile of forward CAGR) for lambdarank-type objectives
    r = out.loc[ok, 'fwd_cagr'].rank(method='first')
    out['relevance'] = np.nan
    if ok.sum() >= 5:
        out.loc[ok, 'relevance'] = pd.qcut(r, 5, labels=False)
    return out
```

### 6.4 Assembling the dataset

```python
# untested - run the profiling cells first
def build_dataset(origins, h, V, NM, HHI, TOP, chapter, panel, cfg=CFG, **label_kw):
    parts = []
    for t in origins:
        X = make_features(t, V, NM, HHI, TOP, chapter, cfg)
        elig = (X.n_hist_pos >= cfg['L']) & (X.v_t_usd >= label_kw.get('bmin', cfg['bmin_usd']))
        elig &= panel['in_model_chapters'].groupby(level='pid').first().reindex(X.index).fillna(False)
        has_target = (t + h) in V.columns
        Y = make_labels(t, h, V, cfg, **label_kw) if has_target else pd.DataFrame(index=V.index, columns=['fwd_ok', 'fwd_cagr', 'fwd_consistency', 'label_abs', 'label_rel', 'label', 'relevance'])
        d = X.join(Y)
        d['eligible'] = elig
        d['is_labelled'] = elig & d.fwd_ok.fillna(False).astype(bool)
        d.insert(0, 'origin', t); d.insert(0, 'pid', d.index)
        parts.append(d[d.eligible])                              # scoring set; training uses is_labelled
    return pd.concat(parts, ignore_index=True)
```

### 6.5 Sensitivity of labels (reference configuration chosen first)

Fix the reference configuration (`h_ref`, `g_star`, `q_top`, `bmin_usd`, `c_star`, `L`) in `config.yaml` **before** looking at any model result and commit it. Then tabulate, per grid cell, eligible rows, positives, the Jaccard overlap of positive sets with the reference and the Spearman correlation of forward CAGR on shared rows (the correlation is only informative when h varies; for fixed h the forward CAGR is identical across threshold cells by construction).

```python
# untested - run the profiling cells first
from scipy.stats import spearmanr

def sensitivity_grid(origins_for_h, V, NM, HHI, TOP, chapter, panel, cfg=CFG):
    ref = build_dataset(origins_for_h(cfg['h_ref']), cfg['h_ref'], V, NM, HHI, TOP, chapter, panel, cfg)
    ref = ref[ref.is_labelled]
    ref_pos = set(map(tuple, ref.loc[ref['label'] == 1, ['pid', 'origin']].to_numpy()))
    rows = []
    for h in cfg['horizons']:
        for bmin in cfg['bmin_grid']:
            for L in cfg['L_grid']:
                for mode, grid in (('abs', cfg['g_grid']), ('rel', cfg['q_grid'])):
                    for thr in grid:
                        for c in cfg['c_grid']:
                            c2 = dict(cfg, L=L, label_mode=mode)
                            kw = dict(bmin=bmin, c_star=c)
                            kw['g_star' if mode == 'abs' else 'q_top'] = thr
                            d = build_dataset(origins_for_h(h), h, V, NM, HHI, TOP, chapter, panel, c2, **kw)
                            d = d[d.is_labelled]
                            pos = set(map(tuple, d.loc[d['label'] == 1, ['pid', 'origin']].to_numpy()))
                            m = d.merge(ref[['pid', 'origin', 'fwd_cagr']], on=['pid', 'origin'], suffixes=('', '_ref'))
                            rho = spearmanr(m.fwd_cagr, m.fwd_cagr_ref)[0] if len(m) > 3 else np.nan
                            rows.append(dict(h=h, bmin=bmin, L=L, mode=mode, thr=thr, c_star=c, n_eligible=len(d), n_pos=len(pos),
                                             pos_rate=len(pos) / max(len(d), 1),
                                             jaccard=len(pos & ref_pos) / max(len(pos | ref_pos), 1), spearman_cagr=rho))
    return pd.DataFrame(rows)
```

This grid is large (computationally and in rows); run it for a coarse subset first (for example `bmin_grid` x `g_grid` at the reference h) and extend only if time allows. Print it; do not interpret before the numbers exist.

### 6.6 Splits, leakage control, imbalance, scaling, ranking format

**Origins.** Origin years are those with a feature year and (for labelled rows) an observed target year. The code below derives them from the panel instead of assuming them.

```python
# untested - run the profiling cells first
def available_origins(V, h, observed, cfg=CFG, need_label=True):
    obs = set(observed); out = []
    for t in sorted(obs):
        if need_label and (t + h) not in obs:
            continue
        # history rule is evaluated per product later; require at least a few observed years back
        if sum(1 for y in obs if t - cfg['W'] + 1 <= y <= t) < cfg['L']:
            continue
        out.append(t)
    return out
```

**Expanding-window folds** (leakage-proof): for test origin T, training origins are those whose label window ends at or before T (`o + h <= T`), so no training label depends on data after T. The validation origin is the last training origin; the inner training set drops origins whose label window overlaps the validation origin's label window (`o + h <= v`), to avoid leakage within tuning.

```python
# untested - run the profiling cells first
def expanding_folds(origins, h, min_train=CFG['min_train_origins']):
    folds = []
    for T in origins:
        tr = [o for o in origins if o + h <= T]
        if len(tr) < min_train:
            continue
        v = max(tr)
        inner = [o for o in tr if o + h <= v]
        folds.append(dict(test=T, train=tr, valid=v, inner_train=inner))
    return folds
```

**Candidate fold tables (hypothetical arithmetic, not a result).** Assume complete years 2011..2021, 2023, 2024 (the hole at 2022), W = 5 and L = 4 so the first possible origin is 2014 (years 2011 to 2014), and that origins need an observed target year. Recompute with the code above.

| h | Origins (labelled) | Folds with min 3 training origins: test origin -> training origins |
|---|---|---|
| 1 | 2014..2020, 2023 (8) | 2017 -> 2014-2016; 2018 -> 2014-2017; 2019 -> 2014-2018; 2020 -> 2014-2019; 2023 -> 2014-2020 (2021 and 2022 are not origins) |
| 2 | 2014..2019, 2021 (7) | 2017 -> 2014-2015 is only 2 training origins (excluded with min 3); 2018 -> 2014-2016; 2019 -> 2014-2017; 2021 -> 2014-2019 |
| 3 | 2014..2018, 2020, 2021 (7) | 2020 -> 2014-2017; 2021 -> 2014-2018 (a fold for 2018 would have only 2014, 2015) |

Lessons: with L = 4 and the hole there are only about 1 to 5 test origins; a longer horizon leaves fewer. Report results per fold and the number of products and positives in each. A smaller L (3) or h = 1 gives more folds, at a cost in label quality; this trade-off belongs in the paper. A hold-out of the final available origin(s) must stay untouched until the end.

**Product-level leakage.** The same product appears at several origins. This is acceptable in a forecasting set-up and must be stated; a robustness run holds out a random subset of products completely.

**Class imbalance.** Relative labels fix the positive rate by design. For absolute labels compute `pos_weight` from the training fold only:

```python
# untested - run the profiling cells first
def class_weights(y):
    y = pd.Series(y).dropna(); pos, neg = (y == 1).sum(), (y == 0).sum()
    return dict(scale_pos_weight=float(neg / max(pos, 1)),                  # xgboost / lightgbm
                class_weight={0: 1.0, 1: float(neg / max(pos, 1))})         # sklearn RandomForest
```
Do not use SMOTE as a default (synthetic rows break the time structure). Use PR-AUC and F1, not accuracy.

**Scaling, winsorising, imputation, encoding: fit on the training fold only.** Trees need no scaling and handle NaN natively in XGBoost and LightGBM; linear/logistic baselines and (if the installed scikit-learn lacks NaN support) Random Forest need imputation. Chapter target encoding is also fitted inside the fold.

```python
# untested - run the profiling cells first
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

FEATURES = ['lag_logv_0', 'lag_logv_1', 'lag_logv_2', 'lag_logv_3', 'yoy_lag_0', 'yoy_lag_1', 'yoy_lag_2',
            'cagr_past_2', 'cagr_past_3', 'volatility', 'trend_slope', 'momentum', 'consistency_past',
            'share_total', 'share_chapter', 'share_change2', 'n_markets', 'n_markets_chg2', 'top1_share', 'hhi',
            'age', 'zero_share', 'chapter_id']

def fit_winsor(train, cols, lo_hi=CFG['winsor']):
    return {c: tuple(train[c].quantile(lo_hi)) for c in cols}
def apply_winsor(df, lims):
    df = df.copy()
    for c, (lo, hi) in lims.items():
        df[c] = df[c].clip(lo, hi)
    return df

def fit_target_encoding(train, col='chapter_id', target='label', smooth=20):
    gm = train[target].mean(); g = train.groupby(col)[target].agg(['mean', 'size'])
    enc = (g['size'] * g['mean'] + smooth * gm) / (g['size'] + smooth)
    return enc.to_dict(), gm
def apply_target_encoding(df, enc, gm, col='chapter_id'):
    return df[col].map(enc).fillna(gm)

linear_baseline = Pipeline([('imp', SimpleImputer(strategy='median', add_indicator=True)),
                            ('sc', StandardScaler()),
                            ('lr', LogisticRegression(max_iter=2000, class_weight='balanced'))])
# fit linear_baseline on the training fold only, then predict on valid/test (the pipeline learns medians/scales from train)
```

**Ranking-task format.** Ranking models (XGBRanker, LGBMRanker, or evaluating any model by Precision@K per origin) need one group per origin: rows sorted by origin, group sizes in the same order, and integer relevance labels.

```python
# untested - run the profiling cells first
def to_ranking_format(df, features=FEATURES, rel_col='relevance'):
    d = df[df.is_labelled].sort_values(['origin', 'pid']).reset_index(drop=True)
    group_sizes = d.groupby('origin', sort=True).size().to_numpy()
    return d[features], d[rel_col].astype(int), group_sizes, d[['pid', 'origin']]
# usage (modelling step, not here): lightgbm.LGBMRanker().fit(X, y, group=group_sizes)
```

### 6.7 Putting it together for HS-6

```python
# untested - run the profiling cells first
V  = wide(panel_hs6, 'value_usd'); NM = wide(panel_hs6, 'n_markets')
HH = wide(panel_hs6, 'hhi');       TP = wide(panel_hs6, 'top1_share')
chapter = panel_hs6['chapter'].groupby(level='pid').first().reindex(V.index)

obs = COMPLETE_FY
for h in CFG['horizons']:
    origins = available_origins(V, h, obs)
    print('h =', h, 'origins:', origins)
    ds = build_dataset(origins, h, V, NM, HH, TP, chapter, panel_hs6)
    folds = expanding_folds(origins, h)
    ds.to_parquet(DIRS['processed'] / f'train_hs6_h{h}.parquet', index=False)
    json.dump(folds, open(DIRS['processed'] / f'folds_hs6_h{h}.json', 'w'))
    lab = ds[ds.is_labelled]
    print(f'  rows (eligible) = {len(ds)}, labelled = {len(lab)}, positives = {int((lab.label == 1).sum())}')
    print('  per origin:', lab.groupby('origin').agg(n=('pid', 'size'), pos=('label', 'sum')).to_dict('index'))
    print('  folds:', [(f['test'], len(f['train'])) for f in folds])
```

### 6.8 Unit tests of the growth functions (use the worked examples)

```python
# untested - run the profiling cells first
def cagr(v0, v1, n): return (v1 / v0) ** (1.0 / n) - 1
assert abs(cagr(10.0, 14.5, 4) - 0.0973) < 5e-4                       # 6.1 example: 9.7%
assert abs(cagr(8.0, 10.0, 2) - 0.1180) < 5e-4                        # gap example: 11.8%
assert abs(cagr(2.0, 3.0, 3) - 0.1447) < 5e-4                         # label example: 14.5%
yoy_ex = [11/10 - 1, 10.5/11 - 1, 12.6/10.5 - 1, 14.5/12.6 - 1]
assert [round(x, 3) for x in yoy_ex] == [0.1, -0.045, 0.2, 0.151]
assert sum(x > 0 for x in yoy_ex) / len(yoy_ex) == 0.75
```

---

## 7. Final training-ready outputs

### 7.1 Files, schemas, dtypes

`train_hs6_h{h}.parquet` (one row per eligible product x origin; `is_labelled` marks rows usable for training/testing; unlabelled eligible rows exist for the latest origin(s) and are the scoring set for the opportunity list). The HS-8 equivalent is produced by repeating 6.7 with `panel_hs8` (robustness).

| Column | Type | Unit / meaning |
|---|---|---|
| `pid` | string | HS-6 product family id (or HS-6 code if no concordance) |
| `origin` | int16 | forecast origin fiscal year (start year) |
| `lag_logv_0..3` | float32 | natural log of nominal US$ value at t-k (NaN if unobserved or 0) |
| `yoy_lag_0..2` | float32 | YoY fraction (0.10 = +10%) |
| `cagr_past_2`, `cagr_past_3` | float32 | past CAGR fraction, gap-aware |
| `volatility` | float32 | std of ln-differences over window |
| `trend_slope` | float32 | OLS slope of ln V per year |
| `momentum` | float32 | YoY_t minus earlier mean YoY |
| `consistency_past` | float32 | share in [0, 1] |
| `share_total`, `share_chapter` | float32 | share in [0, 1] |
| `share_change2` | float32 | change in share points |
| `n_markets`, `n_markets_chg2` | float32 / int | destination count; 2-year change |
| `top1_share`, `hhi` | float32 | in [0, 1] |
| `age` | float32 | years since first positive observed year |
| `zero_share` | float32 | in [0, 1] |
| `n_hist_pos` | int8 | observed positive years in window (eligibility, not a feature) |
| `chapter_id` | int8 | HS chapter number |
| `v_t_usd` | float64 | nominal US$ at origin (eligibility, meta) |
| `fwd_cagr` | float32 | forward CAGR over h years (regression target; NaN if unlabelled) |
| `fwd_consistency` | float32 | share of positive YoY in (t, t+h] |
| `label_abs`, `label_rel`, `label` | float -> Int8 | classification targets (1 = high growth); `label` = the mode in config |
| `relevance` | float -> Int8 | within-origin quintile 0..4 for ranking objectives |
| `eligible`, `is_labelled` | bool | scoring set / training-testing set |

Set compact dtypes before saving (`astype('float32')`, `Int8`); keep `v_t_usd` as float64.

### 7.2 Data dictionary

Write the table above to `processed/data_dictionary.csv` and add for every feature one line "formula, window, available at t (yes)". Add the panel columns (`value_usd`, `n_markets`, `hhi`, `top1_share`, `year_observed`, `is_complete_year`, `chapter`, `in_model_chapters`, `is_rmg_chapter`).

### 7.3 Shapes to print and sanity checks

```python
# untested - run the profiling cells first
def sanity_report(ds, V, h, cfg=CFG):
    lab = ds[ds.is_labelled]
    print('shape:', ds.shape, '| labelled:', len(lab))
    print('origins:', sorted(ds.origin.unique()))
    print('per-origin n / positives / positive rate:')
    print(lab.groupby('origin').agg(n=('pid', 'size'), pos=('label', 'sum'), rate=('label', 'mean')).round(3))
    print('NaN share per feature:'); print(ds[FEATURES].isna().mean().round(3).sort_values(ascending=False).head(12))
    # hard checks
    assert not ds.duplicated(['pid', 'origin']).any(), 'duplicate product-origin rows'
    assert (lab.v_t_usd >= cfg['bmin_usd'] - 1e-6).all(), 'label given below B_min'
    assert (lab.n_hist_pos >= cfg['L']).all(), 'history rule violated'
    assert lab.label.isin([0, 1]).all(), 'labels must be 0/1 where labelled'
    assert lab.fwd_cagr.notna().all(), 'labelled row without forward CAGR'
    assert (ds.loc[~ds.is_labelled, 'label'].isna()).all(), 'label present on an unlabelled row'
    assert set(ds.origin.unique()) <= set(COMPLETE_FY), 'origin in a non-complete year'
    assert ((lab.origin + h).isin(COMPLETE_FY)).all(), 'target year not complete'
    assert (lab.fwd_cagr >= -1 - 1e-9).all(), 'CAGR below -100%'
```

Leakage test (the key one): recompute features with every column after t set to NaN and compare.

```python
# untested - run the profiling cells first
def leakage_test(t, V, NM, HH, TP, chapter, panel, tol=1e-9):
    full = make_features(t, V, NM, HH, TP, chapter)
    cut = [c for c in V.columns if c > t]
    V2, N2, H2, T2 = (m.copy() for m in (V, NM, HH, TP))
    for m in (V2, N2, H2, T2):
        m.loc[:, cut] = np.nan
    trunc = make_features(t, V2, N2, H2, T2, chapter)
    pd.testing.assert_frame_equal(full, trunc, check_exact=False, atol=tol, rtol=tol)
    print(f'origin {t}: features unchanged when data after t are removed')

for t in available_origins(V, 1, COMPLETE_FY)[:3]:
    leakage_test(t, V, NM, HH, TP, chapter, panel_hs6)
```

Further checks: (1) re-derive one product's CAGR by hand from the panel and compare with `fwd_cagr`; (2) the annual panel total per FY matches the release totals (5.2); (3) the HS-8 and HS-6 panels agree on totals; (4) the share of rows with `NaN` in key features by origin (a jump signals a data problem).

### 7.4 Definition of done

- [ ] Inventory has 230 rows; 1 excluded (.jpg); no unmapped period; magic bytes agree with extensions (or exceptions explained).
- [ ] `reports/profile_notes.md` answers the five questions of 2.3; each decision-table row that fired is documented.
- [ ] All 229 workbooks parsed (or each failure explained); release-level validation passes for every release used.
- [ ] The meaning of r-numbers and parts is established (diagnosis in 4.2) and the release rule is confirmed or replaced.
- [ ] `fy_status.csv` reviewed; complete years listed; FY2022-23 and FY2025-26 status resolved and stated.
- [ ] Country table reviewed; `country_map.csv` written; non-market rows identified.
- [ ] HS-edition churn analysed; `ed_of_fy` filled; concordance applied with matched value share reported (or the lack of one declared).
- [ ] Panel built at HS-6 and HS-8; panel totals reconcile with the releases.
- [ ] Reference label configuration committed before any model result; sensitivity table produced for a coarse grid.
- [ ] Training tables and folds written; `sanity_report` and `leakage_test` pass; unit tests pass.
- [ ] `config.yaml`, hashes, package versions and `run_manifest.json` saved.

---

## 8. Colab runbook

### 8.1 Ordered notebooks (times and RAM are expectations to be replaced by measurements, not results)

| # | Notebook / cells | Content | Expected RAM / time (ASSUMPTION) | Failure handling |
|---|---|---|---|---|
| 00 | Setup | 1.4 mount, installs, version print, config dump | under 1 GB, about a minute | If the mount fails, restart runtime and re-authorise; if installs fail, restart after install |
| 01 | Upload check and local copy | 1.3 rsync, file count 230, sizes | disk 421 MB, a few minutes | Count mismatch: re-upload the missing files; Bengali names garbled: re-upload without ZIP |
| 02 | Inventory and profiling | 2.1 to 2.3 | under 2 GB; hashing 421 MB takes a few minutes | Unmapped periods: add spellings to `_MONTH_SRC`; stop at the decision table and write `profile_notes.md` |
| 03 | Parse | 3.2 to 3.4 | one workbook at a time; peak a few hundred MB (xlsx streaming); total time unknown, run in batches with `limit` | Parse error: logged, loop continues; fix the parser per decision table and re-run (done files are skipped) |
| 04 | Releases, core, fy_status | 4.2, 4.6 | one (FY, cutoff) group in memory | Release validation failures: inspect `validation_release_*.csv`; do not proceed to the panel with unexplained failures |
| 05 | Cleaning, countries, HS, concordance | 4.3 to 4.5, 5.1 | annual rows only (13 to 14 years x many rows); keep under about 4 GB | If memory is tight, drop `country_name`, use categorical dtypes, process by FY |
| 06 | Panels | 5.2, 5.3 | small (products x 17 years) | Reconciliation mismatch: check cleaning log and country map |
| 07 | Labels, features, folds, sanity | 6.x, 7.x | small to moderate; sensitivity grid may be slow: run a coarse grid first | Failing assertion: fix before modelling, never relax the assertion |

If a runtime reset occurs, re-run notebooks 00 and 01, then continue at the first notebook whose outputs are missing (every step checks for existing outputs). Keep the code cells in a notebook (or `code/*.py`) imported at the top of each notebook so that function definitions survive resets.

### 8.2 Reproducibility record

```python
# untested - run the profiling cells first
def write_manifest():
    man = dict(
        created=dt.datetime.now().isoformat(timespec='seconds'),
        seed=CFG['seed'], config=CFG,
        n_raw_files=int((inv.kind == 'data').sum()),
        raw_hashes_sha256=dict(zip(inv.file_name, inv.get('sha256', ''))),
        python=sys.version,
        packages={m: getattr(importlib.import_module(m), '__version__', 'n/a')
                  for m in ['pandas', 'numpy', 'pyarrow', 'xlrd', 'openpyxl', 'sklearn', 'xgboost', 'lightgbm']},
        complete_fy=COMPLETE_FY,
        outputs={p.name: sha256(p) for p in sorted(DIRS['processed'].glob('*.parquet'))},
    )
    (DIRS['reports'] / 'run_manifest.json').write_text(json.dumps(man, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
write_manifest()
```

### 8.3 `config.yaml` fields

`seed`, `fy_convention`, `annual_cutoff_month`, `complete_fy_override`, `val_rel_tol`, `val_abs_tol_per_row`, `release_rule`, `level_main`, `level_robust`, `non_modelling_chapters`, `rmg_chapters`, `ed_of_fy`, `horizons`, `h_ref`, `bmin_usd`, `bmin_grid`, `g_star`, `g_grid`, `q_top`, `q_grid`, `c_star`, `c_grid`, `L`, `L_grid`, `W`, `label_mode`, `winsor`, `min_train_origins`, `outlier_z`. Raw-file hashes and package versions go to `run_manifest.json`. The raw EPB files may have their own terms of use (not verified); do not publish them with the code.

---

## 9. Risks and assumptions

| Assumption | How to test | Fallback |
|---|---|---|
| File names give correct FY and period | Compare totals by cutoff within each FY (4.6); look for a period inside the workbook | Treat unconfirmed releases as partial; override by hand in `complete_fy_override` |
| Jul-Jun release = full fiscal year | Monotonic cumulative totals; Jul-Jun total larger than Jul-May | Mark FY partial and exclude from labels |
| FY2013-14 single file is Jul-Jun | Total compared with neighbours and with FY2012-13 and FY2014-15 | Exclude the year; it is then another hole |
| FY2022-23 full-year release missing | Coverage matrix; search other files for a late cutoff | Gap-aware CAGR (endpoints only), no filling; run a sensitivity excluding windows that cross the hole |
| FY2025-26 may be complete (13 files) | Profile its latest cutoff and validate | If complete: 14 years and one more origin; otherwise partial |
| Old .xls layout equals the .xlsx layout | Profiling cell (2.3) | `parse_layout_B` per era (decision table) |
| Parts `_01.._06` are splits (maybe due to the 65,536-row limit of .xls) | Diagnosis (4.2): disjoint country sets, orphan rows | If revisions: apply the release rule; if both: handle each by group |
| Highest release id = latest revision | `release_resolution_diag.csv`, `rev_total_abs_change_share`; check release ids vs. publication logic | Use the lowest id, or the file with the largest total, and report the difference as a sensitivity |
| 8-digit rows reconcile with totals within rounding | `validate` (3.3) | Investigate missing parts or lines; never use a failing release in the panel |
| Absent product-year = zero export | List products with large V(t-1), V(t+1) and absent V(t) (4.3) | Concordance (4.5); treat such products as unknown (NaN) and exclude from labels |
| HS edition dates and Bangladesh's adoption timing | Code churn spikes (4.5); EPB/customs sources | Strategy B: stable codes only or HS-4 aggregation; state limitation |
| WCO concordance is available and matches the codes used | Matched value share per FY | Report share; fall back to stable-code strategy |
| Country labels contain aggregate/unspecified rows | Country table review (4.4) | `is_market=False` for them; exclude from `n_markets` and HHI |
| All values are nominal US$ and not rounded to thousands | Totals vs published EPB annual totals, if available (not verified to exist) | Rescale or stop |
| Nominal growth approximates volume growth | Deflated run (4.7); quantities if found | State as a limitation |
| Shock years (COVID FY2019-20; FY2024-25 disruption) distort growth | Year table in 4.8; windows with and without them | Relative (top-q) labels; exclude windows in a robustness run |
| Few origins are enough for evaluation | Fold tables (6.6) recomputed from the panel | Use h = 1 or L = 3 for more folds; report per-fold results and wide uncertainty; do not overstate model differences |
| Small-base products drive the label | Sensitivity over `bmin_grid` (6.5) | Raise B_min; use a share-of-exports B_min |
| Free Colab limits (RAM, disconnects) | Memory prints, timing logs | Per-file processing, Parquet checkpoints, categorical dtypes, process by FY |
| Raw-data redistribution is allowed | Check EPB terms (not verified) | Share only processed derived tables, if permitted |
