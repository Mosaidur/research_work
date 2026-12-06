# Dataset Preprocessing Plan (Google Colab): Paper 4

Paper: Explainable AI-Based Assessment of Export Market Concentration and Destination Diversification in Bangladesh (IEEE Track 5).

Scope: take the raw EPB country-wise export files in `C:\Resreach\data\raw` to a **model-ready dataset** for HHI / market shares, destination growth, K-Means, hierarchical clustering, Random Forest and SHAP. This file is consistent with `implementation_plan.md` and `research_plan.md` in this folder and with `C:\Resreach\IMPLEMENTATION_PLAN.md`. It adds Colab-specific, executable detail.

## How to read this document

- **VERIFIED** facts come from direct inspection (listed in section 0.2). Everything else is an **ASSUMPTION** and is marked as such.
- **No code in this file has been executed.** Python is not installed on the author's PC and nothing could be run here. Every code block starts with `# UNTESTED - run the profiling cells first`. Expect small fixes. Each block has asserts or prints so that failures are visible.
- **No results are claimed.** All worked examples are hypothetical. No number below describes the real data unless it is listed under VERIFIED.
- External (non-EPB) variables are labelled **external / unverified**.

---

## 0. Purpose, inputs, outputs

### 0.1 Purpose
Produce, reproducibly and with an audit trail, (a) a clean long table of country x HS-code x fiscal-year export values, (b) a destination x product x year cube, and (c) model-ready tables for concentration indices, clustering and the Random Forest + SHAP study (RQ1 to RQ4 in `research_plan.md`).

### 0.2 Inputs (VERIFIED unless marked)
- `C:\Resreach\data\raw`: 230 files = 131 `.xls` (binary), 98 `.xlsx`, 1 `.jpg` (screenshot, exclude). About 421 MB.
- Filename pattern: `<FY short>_<FY long>[-](<period>)_r<report id>_<NN part>_Country_Wise_Export_Goods[...]`, e.g. `2017-18_2017-2018(জুলাই-অক্টোবর)_r167_01_Country_Wise_Export_Goods.xlsx`. Bengali month names with spelling variants (জানুয়ারী/জানুয়ারি, ফ্রেবুয়ারি/ফেব্রুয়ারি, stray `্`, trailing `-`, a few English such as `July-April`).
- Files per FY (names only): 2010-11:1; 2011-12:12; 2012-13:12; 2013-14:1; 2014-15:12; 2015-16:72 (12 periods x 6 parts); 2016-17:12; 2017-18:12; 2018-19:13; 2019-20:12; 2020-21:12; 2021-22:12; 2022-23:5; 2023-24:12; 2024-25:12; 2025-26:13; 2026-27:4. `.xls` up to FY2018-19; `.xlsx` after.
- ONE `.xlsx` inspected in detail (2017-18 Jul-Oct, `r167_01`): sheets `Country Details`, `Country Summary`, `2 Digit`, `4 Digit`, `6 Digit`, `8 Digit`.
  - `Country Details`: 28,658 rows, columns A:B only. A1 = `Value US$`; B3 holds a header string like `AE:UNITED ARAB EMIRATES` (pivot-style artefact). From row 4, column A is a label and B the US$ value: country row (`AE: UNITED ARAB EMIRATES` = country total), then HS chapter (2-digit), heading (4), subheading (6), tariff line (8), then the next country; last row `Total`. Label format `CODE: description` with inconsistent spacing after the colon (regex must allow an optional space). Level = code length (2/4/6/8; two letters = country). Values rounded to 2 decimals.
  - `8 Digit` sheet: per country only 8-digit rows, unrounded floats.
  - `Country Summary` (183 rows) looked misaligned in the inspected file (`AF:AFGHANISTAN` shows the UAE total): **unreliable until checked**.
  - 359 country-like strings in the shared strings (duplicates across sheets included).

### 0.3 NOT verified (to be settled by the profiling cells in section 2)
Older `.xls` layout; meaning of `r`-numbers and parts `_01.._06`; whether a period appears in several files; whether aggregates/regions or non-country entries (ship stores, "NES") appear among country rows; country-code changes over time; HS edition per year; monthly figures; quantity.

### 0.4 Outputs (all Parquet unless noted; see section 7 for schemas)
`inventory.csv`, `layout_report.csv`, per-file parsed Parquet (interim), `export_long_clean.parquet`, `country_map.csv`, `cleaning_log.csv`, `dest_year.parquet`, `dest_chapter_year.parquet`, `dest_hs6_year.parquet`, `concentration_by_year.parquet`, `features_destination_year.parquet`, `cluster_profiles.parquet`, `rf_dataset_T1/T2/T3.parquet`, `splits.json`, `config.yaml`, `data_hashes.json`.

### 0.5 Flow

```
 raw/ (230 files: .xls + .xlsx, 1 .jpg excluded)
   |
   v  [2] inventory: parse FY / period / release id / part (NFC + Bengali month map)
 inventory.csv + coverage matrix + flags + layout probe (1 .xls, 1 .xlsx)
   |
   v  [3] parse 'Country Details' with a state machine (country -> HS2/4/6/8), file by file
 interim/parsed/<file_id>.parquet  (long: fy, cutoff, release, part, iso2, hs_level, hs_code, value)
   |        \-> per-file validation (children vs parent), failure report
   v  [4] clean: drop non-data rows, resolve parts/releases, negatives/zeros/NaN,
      country harmonisation (ISO2->ISO3, aggregates), HS hygiene, fiscal-year/full-year flag
 processed/export_long_clean.parquet
   |
   v  [5] cube X[c, p, t]  (country x product x fiscal year), totals, shares, top-N, sparsity filters
 dest_year / dest_chapter_year / dest_hs6_year
   |
   +--> [6a] concentration metrics (HHI, N_eff, entropy, growth, entry/exit) --> concentration_by_year
   +--> [6b] destination features (+ external covariates by ISO3-year) --> features_destination_year
   +--> [6c] destination profiles --> K-Means / hierarchical inputs --> cluster_profiles
   +--> [6d] targets T1/T2/T3 + time split + feature groups --> rf_dataset_* (for RF + SHAP)
```

---

## 1. Colab setup

### 1.1 Drive layout and uploading 421 MB
Do **not** push the raw data through Git (421 MB; GitHub warns on large files, and the data are not needed in the repository). Keep raw files on Google Drive; keep only code, config and small processed outputs in Git.

Upload options (choose one):
1. Drive web UI: drag the folder `C:\Resreach\data\raw` into `MyDrive/paper4_epb/raw/` (uploads many files; keep the browser open until finished).
2. Google Drive for desktop: sync folder, then copy files into `paper4_epb/raw/`.
3. Zip first (`raw.zip`), upload the single file, unzip in Colab (`!unzip -q raw.zip -d ...`). Bengali filenames may be mangled by some zip tools: after unzipping, check the file count (230) and that names parse (section 2).

Drive layout:
```
MyDrive/paper4_epb/
  raw/         # 230 files, read-only by convention
  interim/     # parsed/<file_id>.parquet, inventory/, validation/
  processed/   # export_long_clean, cube tables, features, rf datasets
  external/    # WDI, CEPII, tariff, RTA, ISO tables (each with source note)
  reports/     # coverage, validation, missingness, figures
  code/        # epb_lib.py etc. (also in Git)
  configs/     # config.yaml
```
Drive file I/O with hundreds of small reads is slow: copy `raw/` to Colab local disk (`/content/raw_local`) at the start of each session, and write checkpoints back to Drive.

### 1.2 Cell: mount, folders, seeds
```python
# UNTESTED - run the profiling cells first
from google.colab import drive
drive.mount('/content/drive')

import os, sys, json, random, pathlib, shutil, subprocess
import numpy as np

ROOT = pathlib.Path('/content/drive/MyDrive/paper4_epb')
for d in ['raw', 'interim/parsed', 'interim/inventory', 'interim/validation',
          'processed', 'external', 'reports', 'code', 'configs']:
    (ROOT / d).mkdir(parents=True, exist_ok=True)

RAW_DRIVE = ROOT / 'raw'
RAW = pathlib.Path('/content/raw_local')          # fast local copy
INTERIM, PROC, EXT, REP = ROOT/'interim', ROOT/'processed', ROOT/'external', ROOT/'reports'

# copy raw to local disk (skips files already copied)
subprocess.run(['rsync', '-a', str(RAW_DRIVE) + '/', str(RAW) + '/'], check=True)
n_files = sum(1 for _ in RAW.iterdir())
print('files in raw_local:', n_files)
assert n_files == 230, 'expected 230 files (VERIFIED count); check the upload'

SEED = 42
os.environ['PYTHONHASHSEED'] = str(SEED)
random.seed(SEED); np.random.seed(SEED)
```

### 1.3 Cell: packages and pinning
Colab already ships pandas, numpy, scikit-learn, scipy, matplotlib, seaborn, pyarrow. Install what is missing:
```python
# UNTESTED - run the profiling cells first
# xlrd >= 2 reads legacy .xls only; openpyxl reads .xlsx.
!pip -q install xlrd openpyxl pyarrow shap pycountry tqdm pyyaml

import importlib.metadata as md
pkgs = ['xlrd','openpyxl','pyarrow','pandas','numpy','scikit-learn','scipy',
        'shap','matplotlib','seaborn','pycountry']
versions = {p: md.version(p) for p in pkgs}
print(versions)
json.dump({'python': sys.version, **versions}, open(REP/'env_versions.json', 'w'), indent=2)
```
Pinning: after the **first successful full run**, write the printed versions into `configs/requirements.txt` as `pkg==version` and install from that file at the start of every later session (`!pip install -r ...`). Do not guess versions in advance. Colab's base image changes over time, so the saved `env_versions.json` is the reproducibility record. Restarting the runtime after `pip install` is sometimes required (Colab prompts).

### 1.4 Checkpointing rules
- Every stage writes to Drive (`interim/` or `processed/`) and **skips work already done** (file exists and `force=False`).
- Per-file Parquet for parsing (a crash or the ~12 GB RAM limit never loses finished files).
- Colab disk is ephemeral: nothing important lives only in `/content`.
- Keep a `reports/run_log.jsonl` (append one JSON line per stage: timestamp, stage, counts).

```python
# UNTESTED - run the profiling cells first
import time, datetime
def log_stage(stage, **kw):
    rec = {'ts': datetime.datetime.utcnow().isoformat(), 'stage': stage, **kw}
    with open(REP/'run_log.jsonl', 'a', encoding='utf-8') as f:
        f.write(json.dumps(rec, ensure_ascii=False, default=str) + '\n')
```

---

## 2. File inventory

### 2.1 What and why
Parse every filename into fiscal year, period, cutoff month, report id (`r<NN>`), part (`_NN`), extension. Bengali month names are normalised with Unicode NFC (Windows/macOS/Drive may deliver different normalisation forms) and invisible joiners (ZWNJ/ZWJ) are removed before lookup. **Unmapped names stop the pipeline** (no guessing). The `.jpg` is excluded. A coverage matrix (FY x cutoff month) shows what exists.

### 2.2 Cell: month map and filename parser
```python
# UNTESTED - run the profiling cells first
import re, unicodedata
import pandas as pd

def nfc_clean(s: str) -> str:
    s = unicodedata.normalize('NFC', s)
    s = s.replace('\u200c', '').replace('\u200d', '')      # ZWNJ, ZWJ
    s = re.sub(r'\s+', ' ', s)
    return s.strip()

def tok_clean(t: str) -> str:
    """Normalise one month token: NFC, no spaces, strip trailing '-' and a stray trailing hasanta."""
    t = nfc_clean(t).strip(' -_.')
    t = t.rstrip('\u09cd')                 # stray virama at the END only; internal ones are real (e.g. ফ্রেবুয়ারি)
    return t.lower()

_BN = {
    # month number: spelling variants (add more only after an unmapped-token report)
    1:  ['জানুয়ারি', 'জানুয়ারী', 'জানুয়ারি'],
    2:  ['ফেব্রুয়ারি', 'ফেব্রুয়ারী', 'ফ্রেবুয়ারি', 'ফ্রেবুয়ারী', 'ফেব্রুয়ারি'],
    3:  ['মার্চ'],
    4:  ['এপ্রিল'],
    5:  ['মে'],
    6:  ['জুন'],
    7:  ['জুলাই'],
    8:  ['আগস্ট', 'আগষ্ট'],
    9:  ['সেপ্টেম্বর', 'সেপ্টেম্বার'],
    10: ['অক্টোবর', 'অক্টোবার'],
    11: ['নভেম্বর', 'নভেম্বার'],
    12: ['ডিসেম্বর', 'ডিসেম্বার'],
}
_EN = {1:['january','jan'], 2:['february','feb'], 3:['march','mar'], 4:['april','apr'],
       5:['may'], 6:['june','jun'], 7:['july','jul'], 8:['august','aug'],
       9:['september','sep','sept'], 10:['october','oct'], 11:['november','nov'], 12:['december','dec']}

MONTH_MAP = {}
for m, names in {**{k: v for k, v in _BN.items()}}.items():
    for n in names: MONTH_MAP[tok_clean(n)] = m
for m, names in _EN.items():
    for n in names: MONTH_MAP[tok_clean(n)] = m

# NOTE: the 'ASSUMPTION' is that these spellings cover all variants; the unmapped report decides.

FN_RE = re.compile(
    r'^(?P<fy_short>\d{4}-\d{2})_(?P<fy_long>\d{4}-\d{4})-?\s*\((?P<period>[^)]*)\)'
    r'(?:_r(?P<rid>\d+))?(?:_(?P<part>\d{2}))?_Country_Wise_Export_Goods', re.U)

def split_period(period: str):
    p = nfc_clean(period)
    toks = [t for t in re.split(r'\s*[-\u2013\u2014]\s*|\s+to\s+', p) if t.strip(' -')]
    return toks

def parse_filename(path: pathlib.Path):
    name = nfc_clean(path.name)
    rec = dict(name_nfc=name, ext=path.suffix.lower(), size_mb=round(path.stat().st_size/1e6, 3),
               rel_path=str(path.relative_to(RAW)))
    rec['is_data'] = rec['ext'] in ('.xls', '.xlsx')
    m = FN_RE.match(name)
    if not rec['is_data'] or not m:
        rec.update(flag='not_data_file' if not rec['is_data'] else 'filename_no_match')
        return rec
    d = m.groupdict()
    toks = split_period(d['period'])
    months = [MONTH_MAP.get(tok_clean(t)) for t in toks]
    unmapped = [t for t, mm in zip(toks, months) if mm is None]
    rec.update(fy_short=d['fy_short'], fy_long=d['fy_long'], period_raw=d['period'],
               fy_start=int(d['fy_short'][:4]),
               release_id=int(d['rid']) if d['rid'] else -1,
               part=int(d['part']) if d['part'] else -1,
               start_month=months[0] if months else None,
               cutoff_month=months[-1] if months else None,
               unmapped_tokens='|'.join(unmapped), flag='')
    flags = []
    if unmapped: flags.append('unmapped_month')
    if rec['start_month'] is not None and rec['start_month'] != 7: flags.append('start_not_july')
    if d['fy_long'][:4] != d['fy_short'][:4]: flags.append('fy_mismatch')
    if not d['rid']: flags.append('no_release_id')
    if not d['part']: flags.append('no_part')
    rec['flag'] = ';'.join(flags)
    return rec

inv = pd.DataFrame([parse_filename(p) for p in sorted(RAW.iterdir()) if p.is_file()])
inv.insert(0, 'file_id', [f'f{i:03d}' for i in range(len(inv))])

# sanity prints
print(inv.shape); print(inv.ext.value_counts())
print('excluded (not data):', (~inv.is_data).sum())
print('flag counts:\n', inv.flag.value_counts())
bad = inv[inv.flag.str.contains('unmapped_month|filename_no_match', na=False)]
print(bad[['name_nfc', 'period_raw', 'unmapped_tokens']].to_string())
assert len(bad) == 0, 'Fix MONTH_MAP / FN_RE for the files above (do not guess), then re-run.'

# cumulative-release check: cutoff month expressed as month index within FY (Jul=1 ... Jun=12)
inv['fy_month_idx'] = ((inv.cutoff_month - 7) % 12) + 1
inv.to_csv(INTERIM/'inventory'/'inventory.csv', index=False, encoding='utf-8-sig')
```
`file_id` depends on sort order of the raw folder: if files are added later, re-run the inventory and delete stale interim files (or key interim files by a hash of `name_nfc`; see section 8.2).

### 2.3 Cell: coverage matrix and release/part structure
```python
# UNTESTED - run the profiling cells first
d = inv[inv.is_data]
cov_files = d.pivot_table(index='fy_start', columns='fy_month_idx', values='file_id',
                          aggfunc='count', fill_value=0)
print('files per FY x cutoff (fiscal-month index: 1=Jul ... 12=Jun):\n', cov_files)

struct = (d.groupby(['fy_start', 'cutoff_month'])
            .agg(n_files=('file_id', 'count'), n_release=('release_id', 'nunique'),
                 n_part=('part', 'nunique'), exts=('ext', lambda s: ','.join(sorted(set(s)))))
            .reset_index())
print(struct.to_string())
print('FY x full-year (cutoff June) availability:')
print(d.assign(is_june=(d.cutoff_month == 6)).groupby('fy_start').is_june.any())
struct.to_csv(REP/'coverage_fy_cutoff.csv', index=False)
```
Expected-but-unverified: 12 cutoffs per FY in most years; FY2010-11, FY2013-14 (1 file each) and FY2022-23 (5 files) are likely incomplete or single-release; FY2018-19 and FY2025-26 have 13 files (one extra release or a duplicate period); FY2026-27 is partial. Do **not** assume which; read the table.

### 2.4 Cell: layout profiling (open ONE .xls and ONE .xlsx)
This is the first time the `.xls` layout is looked at. It settles the unverified facts in section 0.3.
```python
# UNTESTED - run the profiling cells first
import openpyxl, xlrd
LABEL_RE = re.compile(r'^\s*([A-Za-z0-9]{2,8})\s*:\s*(.*?)\s*$')

def probe(path, nshow=12):
    path = pathlib.Path(path); ext = path.suffix.lower()
    print('=' * 100); print(path.name, ext, f'{path.stat().st_size/1e6:.1f} MB')
    if ext == '.xlsx':
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        names = wb.sheetnames
        def rows(sn):
            ws = wb[sn]; ws.reset_dimensions()
            for r in ws.iter_rows(values_only=True): yield r
    else:
        wb = xlrd.open_workbook(path, on_demand=True)
        names = wb.sheet_names()
        def rows(sn):
            sh = wb.sheet_by_name(sn)
            for i in range(sh.nrows): yield tuple(sh.row_values(i))
    print('sheets:', names)
    for sn in names:
        allr = list(rows(sn))
        ncols = max((len(r) for r in allr), default=0)
        print(f'--- sheet {sn!r}: {len(allr)} rows, {ncols} cols')
        for r in allr[:nshow]: print('   ', r[:6])
        print('    ...'); 
        for r in allr[-3:]: print('   ', r[:6])
        if sn == 'Country Details':
            labs = [str(r[0]) if r and r[0] is not None else '' for r in allr]
            kinds = {'country': 0, 'hs2': 0, 'hs4': 0, 'hs6': 0, 'hs8': 0, 'other': 0}
            codes, odd = set(), set()
            for s in labs:
                m = LABEL_RE.match(s)
                if not m: kinds['other'] += 1; continue
                c = m.group(1)
                if c.isdigit() and len(c) in (2,4,6,8): kinds[f'hs{len(c)}'] += 1
                elif c.isalpha(): kinds['country'] += 1; codes.add(c); (odd.add(c) if len(c) != 2 else None)
                else: kinds['other'] += 1
            print('    label kinds:', kinds)
            print('    n distinct country codes:', len(codes), '| non-2-letter alpha codes:', sorted(odd))
            print('    first 10 country labels:', [s for s in labs if LABEL_RE.match(s) and LABEL_RE.match(s).group(1).isalpha()][:10])
            print('    rows whose label starts with "Total":', [s for s in labs if s.strip().lower().startswith(('total', 'grand'))])
    return names

one_xls  = RAW / inv[(inv.ext == '.xls')  & inv.is_data].iloc[0].rel_path
one_xlsx = RAW / inv[(inv.ext == '.xlsx') & inv.is_data].iloc[0].rel_path
sheets_xls  = probe(one_xls)
sheets_xlsx = probe(one_xlsx)
```
Also record, for **one file per FY and extension** (17 FYs x up to 2 extensions), the same `probe` summary into `layout_report.csv` (sheet names, whether `Country Details` exists, number of columns, label-kind counts). Do this in a loop once the single-file probe looks sane.

What to read off the profiling output, and what to decide:

| Question (unverified) | Evidence in the probe | Decision if yes | Decision if no |
|---|---|---|---|
| Does `.xls` have sheet `Country Details` with labels in col A and values in col B? | sheet list, first rows | use the same parser | write an `.xls`-specific column map in `LAYOUT` (section 3) |
| Is the header row/B3 artefact present in `.xls`? | first 12 rows | skipped automatically (no `CODE:` label in col A) | none |
| Are there non-2-letter alphabetic codes (aggregates)? | `non-2-letter alpha codes` | list for `country_map.csv` review (section 4.4) | none |
| Does the grand-total row exist? | `Total` print | used in validation | skip that check |
| Is `Country Summary` aligned? | compare with `Country Details` totals (cell below) | usable as a cross-check | ignore it, document |
| Do the parts `_01.._06` hold different countries, identical data, or different views? | cell in section 4.2 | see decision table in 4.2 | |
| Is the `r`-number a period id or a revision counter? | `n_release` per (FY, cutoff) in 2.3 | if it is a period id, `max release` rule is moot | if it is a revision, latest wins (ASSUMPTION) |
| Is there quantity? | extra columns beyond B | add a quantity column | value only (current assumption) |

Cell to test `Country Summary` alignment (optional; run only on the inspected `.xlsx` and one `.xls`):
```python
# UNTESTED - run the profiling cells first
def read_sheet(path, sheet, ncols=4):
    path = pathlib.Path(path)
    if path.suffix.lower() == '.xlsx':
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True); ws = wb[sheet]; ws.reset_dimensions()
        out = [r[:ncols] for r in ws.iter_rows(values_only=True)]
    else:
        wb = xlrd.open_workbook(path, on_demand=True); sh = wb.sheet_by_name(sheet)
        out = [tuple(sh.row_values(i))[:ncols] for i in range(sh.nrows)]
    return out
summ = read_sheet(one_xlsx, 'Country Summary')
print(summ[:8])   # then compare manually: does the code in col X match the total printed beside it?
```

---

## 3. Parsing to a long table

### 3.1 What and why
`Country Details` is a vertical hierarchy encoded in rows: a **state machine** carries the "current country" and attaches each HS row to it. Parsing is faithful (keeps NaN values, keeps country totals as `hs_level = 0`); cleaning happens later so every deletion is logged. Only `Country Details` is parsed; the `2/4/6/8 Digit` sheets are not needed (the 8-digit sheet has unrounded values and could be used later as an optional precision check).

Output columns: `fy_start, cutoff_month, release_id, part, source_file, country_iso2, country_name, hs_level, hs_code, description, value_usd, row_order` (plus `file_id`). `hs_level` is 0 for the country-total row, else 2/4/6/8. `hs_code` is a **string** (keep leading zeros). `row_order` is the sheet row number (1-based).

### 3.2 Cell: row iterator and parser
```python
# UNTESTED - run the profiling cells first
from collections import Counter
import math

# LAYOUT: per-extension (or per-FY) overrides after profiling. ASSUMPTION: same for .xls and .xlsx.
LAYOUT = {'.xlsx': dict(sheet='Country Details', label_col=0, value_col=1),
          '.xls':  dict(sheet='Country Details', label_col=0, value_col=1)}

def iter_rows(path, layout):
    ext = path.suffix.lower(); lc, vc = layout['label_col'], layout['value_col']
    if ext == '.xlsx':
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        ws = wb[layout['sheet']]; ws.reset_dimensions()          # dimension tag can be wrong in read-only mode
        for i, row in enumerate(ws.iter_rows(values_only=True), start=1):
            a = row[lc] if len(row) > lc else None; b = row[vc] if len(row) > vc else None
            yield i, a, b
        wb.close()
    elif ext == '.xls':
        wb = xlrd.open_workbook(path, on_demand=True)
        sh = wb.sheet_by_name(layout['sheet'])
        for i in range(sh.nrows):
            row = sh.row_values(i)
            yield i + 1, (row[lc] if len(row) > lc else None), (row[vc] if len(row) > vc else None)
        wb.release_resources()
    else:
        raise ValueError(ext)

def to_num(x):
    if x is None or x == '': return math.nan
    if isinstance(x, (int, float)): return float(x)
    s = str(x).replace(',', '').strip()
    if s in ('-', '--', '', 'NA', 'N/A'): return math.nan
    try: return float(s)
    except ValueError: return math.nan

LABEL_RE = re.compile(r'^\s*([A-Za-z0-9]{2,8})\s*:\s*(.*?)\s*$', re.S)   # optional space after colon

def parse_workbook(path, rec):
    """rec = inventory row (dict-like). Returns (DataFrame, meta dict)."""
    layout = LAYOUT[path.suffix.lower()]
    out, skipped = [], Counter()
    cur_iso = cur_name = None; grand_total = math.nan
    for r, a, b in iter_rows(path, layout):
        if a is None or (isinstance(a, float) and math.isnan(a)): skipped['blank_label'] += 1; continue
        label = unicodedata.normalize('NFC', str(a)).strip()
        if label == '': skipped['blank_label'] += 1; continue
        low = label.lower()
        if low in ('total', 'grand total') or low.startswith('total'):
            grand_total = to_num(b); skipped['total_row'] += 1; continue
        m = LABEL_RE.match(label)
        if not m: skipped['no_code_pattern'] += 1; continue          # header 'Value US$', titles, etc.
        code, desc = m.group(1), m.group(2)
        val = to_num(b)
        if code.isdigit():
            if len(code) not in (2, 4, 6, 8): skipped['odd_hs_length'] += 1; continue
            if cur_iso is None: skipped['hs_before_country'] += 1; continue
            lvl, hs = len(code), code
        elif code.isalpha():
            cur_iso, cur_name = code.upper(), desc
            if len(code) != 2: skipped['non2letter_country_code'] += 1   # keep, review in country_map
            lvl, hs = 0, ''
        else:
            skipped['unclassified_code'] += 1; continue
        if math.isnan(val): skipped['nan_value_kept'] += 1
        out.append((cur_iso, cur_name, lvl, hs, desc, val, r))
    df = pd.DataFrame(out, columns=['country_iso2', 'country_name', 'hs_level', 'hs_code',
                                    'description', 'value_usd', 'row_order'])
    df.insert(0, 'fy_start', int(rec['fy_start'])); df.insert(1, 'cutoff_month', int(rec['cutoff_month']))
    df.insert(2, 'release_id', int(rec['release_id'])); df.insert(3, 'part', int(rec['part']))
    df.insert(4, 'source_file', rec['name_nfc']); df.insert(5, 'file_id', rec['file_id'])
    df = df.astype({'fy_start': 'int16', 'cutoff_month': 'int8', 'release_id': 'int16', 'part': 'int8',
                    'hs_level': 'int8', 'value_usd': 'float64', 'row_order': 'int32'})
    for c in ['country_iso2', 'source_file', 'file_id']: df[c] = df[c].astype('category')
    return df, dict(skipped=dict(skipped), grand_total=grand_total, n_rows=len(df))
```

### 3.3 Cell: per-file validation (children vs parent)
Rule: for each country, the sum of chapter (2-digit) values should equal the country total; the sum of 4-digit rows under each chapter should equal the chapter, and so on. Values are rounded to 2 decimals, so tolerance grows with the number of children. Tolerance below is a **proposed starting value, not derived from data**. Mismatches are logged, **not forced**.
```python
# UNTESTED - run the profiling cells first
TOL_ABS_PER_CHILD = 0.01     # ASSUMPTION: rounding to 2 decimals => <= 0.005 per child; use 0.01 for safety
TOL_ABS_MIN = 1.0            # US$
TOL_REL = 1e-6

def _cmp(parent, child_sum, nchild, keys):
    j = parent.merge(child_sum, on=keys, how='left', suffixes=('_p', '_c'))
    j['value_c'] = j['value_c'].fillna(0.0)
    j['diff'] = j['value_p'] - j['value_c']
    j['tol'] = np.maximum(TOL_ABS_MIN, np.maximum(TOL_ABS_PER_CHILD * j['n_c'].fillna(0), TOL_REL * j['value_p'].abs()))
    j['ok'] = j['diff'].abs() <= j['tol']
    return j

def validate_file(df):
    d = df.copy()
    d['country_iso2'] = d['country_iso2'].astype(str)
    tot = d[d.hs_level == 0][['country_iso2', 'value_usd']].rename(columns={'value_usd': 'value'})
    res, bad = {}, []
    dup_country = tot.country_iso2.duplicated().sum()
    res['dup_country_rows'] = int(dup_country)
    tot = tot.groupby('country_iso2', as_index=False).value.sum()        # if duplicated, sums (flagged above)
    tot = tot.rename(columns={'value': 'value_p'})
    for L in (2, 4, 6, 8):
        ch = d[d.hs_level == L].groupby('country_iso2').agg(value_c=('value_usd', 'sum'), n_c=('value_usd', 'size')).reset_index()
        j = tot.merge(ch, on='country_iso2', how='left')
        j['value_c'] = j.value_c.fillna(0.0); j['n_c'] = j.n_c.fillna(0)
        j['diff'] = j.value_p - j.value_c
        j['tol'] = np.maximum(TOL_ABS_MIN, np.maximum(TOL_ABS_PER_CHILD * j.n_c, TOL_REL * j.value_p.abs()))
        j['ok'] = j['diff'].abs() <= j['tol']
        res[f'country_vs_hs{L}_fail'] = int((~j.ok).sum()); res[f'country_vs_hs{L}_n'] = int(len(j))
        res[f'country_vs_hs{L}_absdiff_sum'] = float(j.loc[~j.ok, 'diff'].abs().sum())
        bad.append(j[~j.ok].assign(check=f'country_vs_hs{L}'))
    # parent-child between HS levels inside each country
    for pl, cl in [(2, 4), (4, 6), (6, 8)]:
        p = d[d.hs_level == pl][['country_iso2', 'hs_code', 'value_usd']].rename(columns={'value_usd': 'value_p'})
        c = d[d.hs_level == cl].copy(); c['parent'] = c.hs_code.str[:pl]
        cs = c.groupby(['country_iso2', 'parent']).agg(value_c=('value_usd', 'sum'), n_c=('value_usd', 'size')).reset_index() \
              .rename(columns={'parent': 'hs_code'})
        j = p.merge(cs, on=['country_iso2', 'hs_code'], how='left')
        j['value_c'] = j.value_c.fillna(0.0); j['n_c'] = j.n_c.fillna(0)
        j['diff'] = j.value_p - j.value_c
        j['tol'] = np.maximum(TOL_ABS_MIN, np.maximum(TOL_ABS_PER_CHILD * j.n_c, TOL_REL * j.value_p.abs()))
        j['ok'] = j['diff'].abs() <= j['tol']
        res[f'hs{pl}_vs_hs{cl}_fail'] = int((~j.ok).sum()); res[f'hs{pl}_vs_hs{cl}_n'] = int(len(j))
        bad.append(j[~j.ok].assign(check=f'hs{pl}_vs_hs{cl}'))
    # duplicate keys inside a file
    k = d[d.hs_level > 0].duplicated(['country_iso2', 'hs_code']).sum()
    res['dup_country_hs_keys'] = int(k)
    return res, pd.concat(bad, ignore_index=True)
```
(The helper `_cmp` defined at the top of the cell is not used; delete it if you prefer. The explicit merges in `validate_file` are the intended logic.)

### 3.4 Cell: batch runner with checkpointing and failure report
```python
# UNTESTED - run the profiling cells first
from tqdm.auto import tqdm
import traceback, gc

PARSED = INTERIM / 'parsed'; VALID = INTERIM / 'validation'
PARSE_SCOPE = 'all'     # 'all' (all data files, ~needed for coverage/revision checks) or 'fullyear' (cutoff June only; faster)

todo = inv[inv.is_data].copy()
if PARSE_SCOPE == 'fullyear': todo = todo[todo.cutoff_month == 6]

def run_parse(todo, force=False):
    fails, vrows = [], []
    for rec in tqdm(list(todo.to_dict('records'))):
        out = PARSED / f"{rec['file_id']}.parquet"
        vout = VALID / f"{rec['file_id']}.json"
        if out.exists() and vout.exists() and not force: continue
        try:
            df, meta = parse_workbook(RAW / rec['rel_path'], rec)
            assert len(df) > 0, 'empty parse'
            assert df.hs_level.eq(0).any(), 'no country rows'
            res, bad = validate_file(df)
            df.to_parquet(out, index=False)
            if len(bad): bad.assign(file_id=rec['file_id']).to_parquet(VALID / f"{rec['file_id']}_mismatch.parquet", index=False)
            vout.write_text(json.dumps({'file_id': rec['file_id'], 'name': rec['name_nfc'], **meta, **res},
                                       ensure_ascii=False, default=str), encoding='utf-8')
        except Exception as e:
            fails.append({'file_id': rec['file_id'], 'name': rec['name_nfc'], 'error': repr(e),
                          'tb': traceback.format_exc()[-1500:]})
        gc.collect()
    return fails

fails = run_parse(todo)
pd.DataFrame(fails).to_csv(REP/'parse_failures.csv', index=False, encoding='utf-8-sig')
print('failures:', len(fails))
log_stage('parse', n_todo=len(todo), n_fail=len(fails))
```
Failure handling: if an `.xls` family fails (e.g. different sheet names or columns), fix `LAYOUT` for that extension/FY and re-run only the failed files (the runner skips finished ones). Do not proceed to cleaning while `parse_failures.csv` is non-empty without recording the decision.

### 3.5 Cell: validation summary
```python
# UNTESTED - run the profiling cells first
vs = pd.DataFrame([json.loads(p.read_text(encoding='utf-8')) for p in sorted(VALID.glob('f*.json'))])
fail_cols = [c for c in vs.columns if c.endswith('_fail')]
vs['any_fail'] = vs[fail_cols].sum(axis=1) > 0
print('files parsed:', len(vs), '| files with any parent-child mismatch:', int(vs.any_fail.sum()))
print(vs[['name'] + fail_cols + ['dup_country_rows', 'dup_country_hs_keys']].sort_values(fail_cols[0], ascending=False).head(20).to_string())
vs.to_csv(REP/'validation_summary.csv', index=False, encoding='utf-8-sig')
```
Report counts and the size of mismatches; do not force equality (rule from `implementation_plan.md` Step 1.5).

---

## 4. Cleaning

Every step: what, why, code, check. Deletions are counted into `cleaning_log`.

```python
# UNTESTED - run the profiling cells first
CLEAN_LOG = []
def clog(step, what, n_rows=None, value_usd=None, note=''):
    CLEAN_LOG.append(dict(step=step, what=what, n_rows=n_rows, value_usd=value_usd, note=note))
    print(f'[{step}] {what}: rows={n_rows} usd={value_usd} {note}')
```

### 4.1 Non-data rows
What: headers, titles, the `Total` row, rows before the first country. Why: they carry no country-product value. Already skipped by the parser; the parser's `skipped` counters (in `validation/*.json`) are the audit trail.
Check: `hs_before_country`, `unclassified_code`, `odd_hs_length` should be ~0; otherwise inspect.
```python
# UNTESTED - run the profiling cells first
for c in ['hs_before_country', 'unclassified_code', 'odd_hs_length', 'non2letter_country_code', 'no_code_pattern']:
    tot = sum(v.get('skipped', {}).get(c, 0) for v in (json.loads(p.read_text(encoding='utf-8')) for p in VALID.glob('f*.json')))
    print(c, tot)
```

### 4.2 Repeated releases and parts
Facts: parts `_01.._06` and `r`-numbers exist; their meaning is **unverified**. First test, then apply a rule.

Cell: test what parts are.
```python
# UNTESTED - run the profiling cells first
def load_files(file_ids, cols=None):
    return pd.concat([pd.read_parquet(PARSED / f'{f}.parquet', columns=cols) for f in file_ids], ignore_index=True)

def part_structure(fy, cutoff, release=None):
    sub = inv[(inv.fy_start == fy) & (inv.cutoff_month == cutoff) & inv.is_data]
    if release is not None: sub = sub[sub.release_id == release]
    df = load_files(sub.file_id)
    df['country_iso2'] = df.country_iso2.astype(str)
    g = df.groupby('part')
    summary = g.agg(n_rows=('value_usd', 'size'), n_countries=('country_iso2', 'nunique'))
    sets = {p: set(x.country_iso2) for p, x in g}
    parts = sorted(sets)
    overlap = pd.DataFrame([[len(sets[a] & sets[b]) for b in parts] for a in parts], index=parts, columns=parts)
    l0 = df[df.hs_level == 0].groupby('part').value_usd.sum()
    k = df[df.hs_level > 0].duplicated(['country_iso2', 'hs_code', 'part'], keep=False)
    return dict(n_files=len(sub), n_release=sub.release_id.nunique()), summary.assign(sum_country_totals=l0), overlap

# pick: a 6-part period (e.g. an FY2015-16 period) and a normal single-part period
ex = inv[(inv.fy_start == 2015) & inv.is_data].groupby('cutoff_month').size()
print(ex)
info, summ, ov = part_structure(2015, int(ex.index[0]))
print(info); print(summ); print(ov)
```
Reading the output:

| Observation | Interpretation | Rule |
|---|---|---|
| Parts have disjoint country sets and their union looks like a normal country list | slices of one report | **concatenate** parts |
| Parts have the same countries and identical values | duplicates | keep one part |
| Parts have the same countries but different values/levels (e.g. each part a different HS depth, unit or measure) | different views | keep only the part that matches the verified layout (value US$ at levels 2-8); document |
| Mixed | unclear | stop, inspect manually, write the decision in `cleaning_log` |

Rule for **releases** (same FY and cutoff, different `release_id`): **ASSUMPTION: the highest report id is the latest and wins; confirm** that the ids form a revision sequence and not different report types (check: for such pairs, compare country totals; a revision gives close but not identical values, a different report type gives different structure). If `release_id` is simply a period id (one id per period), the rule never triggers.
```python
# UNTESTED - run the profiling cells first
def choose_releases(inv):
    d = inv[inv.is_data].copy()
    d['max_rel'] = d.groupby(['fy_start', 'cutoff_month']).release_id.transform('max')
    d['keep'] = d.release_id == d.max_rel
    multi = d.groupby(['fy_start', 'cutoff_month']).release_id.nunique()
    print('FY-cutoff keys with >1 release id:', int((multi > 1).sum()))
    return d

sel = choose_releases(inv)
print(sel.groupby('keep').size())

def combine_parts_and_dedupe(sel):
    """Union of kept files per (FY, cutoff); exact duplicates dropped; conflicting duplicates flagged, first part kept."""
    pieces, conflicts = [], []
    for (fy, co), grp in sel[sel.keep].groupby(['fy_start', 'cutoff_month']):
        df = load_files(grp.file_id)
        df['country_iso2'] = df.country_iso2.astype(str); df['country_name'] = df.country_name.astype(str)
        df = df.sort_values(['part', 'row_order'])
        key = ['country_iso2', 'hs_level', 'hs_code']
        dup = df.duplicated(key, keep=False)
        if dup.any():
            dd = df[dup]
            nun = dd.groupby(key).value_usd.nunique(dropna=False)
            conf = nun[nun > 1].reset_index()[key].assign(fy_start=fy, cutoff_month=co)
            conflicts.append(conf)
            clog('4.2', f'duplicate keys FY{fy} cutoff{co}', int(dup.sum()), None, f'conflicting keys={len(conf)}')
        df = df.drop_duplicates(key, keep='first')
        pieces.append(df)
    return pd.concat(pieces, ignore_index=True), (pd.concat(conflicts) if conflicts else pd.DataFrame())
```
Memory note: running `combine_parts_and_dedupe` over **all** cutoffs may be heavy. For the annual design, first restrict `sel` to `cutoff_month == 6` (see 4.7), and run the other cutoffs only if monthly/in-year work is added.

Also quantify revision size where several releases exist for the same key (stored as a column in `cleaning_log`/report): compare country totals between release ids and report max absolute and relative differences.

### 4.3 Negatives, zeros, missing values
Policy (what is deleted, what is filled, what is never filled):

| Case | Action | Reason |
|---|---|---|
| `value_usd` is NaN (non-numeric cell) | **delete** the row, log count | cannot be interpreted; do not fill |
| `value_usd == 0` at HS level (2/4/6/8) | **delete** from the sparse long table | sparse storage; zeros are re-created on the analysis grid (section 5) |
| `value_usd < 0` | **keep and flag** (`neg_flag`) in the long table | likely adjustments/revisions; not silently clipped. For concentration metrics a destination with total <= 0 is treated as inactive and listed in the report |
| Country total (level 0) is NaN or <= 0 but children are positive | recompute total from HS2 sum for that country-year (flag `total_recomputed`) | keep the destination |
| Country absent in a FY with a complete, parsed release | **fill 0** at the destination-year grid (structural zero = no recorded export). ASSUMPTION | the files cannot distinguish "no exports" from "not reported" |
| Country absent because the FY release is missing/partial/failed | **NA, not 0**; exclude the FY | do not turn a data gap into a zero |
| Country-product (HS6) absent for a destination present that year | 0 on the product grid only when needed (e.g. for HHI over products); otherwise sparse | zero = no recorded export |
| Any other missing value | **no forward fill, no interpolation of values.** Lag features are built from observed years only; gaps stay NaN | forward fill would invent trade flows |

```python
# UNTESTED - run the profiling cells first
def clean_values(df):
    n0 = len(df)
    nan_mask = df.value_usd.isna()
    clog('4.3', 'delete NaN-value rows', int(nan_mask.sum()), None)
    df = df[~nan_mask]
    zero_mask = (df.hs_level > 0) & (df.value_usd == 0)
    clog('4.3', 'delete zero-value HS rows (rebuilt on grid)', int(zero_mask.sum()), 0.0)
    df = df[~zero_mask]
    df = df.assign(neg_flag=(df.value_usd < 0))
    clog('4.3', 'flag negative rows (kept)', int(df.neg_flag.sum()), float(df.loc[df.neg_flag, 'value_usd'].sum()))
    assert len(df) <= n0
    return df
```
Check: print count of negative rows by FY and by level; investigate any large negative country totals before modelling.

### 4.4 Country-name / ISO2 harmonisation, aggregates, successor states
Key on the **ISO2 code from the file**, not the name. Steps:
1. Build the table of distinct (`iso2`, `name`) pairs across all years; check many-to-many (one code with several names across years; one name with several codes).
2. Detect **non-country rows** (aggregates/regions/"others"/unspecified/ship stores/bunkers/NES): codes that are not valid ISO2, or names matching keywords. **Whether these exist in the EPB files is not verified**; the keyword list is an ASSUMPTION to review manually.
3. Map ISO2 to ISO3 with `pycountry` plus a manual override table (needed because WDI/CEPII merge on ISO3).
4. Successor/renamed states: keep separate by default but set a `merge_group` column so a sensitivity run can merge them. ASSUMPTION (to verify in the data which codes actually appear): Sudan (SD) and South Sudan (SS, from 2011); Netherlands Antilles (AN) and CW/SX/BQ; Serbia (RS), Montenegro (ME), Kosovo (XK); Czechia/Slovakia not relevant in the period. Territories that are trade hubs (HK, MO, SG, AE) are kept as destinations; re-export through hubs is a limitation (research_plan 13).
```python
# UNTESTED - run the profiling cells first
import pycountry

AGG_PAT = re.compile(r'\b(NES|N\.E\.S\.?|OTHERS?|UNSPECIFIED|UNKNOWN|STORES|BUNKER|WORLD|TOTAL|REGION|'
                     r'EUROPEAN UNION|SHIP|PROVISIONS|CONFIDENTIAL|FREE ZONE|EPZ)\b', re.I)   # ASSUMPTION: review
MANUAL_ISO3 = {'XK': 'XKX', 'AN': 'ANT', 'TW': 'TWN'}      # ASSUMPTION: confirm what the files contain
MERGE_GROUPS = {'SD': 'SDN_ALL', 'SS': 'SDN_ALL', 'AN': 'ANT_ALL', 'CW': 'ANT_ALL', 'SX': 'ANT_ALL', 'BQ': 'ANT_ALL'}

def iso3_of(iso2):
    if iso2 in MANUAL_ISO3: return MANUAL_ISO3[iso2]
    c = pycountry.countries.get(alpha_2=iso2)
    if c is not None: return c.alpha_3
    try:
        h = pycountry.historic_countries.get(alpha_2=iso2)
        return h.alpha_3 if h is not None else None
    except Exception:
        return None

def build_country_map(long_df):
    t = (long_df[long_df.hs_level == 0]
         .assign(country_iso2=lambda x: x.country_iso2.astype(str), country_name=lambda x: x.country_name.astype(str))
         .groupby(['country_iso2', 'country_name'])
         .agg(first_fy=('fy_start', 'min'), last_fy=('fy_start', 'max'), n_fy=('fy_start', 'nunique')).reset_index())
    t['name_norm'] = t.country_name.str.upper().str.replace(r'\s+', ' ', regex=True).str.strip()
    names_per_code = t.groupby('country_iso2').name_norm.nunique()
    codes_per_name = t.groupby('name_norm').country_iso2.nunique()
    print('codes with >1 name:', int((names_per_code > 1).sum()), '| names with >1 code:', int((codes_per_name > 1).sum()))
    cm = (t.sort_values(['country_iso2', 'last_fy'])
            .groupby('country_iso2')
            .agg(canonical_name=('name_norm', 'last'), all_names=('name_norm', lambda s: ' | '.join(sorted(set(s)))),
                 first_fy=('first_fy', 'min'), last_fy=('last_fy', 'max')).reset_index())
    cm['iso3'] = cm.country_iso2.map(iso3_of)
    cm['valid_iso2_len'] = cm.country_iso2.str.fullmatch(r'[A-Z]{2}')
    cm['agg_keyword'] = cm.all_names.str.contains(AGG_PAT)
    cm['is_country'] = cm.valid_iso2_len & cm.iso3.notna() & ~cm.agg_keyword   # DRAFT; edit manually
    cm['merge_group'] = cm.country_iso2.map(MERGE_GROUPS)
    cm['review_status'] = np.where(cm.is_country, 'auto', 'REVIEW')
    return cm

cm = build_country_map(long_all)                          # long_all: concatenated kept releases (see 4.7)
cm.to_csv(EXT / 'country_map_DRAFT.csv', index=False, encoding='utf-8-sig')
print(cm.review_status.value_counts()); print(cm[cm.review_status == 'REVIEW'].to_string())
```
Manual step: open `country_map_DRAFT.csv`, correct `iso3`, `is_country`, `merge_group`, add `region` (and external `income_group`, labelled external), save as `external/country_map.csv`, then load it. Apply:
```python
# UNTESTED - run the profiling cells first
cmap = pd.read_csv(EXT / 'country_map.csv')
assert cmap.country_iso2.is_unique
long_all['country_iso2'] = long_all.country_iso2.astype(str)
long_all = long_all.merge(cmap[['country_iso2', 'iso3', 'canonical_name', 'is_country', 'merge_group']],
                          on='country_iso2', how='left')
assert long_all.is_country.notna().all(), 'country codes missing from country_map.csv'
agg_rows = long_all[~long_all.is_country.astype(bool)]
agg_rows.to_parquet(PROC / 'excluded_non_country_rows.parquet', index=False)     # keep for reconciliation
clog('4.4', 'non-country rows moved to excluded table', len(agg_rows), float(agg_rows.loc[agg_rows.hs_level == 0, 'value_usd'].sum()))
long_all = long_all[long_all.is_country.astype(bool)]
```
Check: after this step, reconcile `sum(country totals, countries)` + `sum(country totals, excluded)` = original total; report the excluded share of value per FY.

### 4.5 HS hygiene and HS-6 concordance
- `hs_code` is a string of length 2/4/6/8; chapters `01`-`97` (and any code outside that is listed, not dropped silently).
- Parent consistency: every 4-digit row has a 2-digit parent in the same country (orphan check). The validation step already tests sums; also test orphans.
- Descriptions: keep the most recent description per code in a separate `hs_dictionary` table (descriptions change across HS editions; do not store per row in the model tables).
- **HS editions (ASSUMPTION, verify):** HS 2012 -> 2017 -> 2022 changes may be reflected in the files around those years, but the edition used per year is NOT verified. Test: share of HS6 codes that appear/disappear between consecutive FYs (spikes at edition years indicate a switch).
- For HS2 and HS4 the structure is mostly stable, so the **main analysis uses HS2 (chapters) and HS4**. HS6 comparisons across editions need an **external** concordance (UN Statistics Division / WCO HS correspondence tables; external/unverified, retrieval date and licence to be recorded). Fallback if not obtained: restrict HS6 analysis to codes present in all years in the window ("stable codes") and say so.
- 8-digit lines are national tariff lines (Bangladesh-specific extension is an ASSUMPTION): used only for counts of active lines, not for cross-year product tracking.
```python
# UNTESTED - run the profiling cells first
def hs_checks(df):
    x = df[df.hs_level > 0]
    assert x.hs_code.str.len().eq(x.hs_level).all(), 'hs_code length != hs_level'
    assert x.hs_code.str.fullmatch(r'\d+').all()
    ch = x.hs_code.str[:2].astype(int)
    print('chapters outside 01-97:', sorted(set(ch[(ch < 1) | (ch > 97)])))
    # orphans: 4-digit without 2-digit parent in same country-year
    k2 = set(map(tuple, x[x.hs_level == 2][['fy_start', 'country_iso2', 'hs_code']].values))
    k4 = x[x.hs_level == 4][['fy_start', 'country_iso2', 'hs_code']].copy(); k4['hs_code'] = k4.hs_code.str[:2]
    orph = sum(tuple(r) not in k2 for r in k4.values)
    print('orphan 4-digit rows:', orph)
hs_checks(long_all)

hs_dict = (long_all[long_all.hs_level > 0].sort_values('fy_start')
           .groupby('hs_code').agg(description=('description', 'last'), first_fy=('fy_start', 'min'),
                                   last_fy=('fy_start', 'max')).reset_index())
hs_dict.to_parquet(PROC / 'hs_dictionary.parquet', index=False)

# edition-switch diagnostic at HS6
h6 = long_all[long_all.hs_level == 6].groupby('fy_start').hs_code.agg(lambda s: set(s))
fys = sorted(h6.index)
print(pd.DataFrame({'fy': fys[1:], 'new_codes': [len(h6[b] - h6[a]) for a, b in zip(fys[:-1], fys[1:])],
                    'dropped_codes': [len(h6[a] - h6[b]) for a, b in zip(fys[:-1], fys[1:])]}))
```

### 4.6 July-June fiscal year
`fy_start` is the calendar year in which the FY begins (FY2017-18 -> 2017); the FY covers July of `fy_start` to June of `fy_start+1`. A **full-year** release has `cutoff_month == 6`. Label: `fy = f"{fy_start}-{str(fy_start+1)[-2:]}"`. For merging **external calendar-year** data: ASSUMPTION: use the calendar year `fy_start` (alternatively the mean of `fy_start` and `fy_start+1`); run a sensitivity check. Decision recorded in `config.yaml` (`external_year_alignment`).

### 4.7 Partial years and building `long_all`
Annual design: use the **latest release with cutoff June** for each FY. FYs without a June cutoff are flagged `is_full_year=False` and are excluded from annual indices, features and models (they may be shown separately as year-to-date). This follows `implementation_plan.md` Steps 2.2 and 2.9. De-cumulation (monthly values) is **not** needed for this paper and is deferred.
```python
# UNTESTED - run the profiling cells first
ANNUAL_CUTOFF = 6
sel_annual = sel[sel.keep & (sel.cutoff_month == ANNUAL_CUTOFF)]
full_fys = sorted(sel_annual.fy_start.unique())
print('FYs with a June-cutoff release:', full_fys)
all_fys = sorted(inv[inv.is_data].fy_start.unique())
partial_fys = [f for f in all_fys if f not in full_fys]
print('FYs without a June-cutoff release (partial/missing):', partial_fys)

long_all, conflicts = combine_parts_and_dedupe(sel_annual.assign(keep=True))
long_all = clean_values(long_all)
# (country harmonisation of 4.4 runs here; see that cell)
long_all['fy'] = long_all.fy_start.astype(int).map(lambda y: f'{y}-{str(y + 1)[-2:]}')
long_all['is_full_year'] = True
assert (long_all.cutoff_month == ANNUAL_CUTOFF).all()
long_all.to_parquet(PROC / 'export_long_clean.parquet', index=False)
pd.DataFrame(CLEAN_LOG).to_csv(REP / 'cleaning_log.csv', index=False, encoding='utf-8-sig')
```
Order of execution: 4.2 (select + combine for June cutoff) -> `build_country_map` (needs the combined table) -> manual review -> apply country map -> 4.3 value cleaning -> 4.5 checks -> save. If the June-cutoff release of some FY is missing, report which FYs are lost; do not substitute a different cutoff.

### 4.8 Outlier policy (flag, do not drop)
Flag destination-year values whose year-on-year log change is extreme, using robust statistics; keep them in the data; run sensitivity with and without flags. Add shock dummies (COVID-19 in FY2019-20 per project notes; other shocks from the project notes, e.g. Jul-Aug 2024, are in-year and invisible in annual data).
```python
# UNTESTED - run the profiling cells first
def flag_outliers(dest_year, min_value=1e6, k=3.0):
    d = dest_year.sort_values(['iso3', 'fy_start']).copy()
    d['dlog'] = d.groupby('iso3').value_usd.transform(lambda s: np.log1p(s).diff())
    base_ok = d.value_usd.shift(1).fillna(0) >= min_value        # avoid tiny bases (proposed threshold, tune)
    z = d.loc[base_ok, 'dlog']
    med, mad = z.median(), (z - z.median()).abs().median()
    d['dlog_robust_z'] = (d.dlog - med) / (1.4826 * mad) if mad > 0 else np.nan
    d['outlier_flag'] = d.dlog_robust_z.abs() > k
    return d
```
Check: print the flagged rows with their country names; confirm they are real events, not parsing artefacts (parsing artefacts are fixed, not flagged).

---

## 5. Destination-centred organisation

### 5.1 What and why
Everything for this paper is destination-centred: the unit is a **destination (ISO3) x fiscal year**, with product detail (HS2 chapter, HS6) as a second axis. Build the cube from `export_long_clean.parquet`, using country total rows (level 0) for totals and cross-checking with chapter sums.

### 5.2 Cell: tables
```python
# UNTESTED - run the profiling cells first
L = pd.read_parquet(PROC / 'export_long_clean.parquet')
FULL = sorted(L.fy_start.unique())
assert len(FULL) > 0

# (a) destination x year totals: use the official country total (level 0); keep an HS2-sum cross-check
tot0 = L[L.hs_level == 0].groupby(['iso3', 'fy_start']).value_usd.sum().rename('V_total_l0')
tot2 = L[L.hs_level == 2].groupby(['iso3', 'fy_start']).value_usd.sum().rename('V_sum_hs2')
dest_year = pd.concat([tot0, tot2], axis=1).reset_index()
dest_year['V'] = dest_year.V_total_l0.fillna(dest_year.V_sum_hs2)
dest_year['recomputed_flag'] = dest_year.V_total_l0.isna()
dest_year['recon_gap'] = dest_year.V_total_l0 - dest_year.V_sum_hs2
# merge groups (optional sensitivity): add column 'iso3_group' = merge_group or iso3
# complete grid: explicit zeros ONLY for FYs in FULL (rule 4.3)
grid = pd.MultiIndex.from_product([sorted(dest_year.iso3.unique()), FULL], names=['iso3', 'fy_start'])
dest_year = dest_year.set_index(['iso3', 'fy_start']).reindex(grid)
dest_year['V'] = dest_year.V.fillna(0.0)                    # structural zero (ASSUMPTION)
dest_year['present'] = dest_year.V > 0
dest_year = dest_year.reset_index()
T_t = dest_year.groupby('fy_start').V.sum().rename('T')     # grand total over countries kept
dest_year = dest_year.merge(T_t, on='fy_start')
dest_year['share'] = dest_year.V / dest_year['T']
dest_year['rank'] = dest_year.groupby('fy_start').V.rank(ascending=False, method='min')
dest_year['fy'] = dest_year.fy_start.map(lambda y: f'{y}-{str(y + 1)[-2:]}')
dest_year.to_parquet(PROC / 'dest_year.parquet', index=False)

# (b) destination x HS2 chapter x year (sparse: only observed pairs)
dcy = (L[L.hs_level == 2].groupby(['iso3', 'fy_start', 'hs_code']).value_usd.sum().rename('X').reset_index()
         .rename(columns={'hs_code': 'chapter'}))
dcy['V_dest'] = dcy.groupby(['iso3', 'fy_start']).X.transform('sum')
dcy['P_chap'] = dcy.groupby(['fy_start', 'chapter']).X.transform('sum')
dcy['share_in_dest'] = dcy.X / dcy.V_dest               # product mix of exports to c
dcy['share_in_chapter'] = dcy.X / dcy.P_chap            # market share of c within chapter p  (s[c|p,t])
dcy.to_parquet(PROC / 'dest_chapter_year.parquet', index=False)

# (c) destination x HS6 x year (sparse)
d6 = (L[L.hs_level == 6].groupby(['iso3', 'fy_start', 'hs_code']).value_usd.sum().rename('X').reset_index()
        .rename(columns={'hs_code': 'hs6'}))
d6['P_hs6'] = d6.groupby(['fy_start', 'hs6']).X.transform('sum')
d6['share_in_hs6'] = d6.X / d6.P_hs6
d6.to_parquet(PROC / 'dest_hs6_year.parquet', index=False)

# reconciliation prints
print('dest_year', dest_year.shape, '| chapter', dcy.shape, '| hs6', d6.shape)
rec = dest_year.groupby('fy_start').agg(T=('V', 'sum'), gap=('recon_gap', lambda s: s.abs().sum()))
print(rec)
chk = dcy.groupby('fy_start').X.sum() - dest_year.groupby('fy_start').V.sum()
print('chapter-sum minus destination total by FY (should be ~0 within rounding):\n', chk)
```
Product-level shares need care: shares of destination c **within product p** require product totals computed over **all kept** destinations (excluded aggregates are removed in 4.4, so `P_chap` differs from the official product total; keep that difference in the reconciliation report).

### 5.3 Top-N market selection
Define the "major market set" by N in {5, 10, 20} in a **reference year** (latest full FY) and also as the **union across years**; N and the reference rule are config parameters (`implementation_plan.md` Step 3.4).
```python
# UNTESTED - run the profiling cells first
TOP_N_LIST = [5, 10, 20]
ref_fy = max(FULL)
def top_set(dest_year, n, how='reference', ref=ref_fy):
    if how == 'reference':
        d = dest_year[dest_year.fy_start == ref].nlargest(n, 'V'); return set(d.iso3)
    s = set()
    for fy, g in dest_year.groupby('fy_start'): s |= set(g.nlargest(n, 'V').iso3)
    return s
topsets = {f'top{n}_{how}': sorted(top_set(dest_year, n, how)) for n in TOP_N_LIST for how in ['reference', 'union']}
json.dump(topsets, open(PROC / 'top_sets.json', 'w'), indent=1)
print({k: len(v) for k, v in topsets.items()})
```
(The reference year must **not** be chosen to look at test-period information when used for modelling filters; for descriptive RQ1 it is fine. For supervised sets use only years in the training window to define any market list, see 6.5.)

### 5.4 Sparsity filters (explicit PROPOSED thresholds, not derived from data)
Thresholds are starting points to be tuned after seeing coverage statistics (but **not** after seeing test performance).

| Filter | Proposed value | Applied to | Reason |
|---|---|---|---|
| Minimum destination value to count as "active" in a year | `MIN_VALUE_ACTIVE = 100,000` US$ | entry/exit, active-market counts | avoid noise-level flows |
| Minimum base for growth/targets | `MIN_BASE = 1,000,000` US$ in year t | T2/T3 targets, outlier flag | growth from tiny bases is noise |
| Minimum active years for a destination in the modelling panel | `MIN_YEARS_ACTIVE = 5` | features/RF/cluster sets | need lags and history |
| Minimum active years in clustering reference window | all years of the window | cluster profiles | stable profiles |
| HS6 product eligibility for product-level HHI | present in >= 3 FYs and total value over all years >= 1,000,000 US$ | per-product destination HHI | avoid one-off lines |
| Unweighted + weighted reporting | always both | all indices | fairness: small destinations are not hidden (research_plan section 9) |

```python
# UNTESTED - run the profiling cells first
CFG_THR = dict(MIN_VALUE_ACTIVE=1e5, MIN_BASE=1e6, MIN_YEARS_ACTIVE=5, HS6_MIN_YEARS=3, HS6_MIN_TOTAL=1e6)

act = dest_year.assign(active=dest_year.V >= CFG_THR['MIN_VALUE_ACTIVE'])
yrs_active = act.groupby('iso3').active.sum()
eligible = set(yrs_active[yrs_active >= CFG_THR['MIN_YEARS_ACTIVE']].index)
dropped = dest_year[~dest_year.iso3.isin(eligible)]
print('destinations kept:', len(eligible), '| dropped:', dropped.iso3.nunique(),
      '| dropped share of total value by FY:\n', (dropped.groupby('fy_start').V.sum() / dest_year.groupby('fy_start').V.sum()).round(6))
pd.Series(sorted(set(dest_year.iso3) - eligible), name='iso3').to_csv(REP / 'destinations_dropped_for_sparsity.csv', index=False)
```
The dropped list is published (trustworthy-AI item: small destinations are not dropped without notice). Concentration indices (RQ1) use **all** destinations; the sparsity filter is only for clustering and supervised sets.

---

## 6. Metrics, features and clustering preparation

### 6.1 Concentration metrics (formulas as in `implementation_plan.md` Step 4)
With `V_c` the export value to destination c in a year, `N` = number of destinations with `V_c > 0`:

- Market share: `s_c = V_c / sum_j V_j`.
- HHI = `sum_c s_c^2` (scale 1/N to 1; multiply by 10,000 only if stated).
- Normalised HHI: `HHI* = (HHI - 1/N) / (1 - 1/N)` (undefined for N = 1).
- Effective number of markets: `N_eff = 1 / HHI`.
- Top-1 share `s_(1)`; top-5 share `sum_{k=1..5} s_(k)`.
- Shannon entropy `H = - sum s_c ln s_c` (0 ln 0 = 0); evenness `J = H / ln N`; `exp(H)`.
- Theil T = `ln N - H`.
- Destination growth: YoY `g_{c,t} = V_{c,t}/V_{c,t-1} - 1` (undefined if `V_{c,t-1} = 0`; use log-difference on log1p or mark); CAGR over n years `(V_end/V_start)^(1/n) - 1`.
- Market entry: `V_{c,t-1} < MIN_VALUE_ACTIVE` and `V_{c,t} >= MIN_VALUE_ACTIVE`; exit: the reverse. (A pure zero/non-zero version is reported alongside.)
- Per-product (HS2 chapter / HS6) destination HHI: `HHI_p = sum_c (X_cp / P_p)^2`.

Hypothetical test (numbers from `implementation_plan.md`, not Bangladesh data): values 400, 300, 150, 100, 50 give HHI = 0.285, HHI* = 0.106, N_eff = 3.51, H = 1.3923, J = 0.865, Theil = 0.217; a product sold to 60/30/10 gives HHI_p = 0.46. These are used as asserts **before** touching real data.

```python
# UNTESTED - run the profiling cells first
def shares(v):
    v = np.asarray(v, float); v = v[v > 0]
    return v / v.sum()

def conc_metrics(v, top_k=5):
    s = shares(v); n = len(s)
    if n == 0: return dict(N=0)
    hhi = float((s ** 2).sum()); H = float(-(s * np.log(s)).sum())
    ss = np.sort(s)[::-1]
    return dict(N=n, HHI=hhi, HHI_norm=(hhi - 1 / n) / (1 - 1 / n) if n > 1 else np.nan,
                N_eff=1 / hhi, top1=float(ss[0]), top5=float(ss[:top_k].sum()),
                entropy=H, evenness=H / np.log(n) if n > 1 else np.nan, exp_entropy=float(np.exp(H)),
                theil=float(np.log(n) - H))

# unit test with the hypothetical numbers
t = conc_metrics([400, 300, 150, 100, 50])
assert abs(t['HHI'] - 0.285) < 1e-9
assert abs(t['HHI_norm'] - 0.10625) < 1e-4
assert abs(t['N_eff'] - 3.5088) < 1e-3
assert abs(t['entropy'] - 1.3923) < 1e-3 and abs(t['evenness'] - 0.865) < 1e-3 and abs(t['theil'] - 0.2171) < 1e-3
assert abs(conc_metrics([60, 30, 10])['HHI'] - 0.46) < 1e-12
print('metric unit tests passed')

# per-year indices: ALL destinations, top-N sets, unweighted vs weighted views
def by_year(dest_year, subset=None, label='all'):
    d = dest_year if subset is None else dest_year[dest_year.iso3.isin(subset)]
    rows = []
    for fy, g in d.groupby('fy_start'):
        m = conc_metrics(g.V.values); m.update(fy_start=fy, set=label); rows.append(m)
    return pd.DataFrame(rows)

conc = pd.concat([by_year(dest_year)] + [by_year(dest_year, v, k) for k, v in topsets.items()], ignore_index=True)
conc.to_parquet(PROC / 'concentration_by_year.parquet', index=False)
print(conc[conc.set == 'all'][['fy_start', 'N', 'HHI', 'HHI_norm', 'N_eff', 'top1', 'top5']].to_string())

# growth, entry/exit
def growth_tables(dest_year, min_active=CFG_THR['MIN_VALUE_ACTIVE']):
    d = dest_year.sort_values(['iso3', 'fy_start']).copy()
    d['V_lag1'] = d.groupby('iso3').V.shift(1)
    d['g_yoy'] = np.where(d.V_lag1 > 0, d.V / d.V_lag1 - 1, np.nan)
    d['dlog1p'] = np.log1p(d.V) - np.log1p(d.V_lag1)
    Tprev = d.groupby('fy_start')['T'].first().shift(1); d['T_lag1'] = d.fy_start.map(Tprev)
    d['contrib_to_growth'] = (d.V - d.V_lag1) / d.T_lag1
    d['entry'] = (d.V_lag1 < min_active) & (d.V >= min_active)
    d['exit'] = (d.V_lag1 >= min_active) & (d.V < min_active)
    d['entry_zero'] = (d.V_lag1 == 0) & (d.V > 0); d['exit_zero'] = (d.V_lag1 > 0) & (d.V == 0)
    return d
gt = growth_tables(dest_year)
ee = gt.groupby('fy_start').agg(entries=('entry', 'sum'), exits=('exit', 'sum'),
                                entries_zero=('entry_zero', 'sum'), exits_zero=('exit_zero', 'sum'))
print(ee)

# chapter-level and product-level destination HHI
hhi_chap = (dcy.assign(s2=dcy.share_in_chapter ** 2).groupby(['fy_start', 'chapter'])
            .agg(HHI_p=('s2', 'sum'), n_dest=('X', 'size'), P=('X', 'sum')).reset_index())
hhi_hs6 = (d6.assign(s2=d6.share_in_hs6 ** 2).groupby(['fy_start', 'hs6'])
           .agg(HHI_p=('s2', 'sum'), n_dest=('X', 'size'), P=('X', 'sum')).reset_index())
yrs = hhi_hs6.groupby('hs6').fy_start.nunique(); tots = hhi_hs6.groupby('hs6').P.sum()
ok6 = set(yrs[yrs >= CFG_THR['HS6_MIN_YEARS']].index) & set(tots[tots >= CFG_THR['HS6_MIN_TOTAL']].index)
hhi_hs6 = hhi_hs6[hhi_hs6.hs6.isin(ok6)]
hhi_chap.to_parquet(PROC / 'hhi_by_chapter_year.parquet', index=False)
hhi_hs6.to_parquet(PROC / 'hhi_by_hs6_year.parquet', index=False)
```
Garment grouping for RQ2: define `GARMENT_CHAPTERS = ['61', '62']` (and optionally `'63'`, a project choice stated in the paper) from HS codes, and compute the same destination indices on garment vs non-garment chapters.

### 6.2 Features for destination-level performance models
Unit: destination x fiscal year `t`; features use only information up to `t`; the target uses `t+1` (section 6.5). Build on the **complete grid** (sparsity-eligible destinations x full FYs) so that lags refer to real consecutive years.

Internal (EPB) features:
- `logV` = log1p(V_t); lags `logV_lag1`, `logV_lag2`.
- Growth `g_yoy` (or `dlog1p`), 3-year CAGR, volatility = std of `dlog1p` over the trailing 3 (or 5) years.
- `share`, `d_share` (change in share), `rank`; contribution to concentration `share^2`.
- Product-mix diversity of exports to c: number of chapters with share >= 1 percent, product-mix HHI, product-mix entropy, `garment_share` (chapters 61, 62).
- `n_hs6_lines` active to c; `n_hs8` optional.
- `years_since_first` (years since first non-zero observed; left-censored at the first available FY: flag).
- Shock dummy `covid_fy` (FY2019-20; ASSUMPTION about which FY to mark).

External covariates (**external / unverified; not in EPB data**; record source, retrieval date, licence note per variable; merge by `iso3` and `year`; ISO2->ISO3 table from `country_map.csv`):

| Variable | Candidate source | Merge key / note |
|---|---|---|
| Partner GDP, GDP per capita, population | World Bank WDI (download or API) | `iso3`, calendar year (see 4.6 alignment); Taiwan and some territories missing in WDI |
| Distance, contiguity, common language, colonial links | CEPII GeoDist / Gravity database | `iso3` of partner (Bangladesh as origin); time-invariant |
| Applied tariffs facing Bangladesh, preferential margins | WTO / ITC Market Access Map / WITS-TRAINS | `iso3`, year; coverage gaps likely |
| Trade agreements in force | WTO RTA database | `iso3`, year; construct a dummy (check data licence) |
| EU GSP / EBA, LDC status | official EU and UN sources (to construct a dummy; dates to verify) | `iso3`, year |
| Exchange rate / real exchange rate | IMF / central bank | `iso3`, year; Bangladesh-partner bilateral rate may need construction |
| Income group, region | World Bank classification | `iso3`; external |

Whether each source is accessible, its licence, and its exact definitions are **not verified**. Rules (from `implementation_plan.md` Step 5): impute external missing values with the **training-period** median only if missingness is below a threshold (proposed 10 percent), otherwise drop the feature or the destination; record counts; always add `<var>_missing` flags; run models with and without external features.
```python
# UNTESTED - run the profiling cells first
EPS = 1e-12
def build_features(dest_year, dcy, d6, eligible, full_fys, covid_fy=2019):
    d = dest_year[dest_year.iso3.isin(eligible)].sort_values(['iso3', 'fy_start']).copy()
    d = d[d.fy_start.isin(full_fys)]
    g = d.groupby('iso3')
    # require consecutive years: check the FY grid is complete (no gaps) for lag logic
    assert all(np.all(np.diff(x.fy_start.values) == 1) for _, x in g), 'FY gaps break lag logic: handle partial/missing FYs'
    d['logV'] = np.log1p(d.V)
    for k in (1, 2): d[f'logV_lag{k}'] = g.logV.shift(k)
    d['dlog1p'] = d.logV - d.logV_lag1
    d['dlog1p_lag1'] = g.dlog1p.shift(1)
    d['cagr3'] = np.where(g.V.shift(3) > 0, (d.V / g.V.shift(3)) ** (1 / 3) - 1, np.nan)
    d['vol3'] = g.dlog1p.transform(lambda s: s.rolling(3, min_periods=3).std())
    d['share_lag1'] = g.share.shift(1); d['d_share'] = d.share - d.share_lag1
    d['share_sq'] = d.share ** 2
    # product-mix from chapter table
    cc = dcy[dcy.iso3.isin(eligible)].copy()
    cc['s2'] = cc.share_in_dest ** 2
    cc['sl'] = -cc.share_in_dest * np.log(cc.share_in_dest.clip(lower=EPS))
    cc['ge1'] = cc.share_in_dest >= 0.01
    cc['garment'] = np.where(cc.chapter.isin(GARMENT_CHAPTERS), cc.share_in_dest, 0.0)
    mix = (cc.groupby(['iso3', 'fy_start'])
             .agg(mix_hhi=('s2', 'sum'), mix_entropy=('sl', 'sum'), n_chap_ge1pct=('ge1', 'sum'),
                  n_chap=('X', 'size'), garment_share=('garment', 'sum')).reset_index())
    n6 = d6[d6.iso3.isin(eligible)].groupby(['iso3', 'fy_start']).hs6.nunique().rename('n_hs6_lines').reset_index()
    d = d.merge(mix, on=['iso3', 'fy_start'], how='left').merge(n6, on=['iso3', 'fy_start'], how='left')
    for c in ['mix_hhi', 'mix_entropy', 'n_chap_ge1pct', 'n_chap', 'garment_share', 'n_hs6_lines']:
        d[c] = d[c].fillna(0.0)                       # zero exports => empty mix (structural), flagged by present
    first = d[d.V >= CFG_THR['MIN_VALUE_ACTIVE']].groupby('iso3').fy_start.min().rename('first_active_fy')
    d = d.merge(first, on='iso3', how='left')
    d['years_since_first'] = d.fy_start - d.first_active_fy
    d['left_censored'] = d.first_active_fy == min(full_fys)
    d['covid_fy'] = (d.fy_start == covid_fy).astype(int)
    return d

GARMENT_CHAPTERS = ['61', '62']                       # project choice (state in paper)
feat = build_features(dest_year, dcy, d6, eligible, FULL)
print(feat.shape); print(feat.isna().mean().sort_values(ascending=False).head(15))
```
External merge (template; fill `external/*.csv` yourself):
```python
# UNTESTED - run the profiling cells first
def merge_external(feat, path, cols, year_col='year', align='fy_start'):
    """External file columns: iso3, year, <cols>, source, retrieved_on, licence_note. LEFT join; never drop rows."""
    ext = pd.read_csv(path)
    assert {'iso3', year_col, 'source', 'retrieved_on', 'licence_note'} <= set(ext.columns)
    ext = ext.rename(columns={year_col: 'ext_year'})
    f = feat.assign(ext_year=feat[align])
    out = f.merge(ext[['iso3', 'ext_year'] + cols], on=['iso3', 'ext_year'], how='left')
    for c in cols: out[c + '_missing'] = out[c].isna().astype(int)
    print({c: round(float(out[c].isna().mean()), 3) for c in cols})
    return out.drop(columns='ext_year')
# feat = merge_external(feat, EXT/'wdi.csv', ['gdp_usd', 'gdp_pc', 'pop'])     # run only after files exist
```
Time-varying external variables should be **lagged to year t or earlier**; using year t+1 external values would leak the future (6.5).

Feature groups (for grouped SHAP, `implementation_plan.md` Step 5):
```python
FEATURE_GROUPS = {
 'own_history':        ['logV', 'logV_lag1', 'logV_lag2', 'dlog1p', 'dlog1p_lag1', 'cagr3', 'vol3', 'years_since_first'],
 'size_share':         ['share', 'share_lag1', 'd_share', 'share_sq', 'rank'],
 'product_mix':        ['mix_hhi', 'mix_entropy', 'n_chap_ge1pct', 'n_chap', 'garment_share', 'n_hs6_lines'],
 'partner_economy':    ['gdp_usd', 'gdp_pc', 'pop'],            # external
 'distance_geography': ['dist_km', 'contig', 'comlang'],        # external
 'policy_access':      ['tariff_applied', 'rta_in_force', 'gsp_eba', 'ldc_status'],   # external
 'shocks':             ['covid_fy'],
}
```

### 6.3 K-Means and hierarchical clustering preparation (RQ3 groundwork)
Unit: **destination** (one row per ISO3), profile computed over a **reference window** (proposal: the latest 3 full FYs; sensitivity: another window). Destinations: sparsity-eligible and active in all window years (or flag).

Feature choice (proposed): `log_mean_V` (log of window-mean exports), `share_mean`, `cagr` (window CAGR or mean `dlog1p`), `vol` (std of `dlog1p` over the window; needs >= 3 growth points, otherwise use a longer window), `mix_hhi`, `garment_share`, `n_chap_ge1pct`; optionally external `gdp_pc`, `dist_km` (flagged external). Avoid including both `share_mean` and `log_mean_V` unchecked: they are strongly correlated (check the correlation matrix; keep one or accept the redundancy knowingly).

Transform and scale: log (or `log1p`) for skewed positive variables; signed transform for growth (clip extreme growth at winsorised 1st/99th percentiles **as a sensitivity run**, since the primary policy is flag-not-drop); standardise with `StandardScaler` (or `RobustScaler` as a sensitivity). Clustering is unsupervised and uses the destination profiles, so the scaler is fitted on all clustered destinations; this is stated in the paper. If cluster labels are later used as a **supervised feature**, recompute them using training-period profiles only (leakage, see 6.5).

Choose k from k = 2..10 with inertia (elbow), silhouette, Davies-Bouldin (lower is better), Calinski-Harabasz; **no single-metric decision**; stability = adjusted Rand index (ARI) across seeds and bootstrap resamples; hierarchical (Ward on standardised features, and average linkage as a check) with cophenetic correlation and a dendrogram cut at the same k; ARI between K-Means and hierarchical partitions. Clusters of one or two destinations are reported as outliers, not hidden.
```python
# UNTESTED - run the profiling cells first
from sklearn.preprocessing import StandardScaler, RobustScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, davies_bouldin_score, calinski_harabasz_score, adjusted_rand_score
from scipy.cluster.hierarchy import linkage, fcluster, cophenet
from scipy.spatial.distance import pdist

def destination_profiles(feat, window_fys):
    w = feat[feat.fy_start.isin(window_fys)]
    g = w.groupby('iso3')
    prof = pd.DataFrame({
        'log_mean_V': np.log1p(g.V.mean()), 'share_mean': g.share.mean(),
        'cagr': g.dlog1p.mean(), 'vol': g.dlog1p.std(),
        'mix_hhi': g.mix_hhi.mean(), 'garment_share': g.garment_share.mean(),
        'n_chap_ge1pct': g.n_chap_ge1pct.mean(), 'n_years': g.size(), 'active_years': g.V.apply(lambda s: (s > 0).sum())})
    prof = prof[prof.active_years == len(window_fys)]               # active in every window year
    return prof

WINDOW = FULL[-3:]
prof = destination_profiles(feat, WINDOW)
CL_FEATS = ['log_mean_V', 'share_mean', 'cagr', 'vol', 'mix_hhi', 'garment_share', 'n_chap_ge1pct']
Xp = prof[CL_FEATS].copy()
print('profiles:', Xp.shape, '| NaN counts:\n', Xp.isna().sum())
Xp = Xp.dropna()                                                     # log the dropped destinations
Xp['share_mean'] = np.log(Xp.share_mean.clip(lower=1e-9))            # skew: log share
Xs = pd.DataFrame(StandardScaler().fit_transform(Xp), index=Xp.index, columns=Xp.columns)
print('profile correlation:\n', Xp.corr(method='spearman').round(2))

def k_scan(X, ks=range(2, 11), seeds=(0, 1, 2, 3, 4)):
    rows = []
    for k in ks:
        km = KMeans(n_clusters=k, n_init=50, random_state=SEED).fit(X)
        lab = km.labels_
        stab = np.mean([adjusted_rand_score(lab, KMeans(n_clusters=k, n_init=10, random_state=s).fit_predict(X)) for s in seeds])
        rows.append(dict(k=k, inertia=km.inertia_,
                         silhouette=silhouette_score(X, lab), davies_bouldin=davies_bouldin_score(X, lab),
                         calinski_harabasz=calinski_harabasz_score(X, lab), ari_seeds=stab,
                         min_cluster_size=int(np.bincount(lab).min())))
    return pd.DataFrame(rows)
scan = k_scan(Xs); print(scan.round(3).to_string())

def bootstrap_ari(X, k, B=100, seed=SEED):
    rng = np.random.default_rng(seed); base = KMeans(n_clusters=k, n_init=50, random_state=SEED).fit(X)
    aris = []
    for _ in range(B):
        idx = rng.choice(len(X), len(X), replace=True)
        km = KMeans(n_clusters=k, n_init=10, random_state=SEED).fit(X.iloc[idx])
        aris.append(adjusted_rand_score(base.labels_, km.predict(X)))
    return float(np.mean(aris)), float(np.std(aris))

Z = linkage(Xs.values, method='ward')
coph = cophenet(Z, pdist(Xs.values))[0]; print('cophenetic correlation (Ward):', round(float(coph), 3))
def hier_vs_kmeans(X, Z, k):
    h = fcluster(Z, k, 'maxclust'); km = KMeans(n_clusters=k, n_init=50, random_state=SEED).fit_predict(X)
    return adjusted_rand_score(h, km)
# dendrogram: scipy.cluster.hierarchy.dendrogram(Z, labels=Xs.index.tolist(), leaf_rotation=90); plt.savefig(REP/'dendrogram.png', dpi=200)

prof.assign(**{'in_clustering': prof.index.isin(Xs.index)}).to_parquet(PROC / 'cluster_profiles.parquet')
```
`k` is chosen **after** reading `scan` and bootstrap stability, and written to `config.yaml` with the reason. Report with unscaled cluster means and member lists.

### 6.4 Random Forest / SHAP dataset design
Target definitions (state the chosen primary **before** looking at test results; `implementation_plan.md` Step 7.2):
- **T1** (regression): `y = log1p(V_{c,t+1})`. Dominated by persistence; accuracy reference only.
- **T2** (regression on change): `y = log1p(V_{c,t+1}) - log1p(V_{c,t})`. Primary for explanation.
- **T3** (classification, market-growth class): from T2 or growth with thresholds (terciles or binary above-median) **computed on training years only**; restricted to rows with `V_{c,t} >= MIN_BASE`.

Split: **time-based**, no random shuffling. ASSUMPTION (to fix after the list of full FYs is known): test = latest complete target year(s); validation = the two target years before; train = all earlier target years. (`implementation_plan.md` gives the example "train FY2010-11 to FY2020-21, validation FY2021-22 to FY2022-23, test the latest full year"; the actual cut depends on which June-cutoff releases exist.) Splits are by **target year**: a row with features at `t` and target at `t+1` belongs to the split of year `t+1`, and the feature window must not use any information from a later split. Additionally, a **destination-held-out** check (a random 20 percent of destinations held out entirely) is prepared to test generalisation to new destinations. Expanding-window CV folds are generated for tuning.
```python
# UNTESTED - run the profiling cells first
def make_targets(feat, min_base=CFG_THR['MIN_BASE']):
    d = feat.sort_values(['iso3', 'fy_start']).copy()
    g = d.groupby('iso3')
    d['V_next'] = g.V.shift(-1)
    d['target_fy'] = d.fy_start + 1
    d['y_T1'] = np.log1p(d.V_next)
    d['y_T2'] = np.log1p(d.V_next) - d.logV
    d['base_ok'] = d.V >= min_base
    d = d[d.V_next.notna()]                                   # next FY must exist (full FY)
    return d

def define_splits(target_years, n_test=1, n_val=2):
    ty = sorted(target_years)
    test = ty[-n_test:]; val = ty[-(n_test + n_val):-n_test]; train = ty[:-(n_test + n_val)]
    assert len(train) >= 3, 'too few training years'
    return dict(train=train, val=val, test=test)

ds = make_targets(feat)
splits = define_splits(ds.target_fy.unique())
json.dump({k: [int(x) for x in v] for k, v in splits.items()}, open(PROC / 'splits.json', 'w'))
print(splits)

# T3 classes: thresholds from TRAIN rows only
tr = ds[ds.target_fy.isin(splits['train']) & ds.base_ok]
q = tr.y_T2.quantile([1/3, 2/3]).values
ds['y_T3'] = np.where(~ds.base_ok, np.nan, np.digitize(ds.y_T2, q))   # 0 low, 1 mid, 2 high
ds['split'] = np.select([ds.target_fy.isin(splits['train']), ds.target_fy.isin(splits['val']),
                         ds.target_fy.isin(splits['test'])], ['train', 'val', 'test'], default='unused')
# destination-held-out group flag (for the grouped generalisation check)
rng = np.random.default_rng(SEED); dest_list = np.array(sorted(ds.iso3.unique()))
held = set(rng.choice(dest_list, size=max(1, int(0.2 * len(dest_list))), replace=False))
ds['dest_heldout'] = ds.iso3.isin(held)
# expanding-window CV folds (target years): train on years < y, validate on y
cv_years = splits['train'] + splits['val']
folds = [(cv_years[:i], [cv_years[i]]) for i in range(max(3, 1), len(cv_years))]
```
**Leakage rules** (checked by asserts):
1. Features at year t use only data from years <= t (lags via `shift(k>0)` per destination; rolling windows backward only).
2. No feature uses `V_{t+1}`, `share_{t+1}`, or any shares computed with the grand total of year t+1.
3. Thresholds (T3 terciles, imputation medians, scaler, sparsity lists used for modelling) are fitted on the **training target years only**; wrap imputation/scaling in a `Pipeline` fitted on training folds.
4. Cluster labels used as a feature must come from profiles built only from years <= the training cutoff.
5. External variables at year t or earlier; when a source reports a calendar year that ends after the FY target, use the earlier year.
6. The test years are not looked at for choosing features, thresholds or hyperparameters; the test run happens once.
7. Destination lists for models are defined from training years (a destination first appearing after the training window is a new destination; document how it is handled).
```python
# UNTESTED - run the profiling cells first
def assert_no_leakage(ds, splits, feature_cols):
    for c in feature_cols:
        assert not c.startswith('y_') and 'next' not in c and 'target' not in c, c
    assert max(splits['train']) < min(splits['val']) <= max(splits['val']) < min(splits['test'])
    # lag columns must be unrelated to the next year's value: a crude check
    assert (ds.logV_lag1.dropna().index.isin(ds.index)).all()
    tr_max = max(splits['train'])
    assert ds[ds.split == 'train'].target_fy.max() == tr_max
    print('leakage asserts passed')
```

Correlated features and SHAP (`implementation_plan.md` Step 10): before modelling compute the correlation matrix (Spearman) and VIF; use groups from `FEATURE_GROUPS` for grouped SHAP; when two features have |rho| > 0.9 (proposed threshold) keep one for the main model and keep the full set as a sensitivity run; report both. Because SHAP credit can shift between correlated features, the dataset keeps both versions available (`rf_dataset_*` contains all candidate columns; selection is by a column list in `config.yaml`).
```python
# UNTESTED - run the profiling cells first
def vif_table(X):
    Xn = X.dropna(); C = np.corrcoef(Xn.values, rowvar=False)
    vif = np.diag(np.linalg.pinv(C)); return pd.Series(vif, index=X.columns, name='VIF')   # diag of inverse correlation matrix

internal_feats = [c for g in ['own_history', 'size_share', 'product_mix', 'shocks'] for c in FEATURE_GROUPS[g]]
Xtr = ds[ds.split == 'train'][internal_feats]
print(vif_table(Xtr).sort_values(ascending=False).round(1))
rho = Xtr.corr(method='spearman'); pairs = [(a, b, round(rho.loc[a, b], 2)) for i, a in enumerate(rho.columns) for b in rho.columns[i + 1:] if abs(rho.loc[a, b]) > 0.9]
print('highly correlated pairs (|rho|>0.9):', pairs)

keep_meta = ['iso3', 'fy_start', 'target_fy', 'split', 'dest_heldout', 'base_ok']
for T in ['T1', 'T2', 'T3']:
    out = ds[keep_meta + internal_feats + [f'y_{T}']].copy()
    if T == 'T3': out = out[out.base_ok & out.y_T3.notna()]
    out.to_parquet(PROC / f'rf_dataset_{T}.parquet', index=False)
    print(T, out.shape, out.split.value_counts().to_dict())
```

### 6.5 Trustworthy-AI data checklist (data side)
| Item | What to produce in this pipeline |
|---|---|
| Provenance | `inventory.csv`, `data_hashes.json` (SHA-256 of every raw and processed file), `env_versions.json`, parser version string in `config.yaml` |
| Missingness report | per-FY coverage matrix, NaN counts of every feature (`reports/missingness.csv`), external-variable missing share with the imputation rule used |
| Documentation of exclusions | `cleaning_log.csv` (rows and US$ removed at each step), `excluded_non_country_rows.parquet`, `destinations_dropped_for_sparsity.csv`, list of FYs excluded as partial |
| Validation transparency | `validation_summary.csv` (parent-child mismatches), `parse_failures.csv` |
| Revision handling | rule used (ASSUMPTION: latest report id), size of revisions where several releases exist |
| Fairness/coverage | weighted and unweighted indices; small destinations not dropped without notice |
| External data | source, retrieval date, licence note columns for each external file |
| Limits | no causal claims; re-export hubs; nominal US$ (price/volume not separable; quantity not verified) |

---

## 7. Final model-ready outputs

### 7.1 Files and schemas
All in `processed/` unless stated. `fy_start` int16 (e.g. 2017 = FY2017-18); values US$ nominal (float64).

| File | Grain | Key columns (dtype, unit) | Used for |
|---|---|---|---|
| `export_long_clean.parquet` | country x HS code x FY | `fy_start` int16, `fy` str, `cutoff_month` int8 (=6), `release_id` int16, `part` int8, `file_id` cat, `source_file` cat, `country_iso2` str, `iso3` str, `canonical_name` str, `merge_group` str, `hs_level` int8 (0 = country total, 2/4/6/8), `hs_code` str, `description` str, `value_usd` float64 (US$), `row_order` int32, `neg_flag` bool, `is_full_year` bool | audit trail, cube source |
| `country_map.csv` (external/) | ISO2 | `country_iso2`, `iso3`, `canonical_name`, `region`, `is_country`, `merge_group`, `income_group` (external), `review_status` | harmonisation, external merges |
| `hs_dictionary.parquet` | HS code | `hs_code`, `description`, `first_fy`, `last_fy` | labels |
| `dest_year.parquet` | iso3 x FY (complete grid) | `iso3`, `fy_start`, `V` (US$), `V_total_l0`, `V_sum_hs2`, `recon_gap`, `present` bool, `T` (US$, total over kept countries), `share` (0-1), `rank` | RQ1, all later tables |
| `dest_chapter_year.parquet` | iso3 x FY x chapter (sparse) | `X` (US$), `V_dest`, `P_chap`, `share_in_dest`, `share_in_chapter` | RQ2, product mix |
| `dest_hs6_year.parquet` | iso3 x FY x HS6 (sparse) | `X`, `P_hs6`, `share_in_hs6` | per-product HHI |
| `concentration_by_year.parquet` | FY x set | `N`, `HHI`, `HHI_norm`, `N_eff`, `top1`, `top5`, `entropy`, `evenness`, `exp_entropy`, `theil`, `set` | RQ1 |
| `hhi_by_chapter_year.parquet`, `hhi_by_hs6_year.parquet` | FY x product | `HHI_p`, `n_dest`, `P` | RQ2 |
| `features_destination_year.parquet` | iso3 x FY | features of 6.2 (float64), plus `outlier_flag`, external columns with `_missing` flags | supervised + clustering |
| `cluster_profiles.parquet` | iso3 | 7 profile features, `n_years`, `active_years`, `in_clustering` | K-Means / hierarchical |
| `rf_dataset_T1/T2/T3.parquet` | iso3 x FY (features at t) | meta (`iso3`, `fy_start`, `target_fy`, `split`, `dest_heldout`, `base_ok`), features, `y_T1` / `y_T2` / `y_T3` (class 0/1/2) | RF + SHAP |
| `splits.json` | - | lists of target years: train/val/test | all models |
| `top_sets.json` | - | top-N destination lists | RQ1 |
| `reports/*` | - | coverage, validation, cleaning log, missingness, env, hashes | trustworthy-AI appendix |

### 7.2 Data dictionary (core model variables)
| Variable | Definition | Unit / range | Source |
|---|---|---|---|
| `V` | export value to destination, FY | US$, >= 0 | EPB (VERIFIED field) |
| `share` | `V / sum V` over kept destinations in FY | 0-1 | derived |
| `logV` | `log1p(V)` | log US$ | derived |
| `dlog1p` | `log1p(V_t) - log1p(V_{t-1})` | log points | derived |
| `cagr3` | `(V_t / V_{t-3})^(1/3) - 1` | proportion | derived |
| `vol3` | std of `dlog1p` over t-2..t | log points | derived |
| `mix_hhi` | `sum_p (X_cp / V_c)^2` over HS2 chapters | 0-1 | derived |
| `mix_entropy` | `- sum_p w_p ln w_p`, `w_p = X_cp / V_c` | >= 0 | derived |
| `n_chap_ge1pct` | chapters with `w_p >= 0.01` | count | derived |
| `garment_share` | share of chapters 61 + 62 in exports to c | 0-1 | derived (grouping is a project choice) |
| `n_hs6_lines` | HS6 codes with positive value to c | count | derived |
| `years_since_first` | FY minus first FY with `V >= MIN_VALUE_ACTIVE` | years; left-censored flag | derived |
| `covid_fy` | 1 for FY2019-20 (ASSUMPTION) | 0/1 | project |
| `outlier_flag` | robust z of `dlog1p` beyond 3 | bool | derived (flag only) |
| `gdp_usd`, `gdp_pc`, `pop` | partner GDP, GDP per capita, population | external / unverified | World Bank WDI (candidate) |
| `dist_km`, `contig`, `comlang` | geography | external / unverified | CEPII (candidate) |
| `tariff_applied`, `rta_in_force`, `gsp_eba`, `ldc_status` | market access | external / unverified | WTO/ITC, WTO RTA, EU/UN (candidates) |
| `y_T1`, `y_T2`, `y_T3` | targets (6.4) | log, log change, class | derived |

### 7.3 Cell: final sanity checks and shapes
```python
# UNTESTED - run the profiling cells first
def final_checks():
    L = pd.read_parquet(PROC / 'export_long_clean.parquet', columns=['fy_start', 'hs_level', 'hs_code', 'value_usd', 'iso3'])
    DY = pd.read_parquet(PROC / 'dest_year.parquet'); F = pd.read_parquet(PROC / 'features_destination_year.parquet') \
        if (PROC / 'features_destination_year.parquet').exists() else feat
    print('long', L.shape, '| dest_year', DY.shape, '| features', F.shape)
    # 1 shares sum to 1 per FY
    s = DY.groupby('fy_start').share.sum(); assert np.allclose(s, 1.0, atol=1e-9), s
    # 2 no negative destination totals
    assert (DY.V >= 0).all(), 'negative destination totals: inspect'
    # 3 destination total vs chapter sum (relative gap small)
    gap = (DY.recon_gap.abs() / DY.V.replace(0, np.nan)).describe(); print('relative gap country total vs HS2 sum:\n', gap)
    # 4 unique keys
    assert not DY.duplicated(['iso3', 'fy_start']).any(); assert not F.duplicated(['iso3', 'fy_start']).any()
    # 5 FY coverage
    print('FYs:', sorted(DY.fy_start.unique())); print('destinations:', DY.iso3.nunique())
    # 6 split sanity: no overlap of target years
    sp = json.load(open(PROC / 'splits.json')); assert not (set(sp['train']) & set(sp['val']) | set(sp['val']) & set(sp['test']))
    # 7 no inf
    num = F.select_dtypes('number'); assert np.isfinite(num.fillna(0).values).all(), 'inf in features'
    for T in ['T1', 'T2', 'T3']:
        R = pd.read_parquet(PROC / f'rf_dataset_{T}.parquet'); print(T, R.shape, R.split.value_counts().to_dict())
final_checks()
```
(`print` shapes are the check; no expected numbers are stated because none are known.)

### 7.4 Definition of done
- [ ] All 229 data files parsed or listed in `parse_failures.csv` with a recorded decision (the `.jpg` excluded).
- [ ] Layout probe done for >= 1 file per FY and extension; `LAYOUT` finalised.
- [ ] Parts and releases understood; rule written into `config.yaml`.
- [ ] Validation summary reviewed; mismatches explained or bounded.
- [ ] `country_map.csv` manually reviewed; non-country rows documented.
- [ ] `export_long_clean.parquet` with cleaning log; FY coverage table; partial FYs excluded.
- [ ] Cube tables built; reconciliation of totals reported.
- [ ] Metric unit tests (hypothetical example) pass; `concentration_by_year` produced.
- [ ] Features, profiles, splits and RF datasets written; leakage asserts pass.
- [ ] External covariates (if used) merged with `source`, `retrieved_on`, `licence_note`; missingness reported.
- [ ] `data_hashes.json`, `env_versions.json`, `config.yaml` saved; notebooks re-runnable top to bottom.

---

## 8. Colab runbook

### 8.1 Order of notebooks
Times and RAM are **ASSUMPTIONS** (no run has been made); measure on the first run and record in `run_log.jsonl`.

| Notebook | Cells | Expected RAM / time (ASSUMPTION) | Failure handling |
|---|---|---|---|
| `00_setup.ipynb` | 1.2, 1.3, config load | low / minutes (rsync of 421 MB perhaps a few minutes) | if file count != 230, re-sync; if Drive quota/timeouts, copy in chunks |
| `01_inventory_profile.ipynb` | 2.2-2.4 | low / minutes | unmapped months: extend `MONTH_MAP`; no regex match: extend `FN_RE` and log |
| `02_parse.ipynb` | 3.2-3.5 | per file well under 1 GB; whole run maybe tens of minutes (xlsx read-only faster than xls?) | per-file try/except; failed files listed; re-run only failures; if RAM crash, restart runtime (finished Parquet persist) |
| `03_clean.ipynb` | 4.1-4.8 | peak RAM depends on scope; June-cutoff only is much smaller than all periods | manual step: edit `country_map.csv`; asserts stop the run on unmapped codes |
| `04_cube.ipynb` | 5.2-5.4 | moderate (HS6 table is the largest) | if HS6 table too large, filter to eligible destinations first or process FY by FY |
| `05_metrics_features.ipynb` | 6.1-6.2 | low-moderate | assert on FY gaps: handle missing FY before lags |
| `06_clustering_prep.ipynb` | 6.3 | low | if too few destinations after filters, lengthen the window or relax `MIN_YEARS_ACTIVE` |
| `07_supervised_dataset.ipynb` | 6.4, 7.3, hashes | low | leakage assert failures must be fixed, not suppressed |

Colab session limits: free sessions disconnect; Drive checkpoints make every notebook resumable. Avoid keeping all periods in memory at once.

### 8.2 Reproducibility record
```yaml
# configs/config.yaml (write after the first successful run; values below are placeholders/proposals)
project: paper4_export_concentration
seed: 42
parser_version: "0.1-untested"
raw_dir: raw
n_raw_files: 230
excluded_files: [".jpg screenshot"]
annual_cutoff_month: 6
release_rule: "latest report id wins (ASSUMPTION - confirmed? yes/no)"
parts_rule: "to be set after part_structure test"
external_year_alignment: "fy_start"        # or mean of fy_start and fy_start+1
thresholds: {MIN_VALUE_ACTIVE: 100000, MIN_BASE: 1000000, MIN_YEARS_ACTIVE: 5, HS6_MIN_YEARS: 3, HS6_MIN_TOTAL: 1000000, corr_threshold: 0.9, missing_impute_max: 0.10}
top_n: [5, 10, 20]
garment_chapters: ["61", "62"]
clustering: {window: "last 3 full FYs", k: null, k_reason: null, scaler: StandardScaler}
splits: {n_test: 1, n_val: 2}      # actual years in splits.json
targets: {primary: T2, accuracy_reference: T1, classification: T3}
package_versions_file: reports/env_versions.json
```
Data hash cell:
```python
# UNTESTED - run the profiling cells first
import hashlib
def sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(chunk), b''): h.update(b)
    return h.hexdigest()
hashes = {'raw': {p.name: sha256(p) for p in sorted(RAW.iterdir()) if p.is_file()},
          'processed': {p.name: sha256(p) for p in sorted(PROC.glob('*.parquet'))}}
json.dump(hashes, open(REP / 'data_hashes.json', 'w'), ensure_ascii=False, indent=1)
print(len(hashes['raw']), 'raw files hashed;', len(hashes['processed']), 'processed files hashed')
```
Keep code in Git (`code/`), processed small Parquet optionally in Git LFS or Drive only; never raw data in Git.

---

## 9. Risks and assumptions

| Assumption | How to test | Fallback |
|---|---|---|
| `.xls` files have the same `Country Details` layout (labels in col A, US$ in col B) | profiling cell 2.4; layout report for one file per FY and extension | write `.xls`/FY-specific `LAYOUT` entries; if sheets are absent, parse the `2/4/8 Digit` sheets instead |
| Parts `_01.._06` are slices of one report (disjoint) or duplicates | `part_structure` (4.2) | rule table in 4.2; if different views, keep one part and document |
| Highest report id is the latest revision | compare totals across release ids for the same (FY, cutoff) | keep the release matching the full-year cumulative; report revision size; run sensitivity with the lower id |
| A June-cutoff (full-year) release exists for most FYs | coverage matrix (2.3) | drop FYs without it from annual analysis; show year-to-date separately; do not mix cutoffs |
| Single-file FYs (2010-11, 2013-14) are full-year | check `cutoff_month` and country count of that file | if not full-year, exclude; document gap, which breaks consecutive-year lags (then lag logic must use observed years only) |
| Country rows contain only countries (no aggregates) | `non-2-letter codes`, keyword scan, manual review of the 359-ish strings | move non-country rows to the excluded table; report their value share |
| ISO2 code is stable and names change only cosmetically | names-per-code and codes-per-name checks | `merge_group` mapping; sensitivity with merged successor states |
| ISO3 mapping via `pycountry` + manual table is complete | `iso3.isna()` list | manual overrides (XK, AN, TW, others) |
| Children sum to parent within rounding | validation (3.3, 3.5) | report mismatch size; use the official country total (level 0) for destination totals and the HS2 sum for chapter shares; flag the gap |
| `Country Summary` sheet is unreliable (misaligned in the inspected file) | alignment cell (2.4) | ignore it; never use it for totals |
| Absence = structural zero in a full FY | cannot be tested from files alone; compare with an external partner list | NA instead of 0 for suspicious years; sensitivity analysis (drop zeros) |
| HS edition changes affect only HS6/HS8 comparisons | HS6 appear/disappear diagnostic (4.5) | restrict to HS2/HS4; HS6 stable-code subset; add UN concordance (external) |
| Nominal US$ values are comparable across years | not testable without deflators | optional US price-index deflation as a robustness run (external); say price and volume are not separated |
| Thresholds (MIN_BASE, MIN_YEARS_ACTIVE, corr 0.9, etc.) are reasonable | sensitivity grid on thresholds (descriptive results only; not on test set) | report results under alternative values |
| Few years per destination limit lags/CV | count of usable rows per split | pool destinations; shorter windows; fewer lags; report uncertainty |
| COVID-19 FY is FY2019-20 | inspect totals around it | shock dummy placement as sensitivity |
| External covariates available for all destinations | missingness report | drop feature/destination above threshold; run models with and without external features |
| Colab free tier (about 12 GB RAM, ephemeral disk) suffices | memory logs per notebook | FY-by-FY processing; Parquet column projection; `PARSE_SCOPE='fullyear'` |
| Re-exports via hubs do not distort destination meaning | not examined | state as limitation (research_plan 13); sensitivity excluding hub economies |

Not claimed anywhere in this plan: any count, share, index value or trend for the real data. All such numbers must come from running the notebooks.
