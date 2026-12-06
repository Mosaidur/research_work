# Dataset Preprocessing Plan (Google Colab): from raw EPB files to a training-ready dataset

Paper: AI-Driven Export Diversification and Product Competitiveness Analysis in Bangladesh: A Data-Driven Approach Using HS-8 Trade Statistics (K-Means, hierarchical clustering, PCA, Random Forest, RCA, HHI, growth).

This document is consistent with `implementation_plan.md` and `research_plan.md` in this folder and with `C:\Resreach\IMPLEMENTATION_PLAN.md`. It replaces the "install Python on the PC" route of Step 0 of `implementation_plan.md` with Google Colab, because Python is not installed on the author's PC. Everything that is not on the list of verified facts below is an **ASSUMPTION** and is labelled so.

**Status of the code.** No code in this document could be executed in the environment where it was written. Every code block is labelled "untested - run the profiling cells first". It contains `assert` and `print` statements so that a wrong assumption fails loudly. No result is claimed anywhere; worked examples are hypothetical and use invented toy numbers only.

---

## 0. Purpose, inputs, outputs, flow

### 0.1 Verified facts about the raw data (the only things taken as given)

| Fact | Detail |
|---|---|
| Files | 230 files in `C:\Resreach\data\raw`: 131 `.xls` (binary), 98 `.xlsx`, 1 `.jpg` screenshot (exclude). About 421 MB. |
| Filename pattern | `<FY short>_<FY long>[-](<period>)_r<report id>_<NN part>_Country_Wise_Export_Goods[...]`, for example `2017-18_2017-2018(জুলাই-অক্টোবর)_r167_01_Country_Wise_Export_Goods.xlsx`. Bengali month names with spelling variants (জানুয়ারী/জানুয়ারি, ফ্রেবুয়ারি/ফেব্রুয়ারি, stray `্`, trailing `-`, a few English such as `July-April`). |
| Files per FY (names only) | 2010-11:1; 2011-12:12; 2012-13:12; 2013-14:1; 2014-15:12; 2015-16:72 (12 periods x 6 parts); 2016-17:12; 2017-18:12; 2018-19:13; 2019-20:12; 2020-21:12; 2021-22:12; 2022-23:5; 2023-24:12; 2024-25:12; 2025-26:13; 2026-27:4. `.xls` up to FY2018-19, `.xlsx` after. |
| One `.xlsx` inspected (2017-18 Jul-Oct, r167_01) | Sheets `Country Details`, `Country Summary`, `2 Digit`, `4 Digit`, `6 Digit`, `8 Digit`. `Country Details`: 28,658 rows, columns A:B only; A1 = `Value US$`; B3 holds a header string like `AE:UNITED ARAB EMIRATES`; from row 4, column A is a label and B a US$ value: a country row (country total), then HS chapter (2-digit), heading (4), subheading (6), tariff-line (8) rows, then the next country; last row `Total`. Label format `CODE: description` with inconsistent spacing after the colon, so regexes must allow an optional space. Level = code length (2/4/6/8; two letters = country). The `8 Digit` sheet lists per country only 8-digit rows with unrounded floats; `Country Details` values are rounded to 2 decimals. `Country Summary` (183 rows) looks misaligned in that file, so it is treated as unreliable until checked. |

### 0.2 Not verified (must be profiled in Section 2 before trusting any code below)

Older `.xls` layout; meaning of the r-numbers and parts `_01`..`_06` (splits of one release vs separate revisions); whether one period appears in several files; monthly figures; quantity; HS edition per year; whether aggregates or regions appear among country rows; whether all values are US$.

A hypothesis worth testing (**ASSUMPTION**): the `.xls` format has a hard limit of 65,536 rows per sheet. `Country Details` of one four-month `.xlsx` already has 28,658 rows, so a full-year `.xls` release may not fit in one sheet, which could be the reason for the six parts in FY2015-16. If so, a part may start in the middle of a country block (children without a country row). The parser below handles this case ("orphan rows") but the profile cells must confirm it.

### 0.3 Inputs and outputs

- **Input:** the 229 spreadsheets (230 minus the `.jpg`), read-only, never edited.
- **Needed from outside (not in raw files):** world exports by HS-6 product and world total exports per year (Section 6.7), for Balassa RCA only. If it is unavailable, the fallback of Section 6.8 is used and every table is labelled "specialisation index", not "RCA".
- **Outputs (all Parquet unless stated):** parsed per-file tables, a cleaned long table, annual product panels at HS-2/4/6/8, product-by-country sparse matrices, concentration indices, a feature table per product and end-year, a clustering-ready matrix, a Random-Forest dataset with time-based splits, a data dictionary and quality reports (full list in Section 7).

### 0.4 Flow diagram

```
 raw EPB files (230; .xls/.xlsx/.jpg)           external world data (HS-6, optional route)
        |                                                   |
 [2] inventory: parse filename -> fy, period, cutoff,       |
     report id, part; coverage matrix; flags; drop .jpg     |
        |                                                   |
 [2] profile ONE .xls + ONE .xlsx (+ one multi-part release)|
        |  decision table "if profile shows X then Y"       |
 [3] parse 'Country Details' -> long table, state machine   |
     (country carried down rows), per-file Parquet          |
        |  per-file validation (sums vs country total)      |
 [4] clean: non-data rows, release/part resolution,         |
     negatives/zeros/missing, country + HS hygiene,         |
     HS-6 concordance, FY July-June, outlier flags, DQ report
        |                                                   |
 [5] annual panels HS-8/6/4/2, product x year, product x    |
     country (sparse), chapter aggregates, filters          |
        |                                                   v
 [6] features + indices: share, HHI, growth, volatility, destinations, RCA (merge at HS-6)
        |
        +--> clustering-ready matrix (log/winsorise/scale, VIF, PCA prep) -> K-Means, hierarchical, PCA
        +--> Random Forest dataset (origin-year rows, targets, time-based splits with embargo)
        |
 [7] model-ready files + data dictionary + definition-of-done checklist
```

---

## 1. Colab setup

### 1.1 Drive folder layout

Create this once in Google Drive (`MyDrive/paper2_epb/`):

```
paper2_epb/
  raw/        the 229 spreadsheets (+ the .jpg may sit here but is ignored); read-only by convention
  interim/    parsed/ (one Parquet per file), validation/, clean/
  processed/  panels, features, model-ready files, data dictionary
  reports/    inventory, coverage matrix, validation and data-quality reports, figures
  code/       optional saved copies of the helper cells
  configs/    config.yaml, requirements_lock.txt, raw_manifest.csv
  external/   world export data (with source, download date, units noted)
```

### 1.2 Uploading the 421 MB (not via Git)

Do not put the raw data in the Git repository (421 MB total; the repository plan already flags size). Options, in order of preference:

1. In the browser, open Google Drive, create `paper2_epb/raw`, and drag-and-drop the folder `C:\Resreach\data\raw` (Drive uploads folders directly). Keep the original names.
2. If the browser upload is unreliable, zip into three archives of about 140 MB each, upload them, and unzip in Colab (`shutil.unpack_archive`). Unicode (Bengali) file names inside zips can be mangled by some zip tools; the safest check is to count the files and compare names after unzipping (the inventory cell does this: expect 230 files).
3. Drive for Desktop (sync folder) also works.

Reading 229 files directly from the mounted Drive is slow, so the setup cell copies `raw/` to the local ephemeral disk (`/content/work/raw`) at the start of each session (copy only what is missing). Outputs are written to Drive so they survive a session restart.

### 1.3 Setup cell: mount, paths, seeds, config

```python
# untested - run the profiling cells first
from google.colab import drive
drive.mount('/content/drive')

import os, sys, random, json, hashlib, platform, shutil, re, unicodedata, time, warnings
from pathlib import Path
import numpy as np
import pandas as pd

DRIVE_ROOT = Path('/content/drive/MyDrive/paper2_epb')
D = {k: DRIVE_ROOT / k for k in ['raw', 'interim', 'processed', 'reports', 'code', 'configs', 'external']}
for p in D.values():
    p.mkdir(parents=True, exist_ok=True)
for sub in ['parsed', 'validation', 'clean']:
    (D['interim'] / sub).mkdir(exist_ok=True)

LOCAL = Path('/content/work')            # ephemeral, fast disk
RAW_LOCAL = LOCAL / 'raw'
RAW_LOCAL.mkdir(parents=True, exist_ok=True)

# copy raw files that are not yet on the local disk (safe to re-run after a restart)
n_copied = 0
for src in D['raw'].rglob('*'):
    if src.is_file():
        dst = RAW_LOCAL / src.relative_to(D['raw'])
        if not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            n_copied += 1
print('copied now:', n_copied, '| files on local disk:', sum(1 for _ in RAW_LOCAL.rglob('*') if _.is_file()))

SEED = 42
random.seed(SEED); np.random.seed(SEED)
os.environ['PYTHONHASHSEED'] = str(SEED)

# analysis configuration (written to configs/config.yaml in Section 8)
CFG = dict(
    seed=SEED,
    annual_cutoff_fiscal=12,          # June = month 12 in July-June order
    parse_scope='annual_first',       # 'annual_first' (cutoff 12 only) or 'all'
    tol_abs_usd=1.0, tol_rel=1e-6,    # validation tolerance (ASSUMPTION, see 3.5)
    window_years=5, min_pos_years=4,  # feature window and minimum history (PROPOSED, see 5.5)
    min_mean_value_usd=10_000,        # PROPOSED minimum mean annual value (see 5.5)
    horizon_h=3,                      # Random Forest horizon (PROPOSED, implementation_plan Step 8.2)
    winsor=(0.01, 0.99),
)
print(platform.python_version(), pd.__version__, np.__version__)
```

### 1.4 Packages, pinning, checkpointing

Colab already has pandas, numpy, scipy, scikit-learn, matplotlib, seaborn and pyarrow. Missing or version-sensitive ones:

```python
# untested - run the profiling cells first
# xlrd >= 2.0 reads only the old .xls format (that is what we need for .xls); openpyxl reads .xlsx
!pip -q install "xlrd==2.0.1" openpyxl shap statsmodels pycountry pyyaml
# if pip changed numpy/pandas, use Runtime > Restart session once, then re-run the setup cell.

import xlrd, openpyxl, pyarrow, sklearn, scipy, matplotlib, seaborn, shap, statsmodels
for m in [pd, np, xlrd, openpyxl, pyarrow, sklearn, scipy, matplotlib, seaborn, shap, statsmodels]:
    print(m.__name__, m.__version__)
assert int(xlrd.__version__.split('.')[0]) >= 2
```

Pinning: after the first successful run, execute `!pip freeze > /content/drive/MyDrive/paper2_epb/configs/requirements_lock.txt` and, in later sessions, install from that file (`!pip -q install -r .../requirements_lock.txt`). The Colab base image changes over time, so the lock file plus the printed versions are the reproducibility record.

**Checkpointing rule (session restarts).** The Colab session can be recycled at any time and its disk is ephemeral. Therefore (a) every long step writes its result to Drive Parquet before the next step starts, (b) every step starts by checking whether its output exists and skips if so, (c) the parsing loop writes one Parquet per input file and keeps a manifest, so a restart resumes at the first unparsed file. Helper cells (function definitions) are cheap: simply re-run them after a restart; optionally save them to `code/` with `%%writefile`.

---

## 2. File inventory and profiling

### 2.1 Inventory code

Why: the file names carry the fiscal year, period, report id and part. Everything later (annual release choice, duplicates, coverage) depends on parsing them correctly, so the parse is tested on every name and unparsed names are listed.

```python
# untested - run the profiling cells first
import difflib

def nfc(s):
    return unicodedata.normalize('NFC', s)

# calendar month numbers; keys are NFC-normalised below. Variants are ASSUMED from the task notes
# and from common Bengali spellings; the "unparsed / fuzzy" report will reveal anything missing.
_BN = {
    1:  ['জানুয়ারি', 'জানুয়ারী', 'জানুআরি', 'জানুয়ারি-'],
    2:  ['ফেব্রুয়ারি', 'ফেব্রুয়ারী', 'ফ্রেবুয়ারি', 'ফ্রেবুয়ারী', 'ফেব্রুআরি'],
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
_EN = {1: ['january', 'jan'], 2: ['february', 'feb'], 3: ['march', 'mar'], 4: ['april', 'apr'],
       5: ['may'], 6: ['june', 'jun'], 7: ['july', 'jul'], 8: ['august', 'aug'],
       9: ['september', 'sept', 'sep'], 10: ['october', 'oct'], 11: ['november', 'nov'],
       12: ['december', 'dec']}
MONTH_MAP = {}
for m, names in {**{k: v for k, v in _BN.items()}}.items():
    for n in names:
        MONTH_MAP[nfc(n).strip('-')] = m
for m, names in _EN.items():
    for n in names:
        MONTH_MAP[n] = m

FISCAL_ORDER = {7: 1, 8: 2, 9: 3, 10: 4, 11: 5, 12: 6, 1: 7, 2: 8, 3: 9, 4: 10, 5: 11, 6: 12}  # July = 1

def clean_token(tok):
    t = nfc(tok)
    t = re.sub('[\u200c\u200d]', '', t)           # zero-width joiners
    t = t.strip().strip('-–—').strip()
    t = t.rstrip('\u09cd')                        # stray trailing hasanta (virama)
    t = re.sub(r'\s+', '', t)
    return t.lower() if t.isascii() else t

def month_from_token(tok):
    """returns (calendar_month or None, how) ; how in {'exact','fuzzy','none'}"""
    t = clean_token(tok)
    if t in MONTH_MAP:
        return MONTH_MAP[t], 'exact'
    close = difflib.get_close_matches(t, MONTH_MAP.keys(), n=1, cutoff=0.8)
    if close:
        return MONTH_MAP[close[0]], 'fuzzy'
    return None, 'none'

FN_FY = re.compile(r'^(\d{4})-(\d{2})_(\d{4})-(\d{4})')
FN_RID = re.compile(r'_r(\d+)_')
FN_PART = re.compile(r'_r\d+_(\d{2})_')
FN_PERIOD = re.compile(r'\(([^)]*)\)')

def parse_filename(path):
    stem = nfc(Path(path).stem)
    out = dict(source_file=Path(path).name, stem=stem, parse_ok=False, note='')
    m = FN_FY.match(stem)
    if not m:
        out['note'] = 'no FY prefix'; return out
    out['fy_start'] = int(m.group(1)); out['fy_label'] = f'{m.group(1)}-{m.group(4)[-2:]}'
    if int(m.group(3)) != out['fy_start']:
        out['note'] += 'fy long/short mismatch;'
    r = FN_RID.search(stem); p = FN_PART.search(stem)
    out['report_id'] = int(r.group(1)) if r else np.nan
    out['part'] = int(p.group(1)) if p else np.nan
    pm = FN_PERIOD.search(stem)
    period = pm.group(1) if pm else ''
    out['period_raw'] = period
    toks = [t for t in re.split(r'[-–—]', period) if clean_token(t)]
    if not toks:
        out['note'] += 'no period;'; return out
    first, how1 = month_from_token(toks[0]); last, how2 = month_from_token(toks[-1])
    if first is None or last is None:
        out['note'] += f'unknown month token in {period!r};'; return out
    out['start_cal'] = first; out['cutoff_cal'] = last
    out['start_fiscal'] = FISCAL_ORDER[first]; out['cutoff_fiscal'] = FISCAL_ORDER[last]
    out['month_match'] = 'fuzzy' if 'fuzzy' in (how1, how2) else 'exact'
    if out['start_fiscal'] != 1:
        out['note'] += 'period does not start in July;'          # cumulative July-start is an ASSUMPTION
    out['parse_ok'] = not (np.isnan(out['report_id']) or np.isnan(out['part']))
    if not out['parse_ok']:
        out['note'] += 'missing report id or part;'
    return out

files = sorted(p for p in RAW_LOCAL.rglob('*') if p.is_file())
rows = []
for p in files:
    ext = p.suffix.lower()
    if ext not in ('.xls', '.xlsx'):
        rows.append(dict(source_file=p.name, ext=ext, excluded=True, parse_ok=False, note='not a spreadsheet'))
        continue
    r = parse_filename(p); r.update(ext=ext, excluded=False, size_mb=p.stat().st_size / 1e6, path=str(p))
    r['file_id'] = hashlib.sha1(nfc(p.name).encode('utf-8')).hexdigest()[:10]
    rows.append(r)
inv_all = pd.DataFrame(rows)
inv = inv_all[~inv_all.excluded].copy()

print('files total:', len(inv_all), '| spreadsheets:', len(inv), '| excluded:', inv_all.excluded.sum())
print(inv.ext.value_counts().to_dict(), '| total MB: %.0f' % inv_all.get('size_mb', pd.Series([0])).sum())
assert inv.file_id.is_unique, 'file_id collision (two names hash alike) - use a longer hash'
bad = inv[~inv.parse_ok | inv.note.ne('')]
print('files with parse problems or notes:', len(bad))
display(bad[['source_file', 'period_raw', 'note']].head(50))
print('fuzzy month matches (check by eye):')
display(inv[inv.month_match.eq('fuzzy')][['source_file', 'period_raw']])
inv.to_parquet(D['interim'] / 'inventory.parquet')
```

Expected checks (not results): 230 files in total, 1 excluded, 229 spreadsheets; if the count differs, find out why before going on. Any file in `bad` must be fixed by extending `MONTH_MAP` (do not edit the files).

### 2.2 Coverage matrix, gaps and duplicates

```python
# untested - run the profiling cells first
ok = inv[inv.parse_ok].copy()
ok['cutoff_fiscal'] = ok.cutoff_fiscal.astype(int); ok['report_id'] = ok.report_id.astype(int); ok['part'] = ok.part.astype(int)

cov_files = ok.pivot_table(index='fy_label', columns='cutoff_fiscal', values='source_file', aggfunc='count').fillna(0).astype(int)
cov_rids = ok.groupby(['fy_label', 'cutoff_fiscal']).report_id.nunique().unstack(fill_value=0)
cov_parts = ok.groupby(['fy_label', 'cutoff_fiscal']).part.nunique().unstack(fill_value=0)
print('files per FY x cutoff month (1=Jul ... 12=Jun):'); display(cov_files)
print('distinct report ids per FY x cutoff (>1 means several releases for one period):'); display(cov_rids)
print('distinct parts per FY x cutoff:'); display(cov_parts)

flags = []
for fy, g in ok.groupby('fy_label'):
    cutoffs = set(g.cutoff_fiscal)
    flags.append(dict(fy_label=fy, n_files=len(g), cutoffs=sorted(cutoffs),
                      has_june_release=12 in cutoffs,
                      missing_cutoffs=sorted(set(range(1, 13)) - cutoffs),
                      multi_release_periods=sorted(c for c, n in g.groupby('cutoff_fiscal').report_id.nunique().items() if n > 1),
                      max_parts=g.part.max()))
fy_flags = pd.DataFrame(flags)
display(fy_flags)
dups = ok[ok.duplicated(['fy_label', 'cutoff_fiscal', 'report_id', 'part'], keep=False)]
print('exact (fy, cutoff, report_id, part) duplicates:', len(dups)); display(dups[['source_file']].head(20))
cov_files.to_csv(D['reports'] / 'coverage_files.csv'); fy_flags.to_csv(D['reports'] / 'fy_flags.csv', index=False)
```

How to read it: the row for FY2015-16 should show six parts per period if the filename count is right. FY2018-19 and FY2025-26 have 13 files, so one period probably appears twice (two report ids, or a part 02): the `cov_rids` matrix shows which. FY2022-23 (5 files) and FY2010-11 / FY2013-14 (1 file) probably lack a June release; `has_june_release` tells which fiscal years can enter the annual analysis directly.

### 2.3 Profiling cells (confirm the unverified facts on real files)

Run both cells on one `.xls` (choose the earliest FY, then also a 2015-16 file) and one `.xlsx`. Nothing is parsed into the long table yet.

```python
# untested - run the profiling cells first
import xlrd

def profile_workbook(path, head=12, tail=4):
    path = Path(path); print('=' * 100); print(path.name, '|', path.suffix, '|', round(path.stat().st_size / 1e6, 2), 'MB')
    if path.suffix.lower() == '.xls':
        wb = xlrd.open_workbook(str(path), on_demand=True)
        print('sheets:', wb.sheet_names())
        for name in wb.sheet_names():
            sh = wb.sheet_by_name(name)
            print(f'  [{name}] rows={sh.nrows} cols={sh.ncols}')
        name = next((n for n in wb.sheet_names() if 'country details' in n.lower()), wb.sheet_names()[0])
        sh = wb.sheet_by_name(name)
        print('using sheet:', name, '| xls row limit is 65536; nrows =', sh.nrows)
        raw = [[sh.cell_value(r, c) for c in range(min(sh.ncols, 6))] for r in range(sh.nrows)]
        wb.release_resources()
        df = pd.DataFrame(raw)
    else:
        xl = pd.ExcelFile(path, engine='openpyxl')
        print('sheets:', xl.sheet_names)
        for name in xl.sheet_names:
            d = xl.parse(name, header=None, nrows=3)
            print(f'  [{name}] first-3-rows shape={d.shape}')
        name = next((n for n in xl.sheet_names if 'country details' in n.lower()), xl.sheet_names[0])
        df = xl.parse(name, header=None)
        print('using sheet:', name)
    print('shape:', df.shape); display(df.head(head)); display(df.tail(tail))
    a = df.iloc[:, 0].astype(str).str.strip()
    lab = a.str.extract(r'^([A-Za-z]{2}|\d+)\s*:\s*(.*)$')
    print('A1 / B1:', df.iloc[0, :2].tolist(), '| non-empty col A:', (a != '').sum())
    kind = lab[0].dropna().map(lambda c: 'country' if c.isalpha() and len(c) == 2 else f'hs{len(c)}')
    print('label kinds:', kind.value_counts().to_dict())
    print('first 3 labels without a match:', a[lab[0].isna() & (a != '') & (a != 'nan')].head(3).tolist())
    first_country = a[a.str.match(r'^[A-Za-z]{2}\s*:')].index.min()
    first_hs = a[a.str.match(r'^\d{2,8}\s*:')].index.min()
    print('first country row index:', first_country, '| first HS row index:', first_hs, '(HS before country => orphan rows)')
    num = pd.to_numeric(df.iloc[:, 1], errors='coerce')
    print('col B numeric share: %.3f | negatives: %d | zeros: %d' % (num.notna().mean(), (num < 0).sum(), (num == 0).sum()))
    return df

xls_ex = inv[(inv.ext == '.xls') & inv.parse_ok].sort_values(['fy_start', 'cutoff_fiscal', 'part']).iloc[0]
xlsx_ex = inv[(inv.ext == '.xlsx') & inv.parse_ok].sort_values(['fy_start', 'cutoff_fiscal', 'part']).iloc[0]
df_xls = profile_workbook(xls_ex.path)
df_xlsx = profile_workbook(xlsx_ex.path)
```

```python
# untested - run the profiling cells first
# Do the six parts of one 2015-16 release split ONE release? Compare their country sets and row counts.
g = inv[(inv.fy_start == 2015) & (inv.cutoff_fiscal == 12) & inv.parse_ok].sort_values('part')
print(g[['source_file', 'report_id', 'part', 'ext']])
sets = {}
for _, r in g.iterrows():
    d = profile_workbook(r.path, head=3, tail=2)
    a = d.iloc[:, 0].astype(str).str.strip()
    sets[int(r.part)] = set(a[a.str.match(r'^[A-Za-z]{2}\s*:')].str[:2].str.upper())
parts = sorted(sets)
for i in parts:
    for j in parts:
        if i < j:
            print(f'parts {i} vs {j}: countries {len(sets[i])}/{len(sets[j])}, overlap {len(sets[i] & sets[j])}')
```

If the June release of FY2015-16 does not exist, take any period of 2015-16 with six parts. Also run `profile_workbook` on the first file of FY2022-23 and the single file of FY2010-11 to see what period each covers.

### 2.4 Decision table: if the profile shows X then Y

| If the profile shows | Then |
|---|---|
| `.xls` has a sheet `Country Details` with the same A:B layout | The single parser of Section 3 is used for both formats. |
| `.xls` sheet name differs or the layout has more columns | Write a second parse function (copy of Section 3 with a different column index); keep the output schema identical. |
| `.xls` `nrows` equals 65,536 or close, and a part starts with HS rows before any country row | Hypothesis confirmed: parts are row-splits of one release. Use the orphan-carry rule of 4.3. |
| Parts have disjoint country sets | Parts are splits by country; concatenate all parts of a release. |
| Parts have overlapping country sets | Check whether the overlapping values are equal: equal means duplicate listing (drop exact duplicates); different means revisions (use the "latest report id wins" rule of 4.3, after confirming with the release dates if any are visible). |
| Same (FY, cutoff) has two report ids | Two releases for one period: apply rule 4.3 (ASSUMPTION: higher id is later). Compare totals; if the totals differ materially, record it in the DQ report. |
| A1 is not `Value US$` in some file | Do not mix: record the unit string per file; convert or exclude; never add values in different units. |
| Values have fractional cents in `8 Digit` but 2 decimals in `Country Details` | Use `Country Details` (one parser, full hierarchy) and a tolerance in the validation (3.5); optionally cross-check the 8-digit sums with the `8 Digit` sheet for a few files. |
| Country rows include codes that are not ISO alpha-2 (regions, "unspecified", groups) | Keep them in the long table with `is_aggregate=True`; exclude them from destination counts (6.5) but keep them in totals (4.4). |
| First rows hold a pivot-style header such as `AE:UNITED ARAB EMIRATES` in column B | Ignored: only column A labels and column B numbers are read. |
| `Country Summary` totals differ from the country rows of `Country Details` | Ignore `Country Summary`; it is not used for training data (optionally report the mismatch rate). |
| The June (cutoff 12) release is absent for a FY | That FY is a partial year: excluded from annual statistics, listed in the DQ report (no estimation by scaling). |
| 2010-11 or 2013-14 single file covers a full year | Treat as annual only after reading the period in the filename and the `Total` row; otherwise partial. |
| Quantity columns or monthly columns appear | Out of scope for this paper; note in the data dictionary and in Section 9. |

---

## 3. Parsing to the long table

### 3.1 Target schema

`[fy, cutoff_month, release_id, part, source_file, country_iso2, country_name, hs_level, hs_code, description, value_usd, row_order]` plus helper columns `fy_start` (int), `orphan` (bool) and `file_id`. `cutoff_month` is in fiscal order (1 = July ... 12 = June). `hs_level` is 0 for a country-total row, and 2, 4, 6 or 8 for HS rows. Country-total rows are kept in the long table because the validation needs them.

### 3.2 Row logic

Reading only columns A and B of `Country Details`. For each row: strip the label; if it is empty or starts with `total` (the grand-total row), store it as the file's grand total and skip; match the label with an optional-space regex `^\s*(CODE)\s*:\s*(description)$`; two letters start a new country block and become the carried "current country"; digit codes of length 2/4/6/8 become HS rows of the current country; anything else is written to a reject list with its row number (so that nothing disappears silently). Rows before the first country row are orphans (flag `orphan=True`, country empty); they are resolved in 4.3 only if the profiling showed parts split inside a country block.

### 3.3 Parser code

```python
# untested - run the profiling cells first
LABEL_RE = re.compile(r'^\s*([A-Za-z]{2}|\d{8}|\d{6}|\d{4}|\d{2})\s*:\s*(.*?)\s*$')   # optional space after ':'
LOOSE_RE = re.compile(r'^\s*([A-Za-z]{2}|\d+)\s*:')                                   # for reporting odd codes

def _num(v):
    if v is None or v == '':
        return np.nan
    if isinstance(v, (int, float, np.number)):
        return float(v)
    s = str(v).strip().replace(',', '')
    try:
        return float(s)
    except ValueError:
        return np.nan

def _iter_ab_xlsx(path, sheet_hint='country details'):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    name = next((n for n in wb.sheetnames if sheet_hint in n.lower()), None)
    assert name is not None, f'no Country Details sheet in {path}: {wb.sheetnames}'
    ws = wb[name]
    for a, b in ws.iter_rows(min_col=1, max_col=2, values_only=True):
        yield a, b
    wb.close()

def _iter_ab_xls(path, sheet_hint='country details'):
    wb = xlrd.open_workbook(path, on_demand=True)
    name = next((n for n in wb.sheet_names() if sheet_hint in n.lower()), None)
    assert name is not None, f'no Country Details sheet in {path}: {wb.sheet_names()}'
    sh = wb.sheet_by_name(name)
    A = sh.col_values(0); B = sh.col_values(1) if sh.ncols > 1 else [None] * sh.nrows
    wb.release_resources()
    for a, b in zip(A, B):
        yield a, b

def parse_country_details(path):
    """returns (long_df, rejects_df, meta). One file -> one DataFrame. Hierarchy from code length."""
    path = str(path)
    it = _iter_ab_xls(path) if path.lower().endswith('.xls') else _iter_ab_xlsx(path)
    rows, rejects = [], []
    cur_cc = cur_cn = None
    grand_total, a1 = np.nan, None
    for i, (a, b) in enumerate(it):
        if i == 0:
            a1 = a
        if a is None:
            continue
        s = nfc(str(a)).strip()
        if s == '' or s.lower() == 'nan':
            continue
        if s.lower().startswith('total'):
            grand_total = _num(b); continue
        m = LABEL_RE.match(s)
        if not m:
            if i > 0 and LOOSE_RE.match(s):
                rejects.append((i, s[:80], 'odd code length'))
            elif i > 0:
                rejects.append((i, s[:80], 'no code'))
            continue
        code, desc = m.group(1), m.group(2)
        val = _num(b)
        if code.isalpha():
            cur_cc, cur_cn = code.upper(), desc
            rows.append((cur_cc, cur_cn, 0, None, desc, val, i, False))
        else:
            rows.append((cur_cc, cur_cn, len(code), code, desc, val, i, cur_cc is None))
    df = pd.DataFrame(rows, columns=['country_iso2', 'country_name', 'hs_level', 'hs_code',
                                     'description', 'value_usd', 'row_order', 'orphan'])
    rej = pd.DataFrame(rejects, columns=['row_order', 'text', 'reason'])
    meta = dict(a1=str(a1), grand_total=grand_total, n_rows=len(df), n_rejects=len(rej),
                n_orphans=int(df.orphan.sum()) if len(df) else 0)
    return df, rej, meta
```

Notes on why: the carried-country state machine is needed because the hierarchy is encoded in row order, not in columns. `hs_code` is kept as text so that leading zeros survive (`03061700`). Numeric cells in `.xls` are floats; labels are text. All reads use only A:B, which matches the verified layout of the one inspected `.xlsx` (the `.xls` layout is an assumption until profiled).

### 3.4 Run over all files, one Parquet per file, resumable

```python
# untested - run the profiling cells first
sel = inv[inv.parse_ok].copy()
if CFG['parse_scope'] == 'annual_first':
    sel = sel[sel.cutoff_fiscal == CFG['annual_cutoff_fiscal']]       # parse June releases first; rerun with 'all' later if needed
sel = sel.sort_values(['fy_start', 'cutoff_fiscal', 'report_id', 'part'])
print('files to parse:', len(sel))

manifest_path = D['interim'] / 'parse_manifest.csv'
manifest = pd.read_csv(manifest_path) if manifest_path.exists() else pd.DataFrame()
done = set(manifest.file_id) if len(manifest) else set()
new_rows = []
for _, r in sel.iterrows():
    out = D['interim'] / 'parsed' / f'{r.file_id}.parquet'
    if r.file_id in done and out.exists():
        continue
    t0 = time.time()
    try:
        df, rej, meta = parse_country_details(r.path)
        assert len(df) > 0, 'no data rows parsed'
        df = df.assign(fy=r.fy_label, fy_start=int(r.fy_start), cutoff_month=int(r.cutoff_fiscal),
                       release_id=int(r.report_id), part=int(r.part), source_file=r.source_file, file_id=r.file_id)
        df['hs_level'] = df.hs_level.astype('int8')
        df.to_parquet(out, index=False)
        rej.assign(file_id=r.file_id).to_parquet(D['interim'] / 'parsed' / f'{r.file_id}_rejects.parquet', index=False)
        new_rows.append(dict(file_id=r.file_id, source_file=r.source_file, status='ok', seconds=round(time.time() - t0, 1), **meta))
    except Exception as e:
        new_rows.append(dict(file_id=r.file_id, source_file=r.source_file, status='FAILED', error=repr(e)[:300],
                             seconds=round(time.time() - t0, 1)))
    if len(new_rows) % 10 == 0:                        # checkpoint the manifest regularly
        pd.concat([manifest, pd.DataFrame(new_rows)]).to_csv(manifest_path, index=False)
manifest = pd.concat([manifest, pd.DataFrame(new_rows)]).drop_duplicates('file_id', keep='last')
manifest.to_csv(manifest_path, index=False)
print(manifest.status.value_counts().to_dict())
display(manifest[manifest.status != 'ok'])
print('mean seconds per file:', manifest.seconds.mean().round(1), '(use this to extrapolate the run time)')
print('A1 strings seen:', manifest.a1.value_counts().to_dict() if 'a1' in manifest else 'n/a')
```

Peak memory should stay small because only one file is held at a time (a 28k-row sheet is small); the xlsx read is in read-only streaming mode. Time per file is unknown until measured; the last line prints it.

### 3.5 Per-file and per-release validation

Checks (hard, written to a failure report): (a) for each country, the sum of 8-digit rows equals the country total; (b) the sum of chapter (2-digit) rows equals the country total; (c) parent-child sums at 2->4, 4->6, 6->8; (d) orphan children (child without parent row) and childless parents; (e) duplicate country rows. Tolerance (**ASSUMPTION**): `abs(diff) <= tol_abs + tol_rel * |parent|` with `tol_abs = 1 US$` because `Country Details` values are rounded to 2 decimals and many children are summed. Revisit the tolerance after seeing the real differences.

```python
# untested - run the profiling cells first
def validate_parsed(df, tol_abs=CFG['tol_abs_usd'], tol_rel=CFG['tol_rel']):
    d = df[df.country_iso2.notna()]
    res = {}
    tot_rows = d[d.hs_level == 0]
    res['n_dup_country_rows'] = int(tot_rows.duplicated('country_iso2').sum())
    tot = tot_rows.groupby('country_iso2').value_usd.sum().rename('total')
    for lvl in (2, 8):
        s = d[d.hs_level == lvl].groupby('country_iso2').value_usd.sum().rename('sum_lvl')
        cmp_ = pd.concat([tot, s], axis=1)
        cmp_['diff'] = cmp_.sum_lvl.fillna(0) - cmp_.total
        cmp_['ok'] = cmp_['diff'].abs() <= tol_abs + tol_rel * cmp_.total.abs()
        res[f'country_vs_lvl{lvl}_fail'] = int((~cmp_.ok).sum()); res[f'country_vs_lvl{lvl}_n'] = len(cmp_)
        res[f'_detail_lvl{lvl}'] = cmp_[~cmp_.ok].reset_index().assign(level=lvl)
    for p, c in ((2, 4), (4, 6), (6, 8)):
        par = d[d.hs_level == p][['country_iso2', 'hs_code', 'value_usd']].rename(columns={'hs_code': 'parent', 'value_usd': 'parent_val'})
        ch = d[d.hs_level == c].assign(parent=lambda x: x.hs_code.str[:p]).groupby(['country_iso2', 'parent']).value_usd.agg(['sum', 'size']).reset_index()
        mg = par.merge(ch, on=['country_iso2', 'parent'], how='outer', indicator=True)
        res[f'orphan_children_{p}_{c}'] = int((mg._merge == 'right_only').sum())
        res[f'childless_parents_{p}_{c}'] = int((mg._merge == 'left_only').sum())
        both = mg[mg._merge == 'both']
        bad = (both['sum'] - both.parent_val).abs() > (tol_abs + tol_rel * both.parent_val.abs())
        res[f'parent_child_fail_{p}_{c}'] = int(bad.sum()); res[f'parent_child_n_{p}_{c}'] = len(both)
        res[f'_detail_{p}_{c}'] = both[bad].assign(level=f'{p}->{c}')
    return res

val_rows, detail = [], []
for fid in sel.file_id:
    f = D['interim'] / 'parsed' / f'{fid}.parquet'
    if not f.exists():
        continue
    df = pd.read_parquet(f)
    r = validate_parsed(df)
    detail += [v.assign(file_id=fid) for k, v in r.items() if k.startswith('_detail') and len(v)]
    val_rows.append(dict(file_id=fid, n_rows=len(df), n_orphans=int(df.orphan.sum()),
                         **{k: v for k, v in r.items() if not k.startswith('_')}))
val = pd.DataFrame(val_rows).merge(sel[['file_id', 'source_file', 'fy_label', 'cutoff_fiscal', 'part']], on='file_id')
val.to_csv(D['interim'] / 'validation' / 'validation_per_file.csv', index=False)
if detail:
    pd.concat(detail).to_parquet(D['interim'] / 'validation' / 'validation_failures.parquet')
fail_cols = [c for c in val.columns if c.endswith('_fail') or c.startswith('parent_child_fail') or c.startswith('orphan_children')]
print('files with any failure:', int((val[fail_cols].sum(axis=1) > 0).sum()), 'of', len(val))
display(val.sort_values(fail_cols, ascending=False).head(15))
```

Interpretation: for a multi-part release, per-file failures at country level are expected if a country block is cut across parts (orphan rows, totals in another part). So the same function is called again on the assembled release in 4.3, and the assembled result is the one that must pass. A failure rate that is small and concentrated on a few countries or chapters is documented; a systematic failure means the parser's assumption (layout or hierarchy) is wrong and the decision table must be revisited.

---

## 4. Cleaning

Each step lists what, why, code and check. All counts go to a data-quality (DQ) table (4.9).

```python
# untested - run the profiling cells first
DQ = []
def dq(stage, rows_in, rows_out, note=''):
    DQ.append(dict(stage=stage, rows_in=rows_in, rows_out=rows_out, removed=rows_in - rows_out, note=note))
    print(f'[DQ] {stage}: {rows_in:,} -> {rows_out:,} ({rows_in - rows_out:,} removed) {note}')
```

### 4.1 Drop non-data rows

What: the parser already skipped empty rows, headers and `Total`. Remaining step: remove rows whose value is missing (non-numeric cell) and rows with an invalid level. Why: a missing value cannot be used in any sum; deleting it is logged, not silent. Missing is not zero (see 4.3).

```python
# untested - run the profiling cells first
def load_parsed(file_ids):
    return pd.concat([pd.read_parquet(D['interim'] / 'parsed' / f'{f}.parquet') for f in file_ids], ignore_index=True)

rej_all = pd.concat([pd.read_parquet(p) for p in (D['interim'] / 'parsed').glob('*_rejects.parquet')], ignore_index=True)
print('rejected labels by reason:', rej_all.reason.value_counts().to_dict())
display(rej_all.head(15))                     # read them: they may be real data rows in an unexpected format
```

### 4.2 Choose releases (repeated releases and parts)

Rule (**ASSUMPTION**, confirm with the profiling cells): for the same FY and cutoff and the same part, the file with the **highest report id** is the latest revision and wins. Grouping by part (not only by period) protects against the case where different parts carry different ids. Parts of the chosen releases are then concatenated.

```python
# untested - run the profiling cells first
def choose_files(inv_df):
    d = inv_df[inv_df.parse_ok].copy()
    mx = d.groupby(['fy_start', 'cutoff_fiscal', 'part']).report_id.transform('max')
    chosen = d[d.report_id == mx]
    dropped = d[d.report_id != mx]
    print('files superseded by a higher report id:', len(dropped))
    return chosen, dropped

chosen, superseded = choose_files(inv)
display(superseded[['source_file', 'fy_label', 'cutoff_fiscal', 'report_id', 'part']].head(20))
# the same (fy, cutoff) must have complete parts 1..max with no gap:
pp = chosen.groupby(['fy_start', 'cutoff_fiscal']).part.agg(['min', 'max', 'nunique'])
print('periods with a gap in part numbers:', int((pp['max'] != pp['nunique']).sum()))
```

### 4.3 Assemble a release, resolve orphans, remove duplicates

What: for each (FY, cutoff) concatenate its parts in `part, row_order` order, give orphan rows the country of the preceding row (only needed if parts split country blocks), then drop exact duplicates (same fy, cutoff, country, level, code and value) and flag conflicting duplicates (same key, different value), keeping the one from the higher (release id, part). Why: sums over countries are wrong if a block is double-counted or a part is missing.

```python
# untested - run the profiling cells first
KEY = ['fy_start', 'cutoff_month', 'country_iso2', 'hs_level', 'hs_code']

def assemble_release(files_df):
    df = load_parsed(files_df.file_id).sort_values(['part', 'release_id', 'row_order']).reset_index(drop=True)
    n0 = len(df)
    # orphan rows: carry the last known country from the previous row (previous part included)
    df[['country_iso2', 'country_name']] = df[['country_iso2', 'country_name']].ffill()
    assert df.country_iso2.notna().all(), 'orphan rows at the very start of a release: the first part has no country row'
    # duplicates
    cols = KEY + ['value_usd']
    exact = df.duplicated(cols, keep='first')
    df = df[~exact]
    conflict = df.duplicated(KEY, keep=False) & (df.hs_level > 0)
    n_conf = int(conflict.sum())
    df = df.sort_values(['release_id', 'part', 'row_order']).drop_duplicates(KEY, keep='last')
    return df, dict(rows_in=n0, exact_dups=int(exact.sum()), conflicting_rows=n_conf, rows_out=len(df))

assembled, asm_log = {}, []
for (fy, co), g in chosen[chosen.file_id.isin([p.stem for p in (D['interim'] / 'parsed').glob('*.parquet')])].groupby(['fy_start', 'cutoff_fiscal']):
    df, log = assemble_release(g)
    r = validate_parsed(df)
    log.update(fy_start=fy, cutoff=co, **{k: v for k, v in r.items() if not k.startswith('_') and ('fail' in k or 'orphan' in k or 'dup' in k)})
    asm_log.append(log)
    df.to_parquet(D['interim'] / 'clean' / f'release_fy{fy}_c{co:02d}.parquet', index=False)
asm = pd.DataFrame(asm_log); asm.to_csv(D['reports'] / 'release_assembly_validation.csv', index=False)
display(asm)
```

Check: `conflicting_rows` should be 0 for a clean pipeline. If not, stop and read the decision table (overlapping parts with different values). The country-level and parent-child failure counts of the assembled release are the numbers to report in the paper's data section.

### 4.4 Negative, zero and missing policy

| Case | Policy | Why |
|---|---|---|
| Value cell missing or non-numeric | **Delete** the row, count it. | Cannot be used; not the same as zero. |
| Negative value in a leaf (8-digit) row | **Keep in totals, flag** (`neg_flag`); create `value_pos = max(value, 0)` for share, log and growth features. | In a cumulative release a negative may be a correction or returned goods; deleting it would break the sums that the validation uses. |
| Recorded zero | Keep in the long table; **drop zero rows when building product x country matrices** (no flow). | A recorded zero and an absent row both mean "no export value recorded". |
| Product absent in a valid year | In the annual panel after the product's first positive year: set value to 0 (with `observed=False`). Before the first positive year: value 0 as well, with `active=False`. | Absence in a complete annual release means no recorded export; this is a definition, not an imputation of a number. |
| A whole FY with no complete release | **Not** zero: the year is removed from the list of valid years (no column in the matrix). | A data gap must never become "zero exports". |
| Growth when the base is 0 or NaN | NaN, plus `new_product` flag; never replace by 0 or a large constant. | Avoids infinite or invented growth. |
| Forward fill of values | **Not used anywhere** for values. (Forward fill is used only for the country carried down rows in 4.3, a label, not a value.) | Would invent exports in years with no data. |

```python
# untested - run the profiling cells first
def apply_value_policy(df):
    n0 = len(df)
    df = df[df.value_usd.notna()].copy()
    dq('drop missing value', n0, len(df))
    df['neg_flag'] = df.value_usd < 0
    df['value_pos'] = df.value_usd.clip(lower=0)
    print('negative rows:', int(df.neg_flag.sum()), '| zero rows:', int((df.value_usd == 0).sum()))
    return df
```

### 4.5 Country and ISO harmonisation, aggregates

What: build a country master from the data itself: for each `country_iso2`, the distinct normalised names; flag codes with more than one name, names with more than one code, and codes that are not ISO 3166-1 alpha-2. Why: renamed or reused codes would split or merge destinations; aggregate or "unspecified" rows would be counted as countries. The check needs the list of valid ISO codes (`pycountry`); non-ISO codes are **kept and flagged**, not dropped, because they carry value.

```python
# untested - run the profiling cells first
import pycountry
ISO2 = {c.alpha_2 for c in pycountry.countries}

def build_country_master(df):
    c = df[df.hs_level == 0][['country_iso2', 'country_name', 'fy_start']].copy()
    c['name_norm'] = c.country_name.map(lambda s: re.sub(r'\s+', ' ', nfc(str(s))).strip().upper())
    m = c.groupby('country_iso2').agg(names=('name_norm', lambda s: sorted(set(s))), first_fy=('fy_start', 'min'), last_fy=('fy_start', 'max'))
    m['n_names'] = m.names.str.len()
    m['is_iso2'] = m.index.isin(ISO2)
    m['is_aggregate'] = ~m.is_iso2          # ASSUMPTION: non-ISO codes are groups/unspecified; inspect the list
    return m

# example (after concatenating the assembled releases):
# all_rel = pd.concat([pd.read_parquet(p) for p in (D['interim']/'clean').glob('release_fy*_c*.parquet')], ignore_index=True)
# cm = build_country_master(all_rel); display(cm[(cm.n_names > 1) | cm.is_aggregate])
# names with several codes:
# nm = all_rel[all_rel.hs_level == 0].assign(n=lambda x: x.country_name.str.upper().str.strip()).groupby('n').country_iso2.nunique(); display(nm[nm > 1])
```

Check: print the list of flagged codes and decide by reading; record the mapping decisions in `configs/country_map.csv` (iso2_raw, iso2_clean, is_aggregate, note). Do not guess historical mappings.

### 4.6 HS hygiene and HS-edition concordance at HS-6

Hygiene: `hs_code` is text, stripped, only digits, length equal to `hs_level`, chapter between 01 and 97 (chapter 77 is reserved in the HS; 98 and 99 are reserved for national use, so they are flagged, not removed). Zero-pad only if a code came from a numeric cell (shorter than its level), which the parser avoids by reading labels as text.

```python
# untested - run the profiling cells first
def hs_hygiene(df):
    h = df[df.hs_level > 0].copy()
    h['hs_code'] = h.hs_code.astype(str).str.strip()
    ok_len = h.hs_code.str.len() == h.hs_level
    ok_dig = h.hs_code.str.fullmatch(r'\d+')
    ch = pd.to_numeric(h.hs_code.str[:2], errors='coerce')
    h['hs_valid_chapter'] = ch.between(1, 97) & (ch != 77)
    print('bad length:', int((~ok_len).sum()), '| non-digit:', int((~ok_dig).sum()), '| odd chapter (flag only):', int((~h.hs_valid_chapter).sum()))
    assert ok_len.all() and ok_dig.all(), 'hygiene failed: inspect rows'
    return h
```

HS editions: Bangladesh tariff lines follow the World Customs Organization HS editions (2012, 2017, 2022) at the first six digits, but **which edition applies in which fiscal year is an ASSUMPTION** until tested. Test: obtain the official code list of each edition (UN Statistics Division HS correspondence tables, or the product-code files supplied with the external world data in 6.7) and, for every fiscal year, compute the share of EPB HS-6 codes (and of export value) found in each edition's list; the edition with the highest match rate is the working edition for that year. Then:

1. **Main route (recommended):** restrict HS-6 clustering and modelling to codes that exist, unchanged, in the editions spanning the analysis window ("stable codes"): a code is stable if it is in the edition list of every year it appears, and appears under the same 6-digit meaning. Without a concordance this is tested only by code presence, not by meaning; state that limit.
2. **Concordance route (if the official correspondence tables are loaded):** convert every year to one base edition (for example the newest edition in the window) using 1:1 mappings only; keep one-to-many or many-to-one codes aside as "unstable" (do not split values by guess). Provide the file as `external/hs_concordance.csv` with columns `from_edition, to_edition, hs6_from, hs6_to`.
3. **Fallback for long trends:** aggregate to HS-4, which changes less often (HS-4 headings also change between editions, so the stable-code test applies there too).

Report, for each route, the share of export value retained per year (never drop silently).

```python
# untested - run the profiling cells first
def edition_match(hs6_by_year, editions):
    """hs6_by_year: DataFrame [fy_start, hs6, value_usd]; editions: dict name -> set of hs6 strings (user-supplied lists)."""
    out = []
    for fy, g in hs6_by_year.groupby('fy_start'):
        tot = g.value_usd.sum()
        for name, codes in editions.items():
            hit = g.hs6.isin(codes)
            out.append(dict(fy_start=fy, edition=name, code_share=hit.mean(), value_share=g.value_usd[hit].sum() / tot))
    return pd.DataFrame(out).pivot(index='fy_start', columns='edition', values=['code_share', 'value_share'])

def stable_codes(hs6_by_year, min_years=1):
    """codes that appear in every analysis year of their edition block: ASSUMPTION-light proxy = present in >= min_years years"""
    n = hs6_by_year[hs6_by_year.value_usd > 0].groupby('hs6').fy_start.nunique()
    return set(n[n >= min_years].index)
```

### 4.7 Fiscal year (July-June) and the annual figure

What: a fiscal year is July to June. The cumulative releases give, for cutoff c, the value from July to the end of month c. The release with cutoff 12 (July-June) is the annual figure; no differencing is needed for the annual analysis. Releases with cutoff below 12 are **partial** and are used only for sub-annual work (not in this paper's main design). The latest FY (2026-27, four files) and any FY without a June release are partial: excluded from annual statistics and trend features, listed in the DQ report. Do not scale a partial year up.

```python
# untested - run the profiling cells first
def annual_release_table(inv_df):
    d = inv_df[inv_df.parse_ok]
    a = d[d.cutoff_fiscal == CFG['annual_cutoff_fiscal']].groupby('fy_start').agg(files=('source_file', 'count'), parts=('part', 'nunique'), rids=('report_id', 'nunique'))
    all_fy = sorted(d.fy_start.unique())
    a = a.reindex(all_fy)
    a['has_annual'] = a.files.notna()
    return a
ann_tab = annual_release_table(inv); display(ann_tab)
```

Also check: compare the Jun-cutoff release total of FY t with the last available cutoff total of the same FY (should equal or exceed earlier cutoffs). Cumulative values that fall from one cutoff to the next (revisions) are logged only if sub-annual data are used.

### 4.8 Outlier policy: flag, do not delete

What: after the annual panel exists (Section 5), flag product-year observations whose year-on-year ratio is above 50 or below 1/50 (**PROPOSED** threshold, adjust after looking at the distribution), and observations more than 5 robust standard deviations from the product's own log-growth median. Why: genuine shocks (COVID-19 period, July-August 2024 disruption) and reclassification or parsing errors look alike in the numbers; they must be separated by reading, not by an automatic cut. Keep all rows; add `outlier_flag`; the sensitivity runs of Section 6 repeat the clustering with and without flagged products.

```python
# untested - run the profiling cells first
def flag_outliers(panel, ratio=50.0, z=5.0):
    p = panel.sort_values(['hs_code', 'fy_start']).copy()
    p['prev'] = p.groupby('hs_code').value_usd.shift(1)
    p['yoy_ratio'] = np.where((p.prev > 0) & (p.value_usd > 0), p.value_usd / p.prev, np.nan)
    lg = np.log(p.yoy_ratio)
    med = lg.groupby(p.hs_code).transform('median')
    mad = (lg - med).abs().groupby(p.hs_code).transform('median') * 1.4826
    p['outlier_flag'] = (p.yoy_ratio > ratio) | (p.yoy_ratio < 1 / ratio) | (((lg - med).abs() / mad.replace(0, np.nan)) > z)
    print('flagged product-years:', int(p.outlier_flag.sum()), 'of', len(p))
    return p
```

### 4.9 Data-quality report table

```python
# untested - run the profiling cells first
def write_dq():
    t = pd.DataFrame(DQ)
    t.to_csv(D['reports'] / 'dq_report.csv', index=False)
    return t
# At the end of cleaning also store: n files parsed/failed, rejected labels, orphan rows resolved, exact duplicates removed,
# conflicting duplicates, negative rows, zero rows, non-ISO country codes, odd chapters, partial FYs, superseded files.
```

The paper's data section should quote this table (counts, not narrative).

---

## 5. Organising the data for this paper

### 5.1 Annual leaf table

Use the 8-digit rows of the annual releases as the single source of truth (parents are checked against them, not added to them).

```python
# untested - run the profiling cells first
annual_files = sorted((D['interim'] / 'clean').glob(f"release_fy*_c{CFG['annual_cutoff_fiscal']:02d}.parquet"))
frames = []
for f in annual_files:
    df = apply_value_policy(pd.read_parquet(f))
    frames.append(df)
ann = pd.concat(frames, ignore_index=True)
leaf = ann[ann.hs_level == 8][['fy_start', 'country_iso2', 'hs_code', 'description', 'value_usd', 'value_pos', 'neg_flag']].rename(columns={'hs_code': 'hs8'})
ctot = ann[ann.hs_level == 0].groupby(['fy_start', 'country_iso2']).value_usd.sum().rename('country_total').reset_index()

# reconcile the leaf sum with the country totals per FY (the validation of 3.5 at annual level)
chk = leaf.groupby(['fy_start', 'country_iso2']).value_usd.sum().rename('leaf_sum').reset_index().merge(ctot, on=['fy_start', 'country_iso2'], how='outer')
chk['rel_diff'] = (chk.leaf_sum.fillna(0) - chk.country_total.fillna(0)) / chk.country_total.replace(0, np.nan)
print('worst relative differences:'); display(chk.reindex(chk.rel_diff.abs().sort_values(ascending=False).index).head(10))
valid_years = sorted(leaf.fy_start.unique())
print('FY with an annual release parsed:', valid_years)
# Drop partial years: keep only FY that have the June cutoff (guaranteed by construction) AND passed validation (edit this list after reading the reports)
VALID_YEARS = valid_years          # EDIT after reading release_assembly_validation.csv
leaf = leaf[leaf.fy_start.isin(VALID_YEARS)]
leaf.to_parquet(D['interim'] / 'annual_leaf_hs8_country.parquet', index=False)
ctot.to_parquet(D['processed'] / 'annual_country_totals.parquet', index=False)
```

### 5.2 Annual product panels at HS-8, 6, 4 and 2

Sum over countries. The number of destinations counts only ISO-valid, non-aggregate countries with a positive value. Include destination concentration per product-year.

```python
# untested - run the profiling cells first
cm_ok = set(cm.index[cm.is_iso2]) if 'cm' in globals() else ISO2        # country master from 4.5
def make_panel(leaf_df, nd, value_col='value_pos'):
    d = leaf_df.copy(); d['hs_code'] = d.hs8.str[:nd]
    g = d.groupby(['fy_start', 'hs_code'])
    p = g[value_col].sum().rename('value_usd').reset_index()
    dd = d[(d[value_col] > 0) & d.country_iso2.isin(cm_ok)]
    pc = dd.groupby(['fy_start', 'hs_code', 'country_iso2'])[value_col].sum().rename('v').reset_index()
    pc['tot'] = pc.groupby(['fy_start', 'hs_code']).v.transform('sum')
    pc['s'] = pc.v / pc.tot
    ds = pc.groupby(['fy_start', 'hs_code']).agg(n_dest=('v', 'size'), top1_dest_share=('s', 'max'), dest_hhi=('s', lambda s: float((s ** 2).sum()))).reset_index()
    p = p.merge(ds, on=['fy_start', 'hs_code'], how='left')
    p['total_year'] = p.groupby('fy_start').value_usd.transform('sum')
    p['share'] = p.value_usd / p.total_year
    p['chapter'] = p.hs_code.str[:2]
    p['share_in_chapter'] = p.value_usd / p.groupby(['fy_start', 'chapter']).value_usd.transform('sum')
    p['hs_level'] = nd
    return p, pc

panels = {}
for nd in (8, 6, 4, 2):
    panels[nd], pc_nd = make_panel(leaf, nd)
    if nd == 6:
        pc6 = pc_nd                                 # product x country (long) for matrices and destination features
    panels[nd].to_parquet(D['processed'] / f'panel_hs{nd}.parquet', index=False)
    print(nd, panels[nd].shape)
# sanity: HS-2 total equals the national total of the year
for y in VALID_YEARS:
    a = panels[2].query('fy_start == @y').value_usd.sum(); b = leaf.query('fy_start == @y').value_pos.sum()
    assert abs(a - b) < 1e-3 * max(b, 1), f'FY{y}: chapter sum != leaf sum'
```

Note: `value_pos` (negatives clipped to zero) is used for panels; the share of clipped value is printed in the DQ table (compare the sum of `value_usd` and `value_pos` per year).

### 5.3 Product x year matrix and chapter aggregates

```python
# untested - run the profiling cells first
def wide(panel, col='value_usd', years=None):
    w = panel.pivot_table(index='hs_code', columns='fy_start', values=col, aggfunc='sum')
    years = years or VALID_YEARS
    return w.reindex(columns=years)                        # columns only for valid years; NaN = product absent that year

W6 = wide(panels[6]).fillna(0.0)                           # absence in a valid year = 0 (definition in 4.4)
W6.to_parquet(D['processed'] / 'matrix_hs6_year_value.parquet')
S6 = wide(panels[6], 'share').fillna(0.0)
chapter_year = panels[2].pivot_table(index='hs_code', columns='fy_start', values='value_usd').reindex(columns=VALID_YEARS)
chapter_year.to_parquet(D['processed'] / 'matrix_chapter_year_value.parquet')
print(W6.shape, 'products x years |', (W6 > 0).sum().to_dict())
```

### 5.4 Product x country sparse matrices (destination view)

```python
# untested - run the profiling cells first
import scipy.sparse as sp
def product_country_matrix(pc_long, year):
    d = pc_long[pc_long.fy_start == year]
    pi = pd.Categorical(d.hs_code); ci = pd.Categorical(d.country_iso2)
    M = sp.coo_matrix((d.v.values, (pi.codes, ci.codes)), shape=(len(pi.categories), len(ci.categories))).tocsr()
    return M, list(pi.categories), list(ci.categories)
M, prods, ctry = product_country_matrix(pc6, VALID_YEARS[-1])
print('product x country matrix', M.shape, 'nnz', M.nnz)
sp.save_npz(D['processed'] / f'pc6_matrix_{VALID_YEARS[-1]}.npz', M)
pd.Series(prods).to_csv(D['processed'] / f'pc6_products_{VALID_YEARS[-1]}.csv', index=False)
pd.Series(ctry).to_csv(D['processed'] / f'pc6_countries_{VALID_YEARS[-1]}.csv', index=False)
```

The dense matrix is never built (products x countries could be large; sparse CSR is enough for RAM on the free tier).

### 5.5 Minimum-history and minimum-value filters (proposed thresholds)

Definitions: `n_pos_years` = number of valid years in the feature window with positive value; `mean_value` = mean annual value over the window. **PROPOSED** thresholds (not results; fix them after printing the distribution below): at least `min_pos_years = 4` positive years out of the 5-year window, and `min_mean_value = US$10,000` per year (the second filter keeps tiny, erratic lines out of the clustering). Concentration indices (HHI) are computed on the **unfiltered** panel.

```python
# untested - run the profiling cells first
def filter_report(W, window=CFG['window_years'], min_years_list=(2, 3, 4, 5), min_value_list=(0, 1e3, 1e4, 1e5)):
    recent = W.iloc[:, -window:]
    tot = recent.sum().sum()
    rows = []
    for my in min_years_list:
        for mv in min_value_list:
            keep = ((recent > 0).sum(axis=1) >= my) & (recent.mean(axis=1) >= mv)
            rows.append(dict(min_years=my, min_value=mv, n_products=int(keep.sum()), value_share_kept=recent[keep].sum().sum() / tot))
    return pd.DataFrame(rows)
fr = filter_report(W6); display(fr)                     # choose the thresholds from this table and record them in config.yaml
```

Rule: pick the combination that keeps a high share of value and a workable number of products; always report the kept value share and count of both HS-6 and HS-8 (HS-8 is used only as a robustness analysis).

---

## 6. Feature and index construction

Notation (as in `implementation_plan.md` Step 4): `x_pt` = export value of product p in fiscal year t; `X_t` = total exports; `s_pt = x_pt / X_t`.

### 6.1 Concentration indices per year and level

Formulas: HHI = sum s_i^2; normalised HHI = (HHI - 1/N) / (1 - 1/N); entropy H = -sum s_i ln s_i; effective number of products = exp(H) (also 1/HHI); top-k shares. N is the number of products with positive value that year. Unit tests reproduce the worked example (hypothetical: shares 0.5, 0.3, 0.2 give HHI 0.38 and normalised 0.07).

```python
# untested - run the profiling cells first
def concentration(v):
    v = np.asarray(v, float); v = v[v > 0]
    n = len(v); s = v / v.sum()
    hhi = float((s ** 2).sum())
    hhi_n = (hhi - 1 / n) / (1 - 1 / n) if n > 1 else np.nan
    H = float(-(s * np.log(s)).sum())
    top = np.sort(s)[::-1]
    return dict(n_products=n, hhi=hhi, hhi_norm=hhi_n, entropy=H, eff_n=float(np.exp(H)),
                top1=top[:1].sum(), top5=top[:5].sum(), top10=top[:10].sum(), top20=top[:20].sum())

# unit test: hypothetical toy numbers
t = concentration([50, 30, 20])
assert abs(t['hhi'] - 0.38) < 1e-9 and abs(t['hhi_norm'] - 0.07) < 1e-9, t

conc = pd.concat({nd: panels[nd].groupby('fy_start').value_usd.apply(lambda v: pd.Series(concentration(v))).unstack() for nd in (2, 4, 6, 8)},
                 names=['hs_level']).reset_index()
conc.to_parquet(D['processed'] / 'concentration_by_year.parquet', index=False)
display(conc.head())
```

Use the normalised form when comparing levels, and report N next to it (different N across levels; implementation plan 6.2).

### 6.2 Growth, volatility, persistence

- YoY growth `g = x_t / x_(t-1) - 1` and log growth `ln x_t - ln x_(t-1)`, defined only when both are positive; otherwise NaN with a `new_product` or `exit` flag.
- CAGR = `(x_end / x_start)^(1/n) - 1` between the first and last positive year in the window (hypothetical check: start 100, end 144, n = 2 gives 0.20).
- Volatility: standard deviation of the log growth over the window (needs at least two growth values).
- Persistence: number of positive years; years since the first positive year.

### 6.3 Destination features

`n_dest` (count), `top1_dest_share`, and `dest_hhi` per product-year are already in the panel (5.2); in the feature table they are averaged over the window (`log1p(n_dest)` is used for modelling because the count is skewed).

### 6.4 Feature table builder (leakage-safe by construction)

`build_features(end_year)` uses only years up to `end_year`, so the same function builds both the clustering table and, for each origin year, the Random Forest rows. This is the main protection against leakage.

```python
# untested - run the profiling cells first
def _slope(y_row, x):
    m = np.isfinite(y_row)
    if m.sum() < 3:
        return np.nan
    return np.polyfit(x[m], y_row[m], 1)[0]

def build_features(end_year, panel6=None, W=None, window=None, rca_df=None):
    panel6 = panels[6] if panel6 is None else panel6
    W = W6 if W is None else W
    window = window or CFG['window_years']
    yrs_all = [y for y in W.columns if y <= end_year]
    yrs = yrs_all[-window:]
    if (yrs[-1] - yrs[0]) != window - 1:
        warnings.warn(f'window {yrs} is not {window} consecutive years (gap in valid years)')
    Wy = W[yrs]
    F = pd.DataFrame(index=W.index)
    F['mean_value'] = Wy.mean(axis=1)
    F['log_mean_value'] = np.log1p(F.mean_value)
    F['n_pos_years'] = (Wy > 0).sum(axis=1)
    tot = panel6[panel6.fy_start.isin(yrs)].groupby('fy_start').value_usd.sum()
    F['mean_share'] = (Wy / tot.reindex(yrs).values).mean(axis=1)
    F['log_mean_share'] = np.log(F.mean_share.clip(lower=1e-12))
    L = np.log(Wy.where(Wy > 0))                                  # NaN where not positive
    x = np.array(yrs, float)
    F['growth_slope'] = [_slope(r, x) for r in L.values]          # log-linear trend per year (needs >= 3 positive years)
    d = L.diff(axis=1).iloc[:, 1:]                                # log growth, defined only between positive years
    F['volatility'] = d.std(axis=1, ddof=1)
    first_pos = (W[yrs_all] > 0).idxmax(axis=1).where((W[yrs_all] > 0).any(axis=1))
    F['years_since_first'] = end_year - first_pos
    last, first = Wy.iloc[:, -1], Wy.iloc[:, 0]
    pos = Wy.where(Wy > 0)
    fy_first = pos.apply(lambda r: r.first_valid_index(), axis=1); fy_last = pos.apply(lambda r: r.last_valid_index(), axis=1)
    v_first = pos.apply(lambda r: r.dropna().iloc[0] if r.notna().any() else np.nan, axis=1)
    v_last = pos.apply(lambda r: r.dropna().iloc[-1] if r.notna().any() else np.nan, axis=1)
    n = (fy_last - fy_first).astype(float)
    F['cagr'] = np.where(n >= 1, (v_last / v_first) ** (1 / n) - 1, np.nan)
    dst = panel6[panel6.fy_start.isin(yrs)].groupby('hs_code').agg(n_dest=('n_dest', 'mean'), top1_dest_share=('top1_dest_share', 'mean'), dest_hhi=('dest_hhi', 'mean'))
    F = F.join(dst)
    F['log_n_dest'] = np.log1p(F.n_dest)
    F['chapter'] = F.index.str[:2]
    ch_tot = F.groupby('chapter').mean_value.transform('sum')
    F['share_in_chapter'] = F.mean_value / ch_tot
    if rca_df is not None:                                        # see 6.7 / 6.8
        F = F.join(rca_df.loc[rca_df.fy_start.isin(yrs)].groupby('hs_code').agg(rca_mean=('rca', 'mean'), rca_last=('rca', 'last'), rsca_mean=('rsca', 'mean')))
    F['end_year'] = end_year
    F['eligible'] = (F.n_pos_years >= CFG['min_pos_years']) & (F.mean_value >= CFG['min_mean_value_usd'])
    return F

feat_last = build_features(VALID_YEARS[-1])
print(feat_last.shape, '| eligible:', int(feat_last.eligible.sum()), '| NaN counts among eligible:'); print(feat_last[feat_last.eligible].isna().sum()[lambda s: s > 0])
```

Why these features: they follow `implementation_plan.md` Step 8.1 (log of mean value, share, growth, volatility, active years, destinations, top-market share, RCA or specialisation index). They are descriptive features of export behaviour, not claims about causes.

### 6.5 Transformations (fit properly)

- **Skewed positive variables** (`mean_value`, `n_dest`, `mean_share`): `log1p` or `log` (done above). Signed variables (`growth_slope`, `cagr`, `rsca`) are not logged.
- **Winsorising** at the 1st and 99th percentiles (documented). The bounds are **fitted on the training rows** (for clustering: the eligible products of the window; for Random Forest: the training origins only) and then applied unchanged to validation and test rows.
- **Standardisation** with `StandardScaler` fitted on the same training rows; `RobustScaler` is the sensitivity check. Random Forests need neither scaling nor winsorising; scaling is for K-Means, hierarchical clustering and PCA only.

```python
# untested - run the profiling cells first
from sklearn.preprocessing import StandardScaler, RobustScaler
import joblib

class Prep:
    """winsorise (fit quantiles) then scale; fit on train rows only, transform anything."""
    def __init__(self, cols, q=CFG['winsor'], scaler='standard'):
        self.cols, self.q = cols, q
        self.scaler = StandardScaler() if scaler == 'standard' else RobustScaler()
    def fit(self, X):
        self.lo = X[self.cols].quantile(self.q[0]); self.hi = X[self.cols].quantile(self.q[1])
        self.scaler.fit(X[self.cols].clip(self.lo, self.hi, axis=1)); return self
    def transform(self, X):
        Z = X[self.cols].clip(self.lo, self.hi, axis=1)
        return pd.DataFrame(self.scaler.transform(Z), index=X.index, columns=self.cols)
```

### 6.6 Screening: correlation, VIF, PCA preparation, feature choice

```python
# untested - run the profiling cells first
from statsmodels.stats.outliers_influence import variance_inflation_factor
CAND = ['log_mean_value', 'log_mean_share', 'growth_slope', 'volatility', 'n_pos_years', 'log_n_dest', 'top1_dest_share']   # + 'rsca_mean' or fallback index (6.7/6.8)
E = feat_last[feat_last.eligible].dropna(subset=CAND).copy()
print('eligible products with complete features:', len(E))
corr = E[CAND].corr(method='spearman'); display(corr.round(2))
def vif_table(X):
    Xc = (X - X.mean()) / X.std(ddof=0)
    return pd.Series([variance_inflation_factor(Xc.values, i) for i in range(Xc.shape[1])], index=X.columns, name='VIF')
display(vif_table(E[CAND]))
```

Screening rule (**PROPOSED** rules of thumb): within a pair with |Spearman r| above 0.9 drop one (keep the more interpretable); drop or combine a variable whose VIF exceeds 10. Note that `log_mean_value` and `log_mean_share` are almost the same quantity (the share is the value divided by the year total): keep one of them. Record the final column list in `config.yaml`. Features are kept few and interpretable (Section 9 notes the risk of cluster structure that only reflects size).

PCA preparation: standardise (6.5), fit `PCA()`, print explained variance ratios and the cumulative curve; keep the smallest number of components whose cumulative explained variance reaches a threshold in 80 to 90 percent (**PROPOSED**, from `implementation_plan.md` 8.1); inspect loadings and name the components only after reading them.

```python
# untested - run the profiling cells first
from sklearn.decomposition import PCA
FEATS = [c for c in CAND if c != 'log_mean_share']        # EDIT after reading the VIF table
prep = Prep(FEATS).fit(E)
Xs = prep.transform(E)
pca = PCA(random_state=CFG['seed']).fit(Xs)
cum = np.cumsum(pca.explained_variance_ratio_)
n_pc = int(np.searchsorted(cum, 0.85) + 1)
print('explained variance ratio:', np.round(pca.explained_variance_ratio_, 3)); print('components for 85%:', n_pc)
loadings = pd.DataFrame(pca.components_.T, index=FEATS, columns=[f'PC{i+1}' for i in range(len(FEATS))]); display(loadings.round(2))
```

### 6.7 RCA, external-data route (preferred)

Balassa RCA: `RCA_pt = (x_pt / X_t) / (W_pt / W_t)`, with `W_pt` world exports of product p and `W_t` world total exports. **These are not in the raw files and no world figure is supplied or invented here.**

**What to download (the user's action; check the source's current terms, registration and download limits first, which were not verified here):**

1. World exports by HS-6 product and calendar year for the years covering the study window, from one of: UN Comtrade (sum of all reporters' exports to the world, by HS-6), CEPII BACI (bilateral HS-6 trade; world exports of a product = sum over exporters; one file per HS edition, calendar year; the documentation states the value unit, which must be read and recorded - **ASSUMPTION** that it is thousands of US dollars, verify), or ITC TradeMap (world exports by product as an export from the web interface, limited size).
2. The matching product code list of each HS edition (BACI ships a product-codes file; UN Statistics Division publishes the correspondence tables).
3. Optional consistency check: Bangladesh's own exports in the same source versus EPB totals (these can differ, because BACI reconciles mirror reports and calendar and fiscal years differ).

Save under `external/` as `world_hs6_year.parquet` with columns `[cal_year, hs_edition, hs6, world_value_usd]` plus a `SOURCE.txt` with URL, download date and units. Convert units to US$ explicitly in code.

**Merge at HS-6 (July-June versus calendar year).** FY t (for example 2017-18, `fy_start = 2017`) covers July 2017 to June 2018, i.e. half of calendar 2017 and half of calendar 2018. Rules to implement and compare:

- R3 (proposed main): `W_p(FY) = 0.5 * W_p(cal fy_start) + 0.5 * W_p(cal fy_start + 1)` (equal weights, **ASSUMPTION** that flows are spread evenly over the calendar year).
- R1: use the calendar year of the FY start; R2: use the calendar year of the FY end.
- Sensitivity: report how many products change their `RCA >= 1` status between R1, R2 and R3. Because RCA is a ratio of shares, a common calendar mismatch affects it less than a level, but this is an assumption to test, not a result.
- Cases where the data of one calendar year uses a different HS edition than the next: map to the base edition with 1:1 concordance first (4.6) or restrict to stable codes.

```python
# untested - run the profiling cells first
def merge_world_rca(panel6, world, rule='R3', min_world_value=1e6):
    """panel6: [fy_start, hs_code(hs6), value_usd]; world: [cal_year, hs6, world_value_usd] already in US$ and in the base HS edition."""
    w = world.groupby(['cal_year', 'hs6']).world_value_usd.sum().unstack(0)       # hs6 x cal_year
    w_tot = world.groupby('cal_year').world_value_usd.sum()
    def world_for(fy):
        if rule == 'R1': return w.get(fy), w_tot.get(fy)
        if rule == 'R2': return w.get(fy + 1), w_tot.get(fy + 1)
        a, b = w.get(fy), w.get(fy + 1)
        assert a is not None and b is not None, f'world data missing for {fy} or {fy + 1}'
        return 0.5 * a.reindex(w.index).fillna(0) + 0.5 * b.reindex(w.index).fillna(0), 0.5 * (w_tot[fy] + w_tot[fy + 1])
    out = []
    for fy, g in panel6.groupby('fy_start'):
        wj, wt = world_for(fy)
        if wj is None:
            continue
        g = g.set_index('hs_code')
        tmp = pd.DataFrame({'x': g.value_usd, 'W': wj.reindex(g.index)})
        tmp['rca'] = (tmp.x / g.value_usd.sum()) / (tmp.W / wt)
        tmp.loc[(tmp.W.isna()) | (tmp.W < min_world_value), 'rca'] = np.nan      # missing world data is NaN, never 0
        tmp['rsca'] = (tmp.rca - 1) / (tmp.rca + 1)                              # bounded transform of RCA (symmetric RCA)
        tmp['fy_start'] = fy
        out.append(tmp.reset_index().rename(columns={'index': 'hs_code'}))
    res = pd.concat(out)
    print('share of HS-6 product-years without world match:', float(res.rca.isna().mean()))
    return res
# unit test with hypothetical toy numbers (implementation_plan 6.3): x=20 of 100, W=50 of 1000 -> RCA 4.0 ; x=2 of 100, W=40 of 1000 -> 0.5
assert abs((20 / 100) / (50 / 1000) - 4.0) < 1e-12 and abs((2 / 100) / (40 / 1000) - 0.5) < 1e-12
```

Notes: `X_t` is taken from the EPB panel (the sum over products, before restricting to eligible products), which makes numerator and denominator consistent in coverage with the EPB data but not with the world source; the difference between EPB's total and the world source's value for Bangladesh is reported as a diagnostic. `RSCA = (RCA - 1)/(RCA + 1)` is used as the bounded, less skewed clustering feature; also keep `RCA >= 1` (and thresholds 0.5 and 2 for robustness) as binary features and targets. Unmatched products (no world value, for example codes that changed edition) have `rca = NaN`; they are either excluded from RCA-based analysis or listed separately; never set to zero.

Optional proximity (only if the world matrix is available; not required): `phi_ij = min( P(RCA_i >= 1 | RCA_j >= 1), P(RCA_j >= 1 | RCA_i >= 1) )` from a multi-country product matrix, then density per product. The raw files cannot supply it, so it stays in "future scope" as in `implementation_plan.md`.

### 6.8 Fallback when world data cannot be obtained (EPB data only)

Label everything produced here **"specialisation index" (SI), not Balassa RCA**. Three EPB-only indices:

1. **Own-history specialisation:** `SI_hist(p,t) = s_pt / median_{base years}(s_p)`. Shows whether the product's share is above its own past norm.
2. **Within-chapter share:** `share_in_chapter` (already in 5.2): a product's value over its HS-2 chapter total. Shows internal dominance, not advantage.
3. **Relative growth index:** `RGI(p) = (1 + g_p) / (1 + g_total)` over the window, where `g_total` is growth of total exports. Shows momentum relative to the whole basket.

```python
# untested - run the profiling cells first
def fallback_indices(panel6, base_years):
    p = panel6.copy()
    base = p[p.fy_start.isin(base_years)].groupby('hs_code').share.median().rename('base_share')
    p = p.merge(base, on='hs_code', how='left')
    p['si_hist'] = p.share / p.base_share.replace(0, np.nan)
    p['rsca'] = (p.si_hist - 1) / (p.si_hist + 1)        # same bounded transform, for feature use
    p['rca'] = p.si_hist                                  # column name reused so that code downstream runs; keep the label 'SI'
    return p[['fy_start', 'hs_code', 'si_hist', 'rca', 'rsca', 'share_in_chapter']]
```

**Limits to state in the paper and in every table:** (a) no world benchmark, so the index cannot say whether Bangladesh is more specialised than competitors, and the threshold 1 has no "advantage" meaning; (b) all three indices are driven by the product's own size or trend, so they are partly collinear with the other features (check VIF); (c) the apparel chapters dominate by share, so share-based indices rank size rather than competitiveness; (d) the Random Forest target T1 (RCA activation) is not defined without world data: use T2 (growth class) as primary and call it "growth", and report that H2 (competitiveness list) is only answered descriptively.

### 6.9 Clustering preparation

1. **Feature set** (starting point, then edited by 6.6): `log_mean_value`, `growth_slope`, `volatility`, `n_pos_years`, `log_n_dest`, `top1_dest_share`, and `rsca_mean` (RCA route) or the fallback index.
2. **Skew handling:** logs for positive skewed variables (done), winsorising for the rest, then standardise (6.5).
3. **Outliers (policy):** do **not** delete large products: the largest apparel lines are real. Flag products beyond 5 standard deviations on any scaled feature (`out5`), run the main analysis with them and the sensitivity analysis without them, and report both.
4. **Choosing k for K-Means** (k = 2 to 12): elbow (inertia), silhouette, Davies-Bouldin, Calinski-Harabasz, and the gap statistic. Pick k where the criteria broadly agree and clusters are readable; do not use one index alone. Weak structure is a possible honest result (Mealy et al., cited in `research_plan.md`).

```python
# untested - run the profiling cells first
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, davies_bouldin_score, calinski_harabasz_score, adjusted_rand_score

X = Xs[FEATS].values if 'Xs' in globals() else None
assert X is not None and np.isfinite(X).all(), 'cluster matrix has NaN or inf: fix in 6.4 / 6.6'
out5 = (np.abs(X) > 5).any(axis=1); print('products beyond 5 sd on some feature:', int(out5.sum()))

def k_scan(X, ks=range(2, 13), n_init=20, seed=CFG['seed'], sil_sample=10_000):
    rows = []
    for k in ks:
        km = KMeans(n_clusters=k, n_init=n_init, random_state=seed).fit(X)
        sil = silhouette_score(X, km.labels_, sample_size=min(len(X), sil_sample), random_state=seed)
        rows.append(dict(k=k, inertia=km.inertia_, silhouette=sil, davies_bouldin=davies_bouldin_score(X, km.labels_),
                         calinski_harabasz=calinski_harabasz_score(X, km.labels_)))
    return pd.DataFrame(rows)

def gap_statistic(X, ks=range(2, 13), B=10, seed=CFG['seed']):
    rng = np.random.default_rng(seed); lo, hi = X.min(0), X.max(0)
    logW = [np.log(KMeans(k, n_init=5, random_state=seed).fit(X).inertia_) for k in ks]
    ref = np.zeros((B, len(list(ks))))
    for b in range(B):
        Xb = rng.uniform(lo, hi, size=X.shape)
        ref[b] = [np.log(KMeans(k, n_init=3, random_state=seed + b).fit(Xb).inertia_) for k in ks]
    gap = ref.mean(0) - np.array(logW); sd = ref.std(0) * np.sqrt(1 + 1 / B)
    return pd.DataFrame(dict(k=list(ks), gap=gap, gap_se=sd))      # Tibshirani rule: smallest k with gap_k >= gap_k+1 - se_k+1

scan = k_scan(X); gap = gap_statistic(X); display(scan.merge(gap, on='k'))
```

5. **Stability across seeds and bootstraps:**

```python
# untested - run the profiling cells first
def stability(X, k, n_seeds=30, n_boot=30, frac=0.8, seed=CFG['seed']):
    base = KMeans(k, n_init=50, random_state=seed).fit(X)
    aris = []
    for s in range(n_seeds):
        lab = KMeans(k, n_init=10, random_state=seed + 1 + s).fit_predict(X)
        aris.append(adjusted_rand_score(base.labels_, lab))
    rng = np.random.default_rng(seed); boots = []
    for b in range(n_boot):
        idx = rng.choice(len(X), size=int(frac * len(X)), replace=False)
        km = KMeans(k, n_init=10, random_state=seed + 100 + b).fit(X[idx])
        boots.append(adjusted_rand_score(base.labels_, km.predict(X)))
    return dict(seed_ari_median=float(np.median(aris)), seed_ari_min=float(np.min(aris)), boot_ari_median=float(np.median(boots)), boot_ari_min=float(np.min(boots)))
```

6. **Hierarchical clustering:** Ward linkage (Euclidean on the scaled features) is the primary choice because it matches the K-Means objective; average linkage is the comparison. Choose by cophenetic correlation and by agreement (adjusted Rand index) with K-Means. Cut at k suggested by 6.9-4 or at the largest jump of merge heights. Memory: pairwise distances take n(n-1)/2 doubles (about 100 MB for n = 5,000 and about 1.6 GB for n = 20,000 - arithmetic, not a measurement). If n is above about 15,000 (likely only for HS-8), cluster K-Means centroids (for example 300 of them) with Ward instead of the products.

```python
# untested - run the profiling cells first
from scipy.cluster.hierarchy import linkage, fcluster, cophenet
from scipy.spatial.distance import pdist
def hier(X, k, methods=('ward', 'average')):
    assert len(X) <= 15_000, 'too many rows for exact linkage: cluster K-Means centroids instead'
    d = pdist(X); res = {}
    for m in methods:
        Z = linkage(X, method=m, metric='euclidean' if m == 'ward' else 'euclidean')
        c, _ = cophenet(Z, d)
        res[m] = dict(Z=Z, cophenetic=float(c), labels=fcluster(Z, k, 'maxclust'))
    return res
```

### 6.10 Random Forest dataset: targets and the time-based split

Unit: product p at origin year t (HS-6 main; HS-8 robustness). Features from `build_features(t)` use only years up to t. **Targets (choose one primary, others as sensitivity; horizon h = 3 years is proposed, with 1 and 2 as sensitivity):**

- **T1 activation** (needs RCA, 6.7): `y = 1` if `RCA_{t+h} >= 1` and `RCA_t < 1`; population: products with `RCA_t < 1` (known and not NaN). Limit: with EPB data the population contains only products Bangladesh has exported before, because products never exported are absent from the raw files; this is a narrower question than "new products" in the world-data literature.
- **T2 growth class** (usable with the fallback): `g = (x_{t+h} / x_t)^(1/h) - 1` for products with `x_t > 0`; `y = 1` if g is in the top quartile of that origin's population (**PROPOSED** cut, justify or vary; a quartile keeps the prevalence near 25 percent by construction, so report it).
- **T3 retention:** `y = 1` if `RCA_{t+h} >= 1` among products with `RCA_t >= 1`.

```python
# untested - run the profiling cells first
def make_rf_rows(origin, h, W=None, rca_df=None, panel6=None):
    W = W6 if W is None else W
    F = build_features(origin, panel6=panel6, W=W, rca_df=rca_df)
    F = F[F.eligible].copy()
    assert (origin + h) in W.columns, f'FY{origin + h} not among valid years: no label for origin {origin}'
    x_t, x_th = W.loc[F.index, origin], W.loc[F.index, origin + h]
    g = np.where(x_t > 0, (x_th / x_t.where(x_t > 0)) ** (1 / h) - 1, np.nan)
    F['g_future'] = g
    F['in_pop_T2'] = x_t > 0
    thr = np.nanquantile(g[F.in_pop_T2.values], 0.75)
    F['y_T2'] = np.where(F.in_pop_T2, (g >= thr).astype(float), np.nan)
    if rca_df is not None:
        r = rca_df.pivot_table(index='hs_code', columns='fy_start', values='rca')
        r_t, r_th = r[origin].reindex(F.index), r[origin + h].reindex(F.index)
        F['in_pop_T1'] = r_t.notna() & r_th.notna() & (r_t < 1)
        F['y_T1'] = np.where(F.in_pop_T1, (r_th >= 1).astype(float), np.nan)
        F['in_pop_T3'] = r_t.notna() & r_th.notna() & (r_t >= 1)
        F['y_T3'] = np.where(F.in_pop_T3, (r_th >= 1).astype(float), np.nan)
    F['origin'] = origin; F['horizon'] = h
    return F.reset_index(names='hs_code')

def time_split(origins, h, n_valid=1, n_test=1):
    """Embargo rule (PROPOSED): a training origin o is allowed only if its label year o+h <= first year of the set it is compared with."""
    o = sorted(origins)
    test = o[-n_test:]; valid = o[-(n_test + n_valid):-n_test]
    train_for_valid = [x for x in o if x + h <= min(valid)]
    train_for_test = [x for x in o if x + h <= min(test) and x not in test]      # train+valid refit before testing
    return dict(train_for_valid=train_for_valid, valid=valid, train_for_test=train_for_test, test=test)
```

The embargo ensures that no training label depends on years at or after the first validation or test origin. With annual data and h = 3 the number of usable origins is small (the window needs five years of features and the label needs three years ahead); print `time_split` for the real set of valid years and, if the training set is only one or two origins, use h = 1 or 2 or report the limitation honestly. All scalers, winsorising bounds, cluster fits and thresholds used as RF inputs are fitted on training origins only (`Prep.fit` on train rows, `transform` on others). Cluster labels from different origins are not comparable by number (K-Means label ids are arbitrary), so as an RF feature either fit the clustering once on training rows and `predict` the later origins, or leave the cluster out of the primary feature set. Never use random folds; for tuning use folds over origins (a `TimeSeriesSplit`-style loop over `train_for_valid`).

---

## 7. Final model-ready outputs

### 7.1 Files, schemas, data dictionary

| File (under `processed/`) | Grain | Columns (dtype; unit) | Used for |
|---|---|---|---|
| `annual_country_totals.parquet` | FY x country | `fy_start` int; `country_iso2` str; `country_total` float64 US$ | totals, reconciliation |
| `panel_hs8.parquet`, `panel_hs6.parquet`, `panel_hs4.parquet`, `panel_hs2.parquet` | FY x product | `fy_start` int; `hs_code` str (len 8/6/4/2); `value_usd` float64 US$; `n_dest` float; `top1_dest_share` float (0-1); `dest_hhi` float (0-1); `total_year` US$; `share` (0-1); `chapter` str; `share_in_chapter` (0-1); `hs_level` int | descriptive analysis, HHI, RQ1-RQ2 |
| `matrix_hs6_year_value.parquet` | HS-6 x FY | float64 US$, 0 = no recorded export in a valid year | features, growth |
| `matrix_chapter_year_value.parquet` | chapter x FY | float64 US$ | chapter figures |
| `pc6_matrix_<year>.npz` + `pc6_products_<year>.csv`, `pc6_countries_<year>.csv` | HS-6 x country (sparse CSR) | float64 US$ | destination features |
| `concentration_by_year.parquet` | level x FY | `n_products`, `hhi`, `hhi_norm`, `entropy`, `eff_n`, `top1`, `top5`, `top10`, `top20` (float) | RQ2 |
| `features_hs6_end<YYYY>.parquet` | HS-6 (one file per end year) | all columns of `build_features`; `eligible` bool; `end_year` int | clustering, RF rows |
| `model_ready_cluster_hs6.parquet` | eligible HS-6 | index `hs_code`; scaled feature columns `FEATS` float64 (z-scores); raw copies suffixed `_raw`; `out5` bool; `chapter` str | K-Means, hierarchical, PCA |
| `model_ready_rf_hs6.parquet` | HS-6 x origin | `hs_code`, `origin` int, `horizon` int, features (raw units), `y_T1`/`y_T2`/`y_T3` (float 0/1/NaN), `in_pop_T*` bool, `split` str (train/valid/test) | Random Forest |
| `splits.json` | -- | origins in each split, embargo rule, horizon | reproducibility |
| `data_dictionary.csv` | one row per column | `file, column, dtype, unit, definition, formula, source, missing_policy` | paper's data section |

All value columns are US dollars **only if** the profiling shows `Value US$` in every file (decision table). Index columns have no unit. Tables built from the fallback are named with the suffix `_fallbackSI` so that they cannot be confused with RCA tables.

### 7.2 Shapes to print and sanity checks

```python
# untested - run the profiling cells first
def final_checks():
    for nd in (2, 4, 6, 8):
        p = pd.read_parquet(D['processed'] / f'panel_hs{nd}.parquet'); print(f'panel_hs{nd}', p.shape, 'years', p.fy_start.nunique(), 'products', p.hs_code.nunique())
        assert p.groupby('fy_start').share.sum().sub(1).abs().max() < 1e-9, 'shares do not sum to 1'
        assert (p.value_usd >= 0).all()
    t = {nd: pd.read_parquet(D['processed'] / f'panel_hs{nd}.parquet').groupby('fy_start').value_usd.sum() for nd in (2, 4, 6, 8)}
    for nd in (4, 6, 8):
        assert ((t[nd] - t[2]).abs() / t[2]).max() < 1e-9, f'HS-{nd} total != HS-2 total'
    mc = pd.read_parquet(D['processed'] / 'model_ready_cluster_hs6.parquet'); print('cluster matrix', mc.shape)
    assert np.isfinite(mc[FEATS].values).all(), 'NaN/inf in cluster matrix'
    assert mc.index.is_unique
    print('scaled means ~0 and sd ~1 (training scaler):', mc[FEATS].mean().abs().max().round(3), mc[FEATS].std(ddof=0).round(2).tolist())
    rf = pd.read_parquet(D['processed'] / 'model_ready_rf_hs6.parquet'); print('RF dataset', rf.shape)
    for tgt in [c for c in rf.columns if c.startswith('y_')]:
        print(tgt, rf.groupby('split')[tgt].agg(['count', 'mean']).round(3).to_dict())     # prevalence per split
    s = rf.groupby('split').origin.agg(['min', 'max']); print(s)
    assert rf[rf.split == 'train'].origin.max() + rf.horizon.iloc[0] <= rf[rf.split == 'valid'].origin.min(), 'embargo violated'
```

### 7.3 Definition of done (before clustering or training starts)

- [ ] 229 spreadsheets inventoried; every file parsed or listed as failed with a reason; the `.jpg` excluded.
- [ ] Unverified facts of 0.2 resolved by the profiling cells; decision table applied and documented.
- [ ] Assembled releases pass the sum checks (8-digit and chapter vs country total, parent-child) within the stated tolerance, or each failure is listed and explained.
- [ ] One release per (FY, cutoff); duplicates removed; conflicts zero or explained.
- [ ] Annual FYs identified; partial FYs excluded and listed; year gaps are columns that do not exist, not zeros.
- [ ] Negative, zero, missing policy applied; counts in `dq_report.csv`.
- [ ] Country master built; aggregates flagged; HS hygiene assert passed; HS-edition match table and the chosen concordance or stable-code route documented with the value share retained.
- [ ] Panels at HS-2/4/6/8 reconcile (HS-2 total = leaf total).
- [ ] Filter thresholds fixed from the printed table; kept count and value share reported.
- [ ] World data obtained with source, date and units (RCA route) or fallback chosen and labelled everywhere.
- [ ] Index unit tests pass (HHI 0.38 and 0.07, RCA 4.0 and 0.5, CAGR 0.20 on the toy numbers).
- [ ] Cluster matrix: no NaN or inf, features screened (correlation, VIF), scaler and winsor bounds saved (`joblib`).
- [ ] RF dataset: target and horizon fixed, time-based split with embargo printed, prevalence per split printed, no feature from after the origin.
- [ ] `config.yaml`, `requirements_lock.txt`, `raw_manifest.csv` with hashes and `data_dictionary.csv` saved.

---

## 8. Colab runbook

### 8.1 Ordered notebooks and cells

Times and memory are **expectations to be replaced by measurements** (the parse cell prints seconds per file); nothing below was measured.

| Notebook | Content (sections) | Expected RAM | Expected time | Failure handling |
|---|---|---|---|---|
| NB00_setup_inventory | 1, 2.1-2.2 | low (under 1 GB) | minutes (copy of 421 MB dominates) | If Drive copy is slow, retry; the copy skips existing files. Unparsed names: extend `MONTH_MAP`. |
| NB01_profile | 2.3-2.4 | low | minutes | Decide with the table; if layout of `.xls` differs, write the second parser before NB02. |
| NB02_parse | 3.3-3.5 | one sheet at a time, small | per-file seconds x 229 (unknown); do annual releases first (`parse_scope='annual_first'`) | Resumable: manifest + one Parquet per file; failed files listed with the exception text; rerun only those. |
| NB03_clean | 4 | moderate (annual releases only, a few hundred thousand to a few million rows is the order of magnitude, not measured) | minutes | Read `release_assembly_validation.csv`; stop if conflicts or systematic sum failures appear. |
| NB04_panels | 5 | moderate | minutes | Assertions on totals stop the notebook; fix upstream, do not patch here. |
| NB05_external_rca (optional) | 6.7 | moderate (world HS-6 table) | depends on the download | If world data is missing, run the fallback 6.8 and label outputs. |
| NB06_features_indices | 6.1-6.6 | moderate | minutes (the per-product loops in `build_features` run in seconds to minutes for a few thousand products; unmeasured) | `warnings` on non-consecutive windows must be read. |
| NB07_cluster_prep | 6.9, 7 | small to moderate; hierarchical linkage grows with n squared | minutes; gap statistic is the slowest (reduce B or use a sample) | If n above 15,000 use centroid clustering; if RAM crashes, restart and reload from Parquet. |
| NB08_rf_dataset | 6.10, 7 | moderate | minutes | Check the printed origins; reduce h if the training set is too small. |

If the session disconnects: reopen, re-run the setup cell and the function-definition cells, then re-run only the failed notebook; every notebook starts with `if output.exists(): skip`.

### 8.2 Reproducibility record

```python
# untested - run the profiling cells first
import yaml
def sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(chunk), b''):
            h.update(b)
    return h.hexdigest()

man = inv_all.copy()
man['sha256'] = [sha256(p) if isinstance(p, str) else None for p in man.get('path', pd.Series([None] * len(man)))]
man[['source_file', 'ext', 'size_mb', 'sha256']].to_csv(D['configs'] / 'raw_manifest.csv', index=False)
data_hash = hashlib.sha256(''.join(man.sha256.dropna().sort_values()).encode()).hexdigest()
cfg_out = dict(CFG, data_hash=data_hash, n_files=int(len(man)), valid_years=[int(y) for y in VALID_YEARS],
               features=FEATS, hs_edition_route='TO FILL (stable codes / concordance)', world_data=dict(source='TO FILL', downloaded='TO FILL', units='TO FILL', fy_rule='R3'),
               filters=dict(min_pos_years=CFG['min_pos_years'], min_mean_value_usd=CFG['min_mean_value_usd']),
               versions={m.__name__: m.__version__ for m in [pd, np, sklearn, scipy]}, python=platform.python_version(),
               created=pd.Timestamp.now().isoformat())
with open(D['configs'] / 'config.yaml', 'w', encoding='utf-8') as f:
    yaml.safe_dump(cfg_out, f, allow_unicode=True, sort_keys=False)
print('data hash:', data_hash)
```

`config.yaml` fields: seed; annual cutoff; parse scope; validation tolerances; window and minimum-history thresholds; minimum value; horizon `h`; winsor quantiles; feature list; valid years; HS-edition route; world-data source, download date, units and FY rule (R1/R2/R3); library versions; Python version; data hash; creation time. Save the figure and table files of each run with the config hash in the name.

---

## 9. Risks and assumptions

| Assumption / risk | How to test | Fallback |
|---|---|---|
| Parts `_01`..`_06` are row splits of one release (possibly because of the 65,536-row `.xls` limit) | 2.3 parts cell: country overlap, orphan rows at the start of parts | If parts are separate revisions, use the latest-id rule; if disjoint by country, concatenate. |
| Highest report id is the latest revision | Compare totals of two ids for one period | Keep both and report the difference; use the one with passing validation. |
| Older `.xls` has the same `Country Details` A:B layout | `profile_workbook` on an `.xls` | Write a second parser with identical output schema. |
| Hierarchy is exactly code length 2/4/6/8 and children sum to parents | Section 3.5 validation | Use only 8-digit leaves and recompute parents by prefix (already the main method in 5.2). |
| Rounding tolerance of US$ 1 is adequate | Distribution of the differences in `validation_failures.parquet` | Adjust tolerance with evidence; do not widen blindly. |
| Cutoff 12 (June) release equals the full fiscal year | Compare with the last cutoff of the same FY; read the period string | Mark FY partial and exclude. |
| FY2022-23 (5 files) and FY2010-11 / 2013-14 (1 file) lack a June release | `fy_flags` table | Exclude from annual analysis; shorter series; state in limitations. |
| All values are US$ | A1 string per file; manifest `a1` column | Exclude or convert files with other units; never mix. |
| Country rows may contain aggregates or reused codes | 4.5 country master | Flag, exclude from destination counts, keep in totals. |
| HS edition used per FY is unknown; HS-6 codes change between editions | `edition_match` table with official code lists | Stable-code route; concordance 1:1 only; HS-4 for long trends; report retained value share. |
| World data unavailable or differently classified | Obtain and check unit, edition, coverage of products | Fallback SI (6.8), clearly labelled; T2 target; H2 answered descriptively. |
| Calendar-versus-fiscal year mismatch in RCA | Compare R1, R2, R3; count status changes of `RCA >= 1` | Report the sensitivity; use R3 as main. |
| BACI or Comtrade value units and mirror-data differences | Read documentation; compare world total and Bangladesh's own export value with EPB | Convert units explicitly; report the ratio as a diagnostic. |
| Proposed thresholds (4 of 5 years, US$ 10,000, h = 3, top quartile, VIF 10, r 0.9, 85 percent variance) are arbitrary | Print distributions; run sensitivity | Change with justification; record in `config.yaml`. |
| Few annual points per product (short series) | Count valid years; check `n_pos_years` | Shorter window, h = 1 or 2, fewer lags; report limited power. |
| Clusters may only reflect size (log value and share dominate) | Check silhouette and the PCA loadings; run without size features | Cluster on behaviour features only; report weak structure honestly. |
| Negative values or revisions distort shares | Count `neg_flag`; compare `value_usd` and `value_pos` totals | Keep flagged; sensitivity without those rows. |
| Products never exported do not exist in EPB, so T1 is narrower than in world-data papers | Count the population of T1 | State the limit; add world-code-list products only if the world data exist (then RCA = 0 cases). |
| Colab disk and RAM limits, session recycling | `df -h`, `psutil` memory prints | Process file-by-file; Parquet checkpoints; restart and resume. |
| Code is untested | Run profiling and assertion cells first; fix errors file by file | Do not report any figure from this pipeline until the checks in 7.3 pass. |
