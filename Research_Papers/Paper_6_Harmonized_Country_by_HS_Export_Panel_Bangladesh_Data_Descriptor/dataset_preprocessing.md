# Dataset Preprocessing Plan (Google Colab): From Raw EPB Files to a Release-Ready Harmonised Panel

Paper 6: *A Harmonized Country-by-Product Panel of Bangladesh's Merchandise Exports (HS-2 to HS-8, FY2010-11 to FY2025-26): Construction, Validation and Reuse* (data descriptor).

Companion documents: `implementation_plan.md` and `research_plan.md` (this folder) and `C:\Resreach\IMPLEMENTATION_PLAN.md` (collection-level plan). This file is consistent with them; where it adds a decision it says so.

## Reading conventions

- **VERIFIED** = observed in the file names or in the ONE inspected workbook (2017-18 Jul-Oct, `r167_01`, .xlsx). Everything else is an **ASSUMPTION** and is labelled as such.
- Every code block is **untested - run the profiling cells first**. The code could not be executed where this plan was written (no Python on the author's PC). Each block contains `assert` and `print` statements so that a wrong assumption fails loudly instead of silently producing a bad table.
- No result is claimed. Worked examples are **HYPOTHETICAL**. No expected counts or shares are stated; the code prints the real ones.
- Verified facts used throughout: 230 files in `data\raw` (131 .xls, 98 .xlsx, 1 .jpg), about 421 MB; file name pattern `<FY short>_<FY long>[-](<period>)_r<report id>_<NN part>_Country_Wise_Export_Goods[...]`; Bengali month names with spelling variants (জানুয়ারী/জানুয়ারি, ফ্রেবুয়ারি/ফেব্রুয়ারি, stray `্`, trailing `-`, a few English such as `July-April`); files per FY (names only): 2010-11:1; 2011-12:12; 2012-13:12; 2013-14:1; 2014-15:12; 2015-16:72 (12 periods x 6 parts); 2016-17:12; 2017-18:12; 2018-19:13; 2019-20:12; 2020-21:12; 2021-22:12; 2022-23:5; 2023-24:12; 2024-25:12; 2025-26:13; 2026-27:4; .xls up to FY2018-19, .xlsx after. In the one inspected .xlsx: sheets `Country Details`, `Country Summary`, `2 Digit`, `4 Digit`, `6 Digit`, `8 Digit`; `Country Details` has 28,658 rows in columns A:B, `A1='Value US$'`, `B3` holds a pivot-artefact header string (e.g. `AE:UNITED ARAB EMIRATES`), from row 4 a label in A and US$ value in B (country total row, then HS-2, HS-4, HS-6, HS-8 rows, then the next country), last row `Total`. Label format `CODE: description` with inconsistent spacing after the colon. `8 Digit` sheet holds unrounded floats; `Country Details` holds values rounded to cents. `Country Summary` (183 rows) looked misaligned in that file.
- NOT verified (all ASSUMPTION): older .xls layout; meaning of r-numbers and parts `_01.._06`; repeated periods; aggregate or non-country entries; country-code changes over time; HS edition per year; monthly figures; quantity; US$ basis (FOB or other) in all years.

---

## 0. Purpose, inputs, outputs, flow

### 0.1 Purpose
Turn 229 raw EPB spreadsheets (plus one excluded screenshot) into a validated, documented, versioned, packaged dataset, plus optional modelling views, so that a data descriptor can be written in which every number is produced by code. There is **no model training** here. The end state is a folder `release/` that can be deposited in a repository, together with `validation/` reports that feed the Technical Validation section.

### 0.2 Inputs
| Input | Where | Notes |
|---|---|---|
| Raw EPB workbooks | `raw/` (Drive, outside Git) | 131 .xls + 98 .xlsx; the .jpg is inventoried and excluded |
| Configuration | `configs/config.yaml`, `configs/month_map.csv`, `configs/country_overrides.csv`, `configs/hs_edition_by_fy.csv` | tolerances, mappings, decisions |
| External reference (Step 4, optional for v1.0) | WCO or UNSD HS correlation tables; ISO 3166 (via `pycountry`); optional UN Comtrade or BACI extract | downloaded by the author; check each licence |

### 0.3 Outputs
| Output | Folder | Purpose |
|---|---|---|
| `file_inventory.csv`, `coverage_matrix.csv`, `anomalies.csv`, layout signatures | `interim/` | RQ1 coverage |
| per-file Parquet (long table) and parse log | `interim/parsed/` | provenance |
| `fact_export` (partitioned Parquet), `fact_country_total`, `dim_country`, `dim_hs`, `dim_period`, `revisions`, `aggregate_rows`, `hs_concordance`, `rejects` | `harmonised/` | the panel |
| `validation_summary.csv`, failure samples, figures | `validation/` | Technical Validation |
| Parquet and CSV files, `README.md`, `LICENSE_DATA` placeholder, `metadata.json`, `datapackage.json`, `CHECKSUMS.txt`, `DATA_CARD.md` | `release/` | deposit |
| optional `view_*` tables | `release/views/` | modelling-ready users |

### 0.4 Flow
```
 raw/ (230 items)                        configs/ (maps, tolerances)
   |  Step 1  permission gate (GO/NO-GO), Colab setup
   v
 [Step 2 inventory] --> file_inventory, coverage_matrix, anomalies, layout signatures
   |  profile ONE .xls + ONE .xlsx -> decision table
   v
 [Step 3 parse, file by file]  Country Details -> long table (per-file Parquet)
   |      + 8 Digit cross-check, per-file checks, rejects log     INTERIM
   v
 [Step 4 clean + harmonise]  non-data rows out, releases/parts resolved,
   |      flags (negative, revised, outlier), countries -> ISO2/ISO3,
   |      HS hygiene, HS-6 chains, fiscal-year fields                HARMONISED PANEL
   v
 [Step 5 schema + dictionary + derived tables (annual, de-cumulated)]
   v
 [Step 6 validation suite]  hierarchy, totals, summary sheet, cross-release,
   |      YoY, optional mirror      --> validation/ reports, figures
   v
 [Step 7 descriptive statistics] --> tables/figures for the paper
   v
 [Step 8 packaging]  README, metadata, checksums, data card, deposit    RELEASE PACKAGE
   v
 [Step 9 optional modelling views]
```
If a validation check fails in a way that reveals a parsing error, go back to Step 3; failures that reflect the source are documented, not repaired.

---

## 1. Permission/licence gate and Colab setup

### 1.1 Step 0 gate (do this before anything is released; it does not block local processing)
The redistribution rights of the EPB data are **UNCONFIRMED**: no EPB terms of use were found and a data.gov.bd listing shows licence "not specified". Processing for analysis is one thing; public release is another.

1. Write to EPB: may the country-wise export files be redistributed in full, as derived/aggregated data, or not at all; under which licence; with what attribution text. Keep the reply (PDF) in the project, not in the data repository unless allowed.
2. Check repository visibility **now**: the raw files (about 421 MB) are already committed to the author's GitHub repository (visibility unchecked). Run `gh repo view Mosaidur/research_work --json visibility,licenseInfo` in a local terminal. If public and there is no permission, make it private or remove the files (history rewrite needed; seek advice; clones cannot be recalled). Add `data/raw/` to `.gitignore`.
3. Colab consideration (judgement, not a rule): uploading to a private Google Drive for processing is a copy on a third-party service. If the author is uncomfortable pending the EPB reply, run Steps 1 to 3 on a small sample (one .xls, one .xlsx, one FY2015-16 period) and upload the rest after the reply.
4. Fallbacks (match `implementation_plan.md` Step 10):

| EPB reply | Release content | Pipeline impact |
|---|---|---|
| Full redistribution | everything in 0.3 | none |
| Derived/aggregated only | e.g. HS-6 annual by country, or HS-4 | add a `release_scope` switch in Step 8 that filters `fact_export` by `hs_level` and `cutoff_month` before writing |
| Attribution/non-commercial only | check repository and journal compatibility | licence text in README and metadata |
| Refused / no reply | code + schema + download-and-parse pipeline, no data | `release/` contains only `code/`, `configs/`, dictionary, validation reports computed on the full data (check that publishing aggregate validation statistics is acceptable) |

Record the decision in `configs/config.yaml` key `release.scope` and in the paper.

### 1.2 Drive layout
```
MyDrive/epb_panel/
  raw/          # uploaded EPB files (NOT via Git)
  interim/      # inventory csvs, parsed/ (per-file Parquet), logs
  harmonised/   # fact_export/fy=.../cutoff=.../*.parquet, dim_*.parquet
  validation/   # reports, samples, figures
  release/      # final package
  code/         # .py modules exported from notebooks, tests/
  configs/      # config.yaml, mapping csv files
```
Upload route (not via Git): zip the folder locally (`Compress-Archive`), upload the zip to Drive in the browser (or use the Drive desktop app), unzip in Colab with `!unzip -q` into `raw/`. Keep the zip's SHA-256 (compute locally with `Get-FileHash`), then verify after unzip using the inventory hashes.

Performance note: Drive is a network mount and is slow for many small reads. Work on the Colab local disk (`/content/epb_work`, ephemeral) and sync to Drive at the end of each stage.

### 1.3 Setup cell (untested - run the profiling cells first)
```python
# ---- Cell 1.3: mount, layout, packages, seeds ----
# Colab magics (run as separate lines in a notebook):
# !pip install -q xlrd openpyxl pyarrow pandera pycountry pyyaml matplotlib
# !pip install -q frictionless        # optional (Step 8)
import os, sys, random, json, hashlib, subprocess, shutil, platform, time
from pathlib import Path
import numpy as np, pandas as pd, yaml

from google.colab import drive
drive.mount('/content/drive')

DRIVE = Path('/content/drive/MyDrive/epb_panel')
WORK  = Path('/content/epb_work')
SUBDIRS = ['raw', 'interim', 'harmonised', 'validation', 'release', 'code', 'configs']
for base in (DRIVE, WORK):
    for d in SUBDIRS:
        (base / d).mkdir(parents=True, exist_ok=True)

SEED = 20260101                       # fixed seed (used only for sampling in profiling/QA)
random.seed(SEED); np.random.seed(SEED)
os.environ['PYTHONHASHSEED'] = str(SEED)

def sync(src: Path, dst: Path):
    """rsync a folder (checkpoint). Direction explicit; never delete at destination."""
    subprocess.run(['rsync', '-a', f'{src}/', f'{dst}/'], check=True)

# copy raw to local disk once (about 421 MB)
if not any((WORK / 'raw').iterdir()):
    sync(DRIVE / 'raw', WORK / 'raw')
print('raw items on local disk:', len(list((WORK / 'raw').iterdir())))

CFG = {
    'paths': {k: str(WORK / k) for k in SUBDIRS},
    'fiscal': {'start_month': 7},                     # July-June (consistent with July-start file names)
    'parse': {'sheet_details': 'country details',     # matched case-insensitively
              'sheet_8digit': '8 digit', 'sheet_summary': 'country summary',
              'label_col': 0, 'value_col': 1,          # ASSUMPTION from one .xlsx; confirm for .xls in profiling
              'read_8digit': True},
    'tolerance': {'abs_per_value': 0.005,              # values rounded to cents -> max error 0.005 each
                  'rel_hier': 1e-3,                    # ASSUMPTION; tune after profiling
                  'eight_digit_match': 0.0051},
    'outlier': {'min_base_usd': 1e5, 'log_ratio_q': 0.995, 'max_ratio': 10},   # ASSUMPTIONS
    'release': {'scope': 'full', 'version': '1.0.0'}, # scope in {full, derived, code_only}
    'seed': SEED,
}
(WORK / 'configs' / 'config.yaml').write_text(yaml.safe_dump(CFG, sort_keys=False), encoding='utf-8')

print(sys.version); print(platform.platform())
for m in ['pandas', 'numpy', 'pyarrow', 'openpyxl', 'xlrd', 'pandera', 'pycountry']:
    mod = __import__(m); print(m, getattr(mod, '__version__', '?'))
```
Packages: `xlrd` (2.x reads only .xls), `openpyxl` (.xlsx), `pyarrow` (Parquet), `pandas`, `numpy`, `pandera` or `great_expectations` (schema tests; pandera is lighter), `frictionless` (optional, data package validation), `matplotlib` (figures), `pycountry` (ISO tables), `pyyaml`.

Pinning: after the first fully successful run, export exact versions (`!pip freeze > configs/requirements.lock.txt`) and pin them in the notebook header (`pip install pandas==<x> ...`, values taken from that freeze, not guessed). Colab's default image changes over time, so the lock file is the reproducibility record (Step 8).

Checkpointing rules used throughout: (a) every stage writes its outputs to local disk, then `sync(WORK/stage, DRIVE/stage)`; (b) every per-file step skips files whose output already exists and whose recorded input SHA-256 matches; (c) logs are append-only JSON lines so a crashed session loses at most one file of work; (d) one notebook per stage, each beginning with the setup cell and a restore step (`sync(DRIVE/..., WORK/...)`).

---

## 2. File inventory

### 2.1 Goals
List every file, hash it, sniff its real format, parse FY/period/report-id/part from the name, map Bengali and English month names to a fiscal cutoff month, build the coverage matrix, and flag the known oddities (FY2013-14: 1 file; FY2022-23: 5 files; FY2015-16: 72 files; FY2018-19 and FY2025-26: 13 files; FY2026-27 partial). Unmatched names go to `anomalies.csv`, never silently dropped.

### 2.2 Month map and filename parser (untested - run the profiling cells first)
Unicode points: Bengali `য়` can be stored as U+09DF or as U+09AF U+09BC; NFC turns the first into the second (U+09DF is a composition exclusion), so the same NFC function is applied to both the map keys and the file-name period. Zero-width characters (U+200B/C/D, U+FEFF) are removed from both sides. A stray trailing virama `্` (U+09CD) and trailing `-` are stripped before lookup. Unknown labels are **not** guessed: they fail the build and are listed.

```python
# ---- Cell 2.2: month map + filename parser ----
import re, unicodedata

ZW = dict.fromkeys(map(ord, '\u200b\u200c\u200d\ufeff'), None)
def norm(s) -> str:
    s = unicodedata.normalize('NFC', str(s)).translate(ZW)
    return re.sub(r'\s+', ' ', s).strip()

# calendar month number (1..12); variants listed explicitly. Review the printed 'unmapped' list.
MONTH_VARIANTS = {
 1: ['জানুয়ারী', 'জানুয়ারি', 'জানুয়ারী্', 'january', 'jan'],
 2: ['ফেব্রুয়ারি', 'ফেব্রুয়ারী', 'ফ্রেবুয়ারি', 'ফ্রেবুয়ারী', 'ফেব্রুয়ারী্', 'february', 'feb'],
 3: ['মার্চ', 'march', 'mar'],
 4: ['এপ্রিল', 'এপ্রিল্', 'april', 'apr'],
 5: ['মে', 'may'],
 6: ['জুন', 'june', 'jun'],
 7: ['জুলাই', 'july', 'jul'],
 8: ['আগস্ট', 'আগষ্ট', 'august', 'aug'],
 9: ['সেপ্টেম্বর', 'সেপ্টেম্বার', 'সেপ্টেম্বর্', 'september', 'sep', 'sept'],
 10: ['অক্টোবর', 'অক্টোবার', 'october', 'oct'],
 11: ['নভেম্বর', 'নভেম্বার', 'november', 'nov'],
 12: ['ডিসেম্বর', 'ডিসেম্বার', 'december', 'dec'],
}
MONTH_MAP = {norm(v).lower(): m for m, vs in MONTH_VARIANTS.items() for v in vs}
pd.DataFrame([(k, v) for k, v in MONTH_MAP.items()], columns=['label_norm', 'calendar_month']) \
  .to_csv(WORK / 'configs' / 'month_map.csv', index=False, encoding='utf-8')

def fiscal_index(cal_month: int, start=7) -> int:
    """Calendar month -> position in the fiscal year (July=1 ... June=12)."""
    return (cal_month - start) % 12 + 1

def month_lookup(tok: str):
    t = norm(tok).lower().strip('-').strip()
    t = t.rstrip('\u09cd')                         # stray virama
    return MONTH_MAP.get(t)

FN_RE = re.compile(
    r'^(?P<fy>\d{4}-\d{2})_(?P<fy_long>\d{4}-\d{4})-?\((?P<period>[^)]*)\)'
    r'_r(?P<rid>\d+)(?:_(?P<part>\d{1,2}))?_Country_Wise_Export_Goods(?P<rest>.*)\.(?P<ext>xlsx?|XLSX?)$')

def parse_period(period_raw: str):
    p = norm(period_raw)
    toks = [t for t in re.split(r'\s*[-\u2013\u2014]\s*|\s+to\s+', p, flags=re.I) if t.strip()]
    ms = [month_lookup(t) for t in toks]
    if not toks or any(m is None for m in ms):
        return dict(start_cal=None, end_cal=None, cutoff_month=None, period_status='unmapped', tokens=toks)
    start_cal, end_cal = ms[0], ms[-1]
    status = 'ok'
    if len(ms) == 1:
        status = 'single_token'                      # 'July' only (cutoff 1) or ambiguous trailing '-'
    if start_cal != CFG['fiscal']['start_month']:
        status = 'non_july_start'
    return dict(start_cal=start_cal, end_cal=end_cal,
                cutoff_month=fiscal_index(end_cal), period_status=status, tokens=toks)

def sha256(path: Path, chunk=1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(chunk), b''):
            h.update(b)
    return h.hexdigest()

def sniff(path: Path) -> str:
    with open(path, 'rb') as f:
        head = f.read(8)
    if head[:4] == b'\xd0\xcf\x11\xe0': return 'ole2_xls'
    if head[:2] == b'PK':               return 'zip_xlsx'
    if head[:3] == b'\xff\xd8\xff':     return 'jpeg'
    if head[:5].lower() in (b'<html', b'<!doc', b'<?xml'): return 'html_or_xml'
    return 'unknown'

def build_inventory(raw_dir: Path) -> pd.DataFrame:
    rows = []
    for p in sorted(raw_dir.iterdir()):
        if not p.is_file():
            continue
        r = dict(file_name=norm(p.name), path=str(p), size_bytes=p.stat().st_size,
                 ext=p.suffix.lower(), sniffed=sniff(p), sha256=sha256(p),
                 mtime=pd.Timestamp(p.stat().st_mtime, unit='s'))   # unreliable after Drive upload; informational
        m = FN_RE.match(p.name) or FN_RE.match(norm(p.name))
        if m:
            d = m.groupdict()
            per = parse_period(d['period'])
            r.update(fy=d['fy'], fy_long=d['fy_long'], period_raw=d['period'], rid=int(d['rid']),
                     part=int(d['part']) if d['part'] else None, name_rest=d['rest'],
                     cutoff_month=per['cutoff_month'], period_status=per['period_status'],
                     name_status='ok')
        else:
            r.update(name_status='no_match')
        r['status'] = ('excluded_not_data' if r['ext'] in ('.jpg', '.jpeg', '.png') else
                       'to_parse' if m else 'anomaly_name')
        rows.append(r)
    inv = pd.DataFrame(rows)
    inv['fy_start_year'] = inv['fy'].str[:4].astype('Int64')
    return inv

inv = build_inventory(WORK / 'raw')
print(inv.status.value_counts(dropna=False))
print('format vs sniffed:'); print(pd.crosstab(inv.ext, inv.sniffed))
assert (inv.status == 'excluded_not_data').sum() >= 1, 'expected the .jpg screenshot'
unm = inv[(inv.name_status == 'ok') & (inv.period_status.isin(['unmapped']))]
print('UNMAPPED PERIOD LABELS (add to MONTH_VARIANTS, then rerun):'); print(unm[['file_name', 'period_raw']])
assert len(unm) == 0, 'fix month map before continuing'
print(inv[inv.period_status.isin(['single_token', 'non_july_start'])][['file_name', 'period_raw', 'period_status']])
inv.to_csv(WORK / 'interim' / 'file_inventory.csv', index=False, encoding='utf-8-sig')
```

### 2.3 Coverage matrix and anomalies
```python
# ---- Cell 2.3: coverage matrix, anomalies, heatmap ----
import matplotlib.pyplot as plt
ok = inv[inv.status == 'to_parse'].copy()
cov = ok.pivot_table(index='fy', columns='cutoff_month', values='file_name', aggfunc='count', fill_value=0)
cov = cov.reindex(columns=range(1, 13), fill_value=0)
cov['n_files'] = cov.sum(axis=1)
print(cov); cov.to_csv(WORK / 'interim' / 'coverage_matrix.csv')
assert cov['n_files'].sum() == len(ok)

# FY-level facts for the anomaly table (compare with the file-name counts quoted at the top of this document)
g = ok.groupby('fy').agg(n_files=('file_name', 'size'), n_periods=('cutoff_month', 'nunique'),
                         n_rids=('rid', 'nunique'), n_parts=('part', 'nunique'),
                         n_xls=('ext', lambda s: (s == '.xls').sum()), n_xlsx=('ext', lambda s: (s == '.xlsx').sum()))
g['flag_fewer_than_12_periods'] = g.n_periods < 12
g['flag_multi_file_per_period'] = g.n_files > g.n_periods
per = ok.groupby(['fy', 'cutoff_month']).agg(n_files=('file_name', 'size'), rids=('rid', lambda s: sorted(set(s))),
                                             parts=('part', lambda s: sorted(set(s.dropna().astype(int)))))
anom = pd.concat([
    inv[inv.status != 'to_parse'].assign(anomaly='not_parsed'),
    per[per.n_files > 1].reset_index().assign(anomaly='several_files_for_one_period'),
    g[g.flag_fewer_than_12_periods].reset_index().assign(anomaly='fewer_than_12_periods'),
    inv[(inv.ext == '.xls') & (inv.sniffed != 'ole2_xls') | (inv.ext == '.xlsx') & (inv.sniffed != 'zip_xlsx')]
       .assign(anomaly='extension_does_not_match_content'),
], ignore_index=True, sort=False)
anom.to_csv(WORK / 'interim' / 'anomalies.csv', index=False, encoding='utf-8-sig')
print(g)

fig, ax = plt.subplots(figsize=(9, 6))
im = ax.imshow(cov[list(range(1, 13))].values, aspect='auto', cmap='Blues')
ax.set_xticks(range(12)); ax.set_xticklabels(['Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'])
ax.set_yticks(range(len(cov))); ax.set_yticklabels(cov.index)
ax.set_xlabel('Cumulative period end (July-start)'); ax.set_ylabel('Fiscal year')
fig.colorbar(im, label='files'); fig.tight_layout()
fig.savefig(WORK / 'validation' / 'fig_coverage_heatmap.png', dpi=200)
```
What to look at: FY2013-14 and FY2010-11 (one file each: which period does it cover? a full-year file or a single early period?), FY2022-23 (five files: which seven periods are absent from the folder? absent from the folder is not the same as unpublished), FY2015-16 (12 periods x 6 files: parts or revisions?), FY2018-19 and FY2025-26 (13 files: one extra, a duplicate/revision/odd label?), FY2026-27 (partial year, provisional). The `.jpg` is kept in the inventory with status `excluded_not_data`.

### 2.4 Profiling cell: open ONE .xls and ONE .xlsx
Run this before writing any parser logic. It prints sheet names, dimensions and the first rows of the target sheet for the first .xls and first .xlsx in the inventory, and builds layout signatures for all .xls files cheaply (xlrd `on_demand`).
```python
# ---- Cell 2.4: profile one .xls and one .xlsx, then layout signatures ----
import xlrd, openpyxl

def profile_xls(path, n_head=12, ncols=4):
    wb = xlrd.open_workbook(path, on_demand=True)
    print('XLS', Path(path).name, '| sheets:', wb.sheet_names())
    for name in wb.sheet_names():
        sh = wb.sheet_by_name(name)
        flag = '  <-- 65,536-row .xls limit reached' if sh.nrows >= 65536 else ''
        print(f'  {name!r}: nrows={sh.nrows} ncols={sh.ncols}{flag}')
    for name in wb.sheet_names():
        if 'detail' in name.lower():
            sh = wb.sheet_by_name(name)
            for r in range(min(n_head, sh.nrows)):
                print('   ', r, [sh.cell_value(r, c) for c in range(min(ncols, sh.ncols))],
                      [sh.cell_type(r, c) for c in range(min(ncols, sh.ncols))])   # xlrd types: 1 text, 2 number
            print('   ... last 3 rows:', [[sh.cell_value(r, c) for c in range(min(ncols, sh.ncols))]
                                          for r in range(max(0, sh.nrows - 3), sh.nrows)])
    return wb.sheet_names()

def profile_xlsx(path, n_head=12, ncols=4):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    print('XLSX', Path(path).name, '| sheets:', wb.sheetnames)
    for name in wb.sheetnames:
        ws = wb[name]; print(f'  {name!r}: dims={ws.dimensions} max_row={ws.max_row} max_col={ws.max_column}')
    for name in wb.sheetnames:
        if 'detail' in name.lower():
            for i, row in enumerate(wb[name].iter_rows(min_row=1, max_row=n_head, max_col=ncols, values_only=True)):
                print('   ', i + 1, row)
    return wb.sheetnames

ok = inv[inv.status == 'to_parse']
p_xls = ok[ok.ext == '.xls'].sort_values(['fy', 'cutoff_month']).iloc[0].path
p_xlsx = ok[ok.ext == '.xlsx'].sort_values(['fy', 'cutoff_month']).iloc[0].path
profile_xls(p_xls); profile_xlsx(p_xlsx)

# layout signature for every .xls (sheet-name tuple + Details dimensions + first label cell) -- may take a while
sig = []
for r in ok[ok.ext == '.xls'].itertuples():
    try:
        wb = xlrd.open_workbook(r.path, on_demand=True)
        dn = [n for n in wb.sheet_names() if 'detail' in n.lower()]
        sh = wb.sheet_by_name(dn[0]) if dn else None
        sig.append(dict(file_name=r.file_name, sheets='|'.join(wb.sheet_names()),
                        details_found=bool(dn), nrows=sh.nrows if sh else None, ncols=sh.ncols if sh else None,
                        a1=str(sh.cell_value(0, 0)) if sh and sh.nrows else None))
    except Exception as e:
        sig.append(dict(file_name=r.file_name, error=repr(e)))
sig = pd.DataFrame(sig)
print(sig.groupby(['sheets', 'details_found', 'ncols', 'a1'], dropna=False).size())
sig.to_csv(WORK / 'interim' / 'xls_layout_signatures.csv', index=False, encoding='utf-8-sig')
```
Do the same signature pass for the .xlsx files (openpyxl read-only, sheet names plus `ws.max_column`).

### 2.5 Decision table: if the profile shows X then Y
| If the profile shows | Then |
|---|---|
| Sniffed content differs from extension (e.g. HTML or XML saved as .xls) | read with `pd.read_html` or `pd.read_xml` in a dedicated reader; record in `anomalies.csv` |
| `.xls` has the same sheet names and A:B layout as the .xlsx | one parser, engine chosen by extension (Cell 3.1) |
| `.xls` has different sheet names or more columns (e.g. quantity columns) | set `label_col`/`value_col` per layout signature in `configs/layouts.yaml`; keep extra columns in the interim table as `extra_*`; do NOT drop them (quantity would be a v2 extension) |
| A `.xls` Details sheet has exactly 65,536 rows | the file is truncated by the format limit; check whether the 6 parts of FY2015-16 are splits caused by this; verify with the file's `Total` row and country-total sums (Cell 3.3) |
| Sheet names differ between files in the same FY | add sheet-name aliases in config; if the Details sheet is absent but `2/4/6/8 Digit` exist, parse those instead (rebuild hierarchy per digit sheet) |
| `Country Summary` misaligned in more than one file | treat as unreliable; document as a data-quality finding (Step 6.3); do not use as a validation oracle |
| Parts of one period have disjoint country sets | parts are splits: concatenate |
| Parts of one period have the same countries but disjoint HS ranges | parts are splits by product: concatenate, and country totals will be partial per part (adapt Step 6.2) |
| Parts of one period overlap strongly | duplicates or revisions: apply the release rule (Step 4.2) |
| Different `r` ids for the same FY and cutoff with overlapping content | revisions; "latest id wins" is an ASSUMPTION to confirm (check the id ordering against file dates or EPB portal) |
| Same `r` id repeated across several cutoffs | r-number is not a per-period id; do not use it for ordering across cutoffs |
| Values stored as text with thousands separators or "-" | the numeric parser in Cell 3.1 handles separators; "-" becomes NaN and goes to `rejects` |
| Labels stored as numbers (leading zeros lost) | stop and inspect; Cell 3.1 rejects numeric labels instead of padding them silently |

---

## 3. Parsing to the long table

### 3.1 Target schema (interim)
`[fy, cutoff_month (1..12), release_id, part, source_file, country_iso2, country_name, hs_level, hs_code, description, value_usd, row_order]`, plus `rid` (int), `value_usd_8digit_sheet` (8-digit rows only, optional) and `hs_level = 0` for the country total row (these are moved to `fact_country_total` in Step 4).

### 3.2 Canonical-source decision: Country Details versus 8 Digit
- **Decision (to confirm after profiling):** `Country Details` is canonical. Reasons: one sheet carries all four levels and the country total in one consistent ordering; values are rounded to cents consistently; row order gives the hierarchy.
- The `8 Digit` sheet holds the same lines as unrounded floats. It is parsed as a cross-check and, if the two agree within the rounding tolerance, its unrounded value is stored as `value_usd_unrounded` for HS-8 rows (optional column).
- **Rounding tolerance:** a value rounded to cents differs from the unrounded value by at most 0.005 US$, so `|details - eight| <= 0.0051` is the pass rule (config key `eight_digit_match`). If more than a negligible share fails, do not change tolerance: inspect the failing rows (sorting, duplicate lines, different sheet versions).
- The hierarchy sums (Step 6.1) use Details values. Rounding noise of at most 0.005 per child is therefore expected; this is the origin of the strict tolerance in Step 6.

### 3.3 State machine and regexes (ASSUMPTION confirmed only for the one inspected .xlsx)
Rows are read with `header=None` and `dtype=object`, so nothing is coerced. For each row, in order:
1. empty label: log if the value is non-empty, continue;
2. label `Total` (case-insensitive): record as file total, continue;
3. `^([A-Z]{2})\s*:\s*(.*)$` (optional space after the colon): new country block, emit level 0 row;
4. `^(\d{2}|\d{4}|\d{6}|\d{8})\s*:\s*(.*)$`: HS row, level = len(code); requires an open country block;
5. anything else (title cell `Value US$`, pivot artefact in B3 is in the value column so it is ignored as a value, notes): written to `rejects` with the row number and a reason. Nothing is silently dropped.

```python
# ---- Cell 3.1: parser (xlrd for .xls, openpyxl for .xlsx via pandas) ----
RE_COUNTRY = re.compile(r'^([A-Z]{2})\s*:\s*(.*)$')
RE_HS = re.compile(r'^(\d{2}|\d{4}|\d{6}|\d{8})\s*:\s*(.*)$')

def to_num(v):
    if v is None: return np.nan
    if isinstance(v, (int, float, np.integer, np.floating)): return float(v)
    s = str(v).replace(',', '').replace('\u00a0', '').strip()
    try: return float(s)
    except ValueError: return np.nan

def open_book(path: Path):
    eng = 'xlrd' if Path(path).suffix.lower() == '.xls' else 'openpyxl'
    return pd.ExcelFile(path, engine=eng)

def pick_sheet(xl, pattern):
    hits = [s for s in xl.sheet_names if pattern in norm(s).lower()]
    return hits[0] if hits else None

def parse_block_sheet(raw: pd.DataFrame, label_col=0, value_col=1):
    """State machine over a (label, value) sheet. Returns (records, rejects, file_total)."""
    recs, rej, file_total = [], [], np.nan
    country, cname = None, None
    labels, values = raw.iloc[:, label_col].tolist(), raw.iloc[:, value_col].tolist()
    for i, (lab, val) in enumerate(zip(labels, values)):
        if lab is None or (isinstance(lab, float) and np.isnan(lab)):
            if not (val is None or (isinstance(val, float) and np.isnan(val))):
                rej.append((i, 'blank_label_with_value', '', val))
            continue
        s = norm(lab)
        if s.lower() == 'total':
            file_total = to_num(val); continue
        m = RE_COUNTRY.match(s)
        if m:
            country, cname = m.group(1), norm(m.group(2))
            recs.append((i, country, cname, 0, '', '', to_num(val)))
            continue
        m = RE_HS.match(s)
        if m:
            if country is None:
                rej.append((i, 'hs_row_before_country', s, val)); continue
            code = m.group(1)
            recs.append((i, country, cname, len(code), code, norm(m.group(2)), to_num(val)))
            continue
        rej.append((i, 'unmatched_label', s[:80], val))
    cols = ['row_order', 'country_iso2', 'country_name', 'hs_level', 'hs_code', 'description', 'value_usd']
    return pd.DataFrame(recs, columns=cols), pd.DataFrame(rej, columns=['row_order', 'reason', 'label', 'value']), file_total

def parse_file(row, cfg=CFG):
    """row: one inventory row (namedtuple). Returns (long_df, rejects_df, meta_dict)."""
    t0 = time.time()
    xl = open_book(row.path)
    sd = pick_sheet(xl, cfg['parse']['sheet_details'])
    assert sd is not None, f'no Details sheet in {row.file_name}: {xl.sheet_names}'
    lc, vc = cfg['parse']['label_col'], cfg['parse']['value_col']
    raw = xl.parse(sd, header=None, usecols=[lc, vc], dtype=object)
    raw.columns = [lc, vc]
    df, rej, ftot = parse_block_sheet(raw.rename(columns={lc: 0, vc: 1}), 0, 1)

    meta = dict(file_name=row.file_name, sheets=xl.sheet_names, details_sheet=sd, n_sheet_rows=len(raw),
                n_rows=len(df), n_rejects=len(rej), file_total_row=ftot)

    # 8 Digit cross-check (optional)
    s8 = pick_sheet(xl, cfg['parse']['sheet_8digit']) if cfg['parse']['read_8digit'] else None
    if s8:
        raw8 = xl.parse(s8, header=None, usecols=[lc, vc], dtype=object); raw8.columns = [0, 1]
        d8, _, _ = parse_block_sheet(raw8, 0, 1)
        d8 = d8[d8.hs_level == 8][['country_iso2', 'hs_code', 'value_usd']].rename(columns={'value_usd': 'value_usd_8digit_sheet'})
        det8 = df[df.hs_level == 8][['country_iso2', 'hs_code', 'value_usd']]
        mm = det8.merge(d8, on=['country_iso2', 'hs_code'], how='outer', indicator=True)
        both = mm[mm._merge == 'both']
        diff = (both.value_usd - both.value_usd_8digit_sheet).abs()
        meta.update(n8_details=len(det8), n8_sheet=len(d8), n8_only_details=int((mm._merge == 'left_only').sum()),
                    n8_only_sheet=int((mm._merge == 'right_only').sum()), n8_max_abs_diff=float(diff.max()) if len(diff) else None,
                    n8_share_within_tol=float((diff <= cfg['tolerance']['eight_digit_match']).mean()) if len(diff) else None)
        df = df.merge(d8, on=['country_iso2', 'hs_code'], how='left')       # NaN for non-8-digit rows

    # per-file checks (always printed, stored in meta)
    c0 = df[df.hs_level == 0]
    h2 = df[df.hs_level == 2].groupby('country_iso2').value_usd.sum()
    cmp = c0.set_index('country_iso2').value_usd.to_frame('ctot').join(h2.rename('h2sum'), how='left')
    meta.update(n_countries=int(c0.country_iso2.nunique()), sum_country_totals=float(c0.value_usd.sum()),
                n_country_dups=int(c0.country_iso2.duplicated().sum()),
                n_hs_null_value=int(df[df.hs_level > 0].value_usd.isna().sum()),
                n_levels=df.hs_level.value_counts().sort_index().to_dict(),
                n_ctry_h2_gap_gt_1usd=int(((cmp.ctot - cmp.h2sum).abs() > 1).sum()))
    # attach inventory fields
    for k in ['fy', 'cutoff_month', 'rid', 'part']:
        df[k] = getattr(row, k)
    df['release_id'] = f'r{row.rid}' + (f'_{int(row.part):02d}' if pd.notna(row.part) else '')
    df['source_file'] = row.file_name
    meta['seconds'] = round(time.time() - t0, 1)
    return df, rej, meta
```
Note on the pivot artefact: `B3` holds a header string in the *value* column of a non-data row; because row classification reads the label in column A, that row is rejected as an unmatched label and its value is ignored. If the profile shows header cells in column A instead, they also land in `rejects`.

### 3.4 Run loop with checkpointing and per-file validation
```python
# ---- Cell 3.2: parse every file -> per-file Parquet; resume-safe ----
import traceback
PARSED = WORK / 'interim' / 'parsed'; PARSED.mkdir(exist_ok=True)
LOG = WORK / 'interim' / 'parse_log.jsonl'
done = {}
if LOG.exists():
    for line in LOG.read_text(encoding='utf-8').splitlines():
        j = json.loads(line); done[j['file_name']] = j

def stem(name): return re.sub(r'[^\w\-]+', '_', Path(name).stem, flags=re.UNICODE)[:120]

todo = inv[inv.status == 'to_parse'].sort_values(['fy', 'cutoff_month', 'rid', 'part'], na_position='first')
# parse FY2015-16 (72 files) last: easier to debug on small FYs first
todo = pd.concat([todo[todo.fy != '2015-16'], todo[todo.fy == '2015-16']])
for r in todo.itertuples():
    out = PARSED / f'{stem(r.file_name)}__{r.sha256[:8]}.parquet'
    if out.exists() and r.file_name in done and done[r.file_name].get('sha256') == r.sha256:
        continue
    try:
        df, rej, meta = parse_file(r)
        assert len(df) > 0, 'no rows parsed'
        assert df.hs_level.isin([0, 2, 4, 6, 8]).all()
        df.to_parquet(out, index=False)
        if len(rej):
            rej.assign(source_file=r.file_name).to_parquet(PARSED / f'REJECTS__{stem(r.file_name)}__{r.sha256[:8]}.parquet', index=False)
        meta.update(sha256=r.sha256, status='ok', out=str(out))
    except Exception as e:
        meta = dict(file_name=r.file_name, sha256=r.sha256, status='error', error=repr(e), tb=traceback.format_exc()[-800:])
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(json.dumps(meta, ensure_ascii=False, default=str) + '\n')
    print(meta['status'], r.file_name[:70], meta.get('n_rows'), meta.get('seconds'))
sync(WORK / 'interim', DRIVE / 'interim')

plog = pd.DataFrame([json.loads(l) for l in LOG.read_text(encoding='utf-8').splitlines()])
plog = plog.drop_duplicates('file_name', keep='last')
print(plog.status.value_counts())
plog.to_csv(WORK / 'interim' / 'parse_log.csv', index=False, encoding='utf-8-sig')
```
Per-file validation to read from `parse_log.csv` (also feeds Step 6): `n_country_dups` should be 0 (a duplicated country means a repeated block or an alphabet-split part overlap); `n_ctry_h2_gap_gt_1usd` (country total versus HS-2 sum); `sum_country_totals` versus `file_total_row` (relative difference); `n8_share_within_tol`; `n_hs_null_value`; `n_rejects` and the distribution of reject reasons (expect a handful of header rows per file; a large number means the label regex is wrong for that layout).
```python
# ---- Cell 3.3: per-file checks summary ----
chk = plog.assign(rel_total_gap=lambda d: (d.sum_country_totals - d.file_total_row).abs() / d.file_total_row.abs())
print(chk[['status', 'n_rows', 'n_rejects', 'n_country_dups', 'n_ctry_h2_gap_gt_1usd', 'rel_total_gap', 'n8_share_within_tol']].describe(include='all').T)
print(chk[(chk.status != 'ok') | (chk.n_country_dups > 0) | (chk.rel_total_gap > 1e-6)][['file_name', 'status', 'n_country_dups', 'rel_total_gap']])
rej_all = pd.concat([pd.read_parquet(p) for p in PARSED.glob('REJECTS__*.parquet')], ignore_index=True)
print(rej_all.reason.value_counts()); print(rej_all.label.value_counts().head(20))
```

---

## 4. Cleaning (what, why, code, check)

Principles: (1) raw values are never overwritten; (2) rows are removed only if they are not data (headers, totals) or are exact duplicates, and every removal is counted; (3) anything uncertain is flagged and kept; (4) no value is imputed in the release; (5) all decisions are parameters in `configs/`.

### 4.1 Non-data rows (DELETE from the fact table)
What: `Total` row, titles, pivot artefacts, blank rows, rows without a valid code. Why: they are not observations. Already separated at parse time (`rejects`). Check: reject reasons are an expected small set; `sum_country_totals` equals `file_total_row` within rounding (Cell 3.3). The level-0 rows are not deleted but moved to `fact_country_total`.

### 4.2 Repeated releases and parts (rule is an ASSUMPTION)
Situation: for one `(fy, cutoff_month)` there may be several files (parts `_01.._06`, several report ids, or an extra file as in FY2018-19 and FY2025-26). The meaning is NOT verified. Rule implemented, in order:
1. Diagnostic first: for each `(fy, cutoff)` with more than one file, compute pairwise key overlap on `(country, hs_code)` and total-value relations. Disjoint keys indicate **splits** (concatenate); heavy overlap indicates **duplicates or revisions**.
2. Key-level resolution: for each key `(fy, cutoff, country, hs_level, hs_code)` seen in more than one file, keep the row from the file with the highest `(rid, part)` (ASSUMPTION: the latest report id wins; confirm against EPB portal dates or file content). Identical duplicates are collapsed silently but counted; differing values are written to `revisions` with both values and the relative difference; the kept row gets `flag_revised = True`.
3. Never average. Report the number of conflicting keys per FY.
4. Risk: if two report ids are *complete, different releases* with different country sets, key-level resolution would mix them. The diagnostic in step 1 detects this; if so switch to file-level resolution (`config release_rule = file_level`: keep only the files with the highest `rid` among files that overlap).

```python
# ---- Cell 4.1: overlap diagnostic + key-level resolution (one FY at a time) ----
KEY = ['fy', 'cutoff_month', 'country_iso2', 'hs_level', 'hs_code']

def load_fy(fy: str, inv=inv) -> pd.DataFrame:
    files = inv[(inv.fy == fy) & (inv.status == 'to_parse')]
    parts = []
    for r in files.itertuples():
        p = PARSED / f'{stem(r.file_name)}__{r.sha256[:8]}.parquet'
        if p.exists(): parts.append(pd.read_parquet(p))
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()

def overlap_diag(df: pd.DataFrame) -> pd.DataFrame:
    out = []
    for (fy, cm), g in df[df.hs_level.isin([0, 2])].groupby(['fy', 'cutoff_month']):
        files = g.source_file.unique()
        if len(files) < 2: continue
        sets = {f: set(zip(g[g.source_file == f].country_iso2, g[g.source_file == f].hs_code)) for f in files}
        for i, a in enumerate(files):
            for b in files[i + 1:]:
                inter = len(sets[a] & sets[b])
                out.append(dict(fy=fy, cutoff_month=cm, file_a=a, file_b=b, n_a=len(sets[a]), n_b=len(sets[b]),
                                n_common=inter, containment=inter / max(1, min(len(sets[a]), len(sets[b])))))
    return pd.DataFrame(out)

def resolve_fy(df: pd.DataFrame, rel_tol=CFG['tolerance']['rel_hier']):
    df = df.copy()
    df['part_num'] = df['part'].fillna(0).astype(int)
    df = df.sort_values(KEY + ['rid', 'part_num'])
    dup = df.duplicated(KEY, keep=False)
    d = df[dup]
    kept_idx = df.groupby(KEY, sort=False).tail(1).index           # highest (rid, part) last after sorting
    kept = df.loc[kept_idx].copy()
    # revisions table: all non-kept candidates with kept value
    losers = d.loc[~d.index.isin(kept_idx)].merge(
        kept[KEY + ['value_usd', 'release_id']].rename(columns={'value_usd': 'value_kept', 'release_id': 'release_kept'}), on=KEY)
    losers['rel_diff'] = (losers.value_usd - losers.value_kept).abs() / ((losers.value_usd.abs() + losers.value_kept.abs()) / 2).replace(0, np.nan)
    conflict_keys = losers[(losers.value_usd - losers.value_kept).abs() > CFG['tolerance']['abs_per_value'] * 2][KEY].drop_duplicates()
    kept = kept.merge(conflict_keys.assign(flag_revised=True), on=KEY, how='left')
    kept['flag_revised'] = kept['flag_revised'].fillna(False).astype(bool)
    stats = dict(n_in=len(df), n_kept=len(kept), n_dup_keys=int(dup.sum()), n_conflicting_keys=len(conflict_keys))
    return kept.drop(columns=['part_num']), losers.drop(columns=['part_num']), stats
```
Check: print `stats` per FY, `overlap_diag` outputs, and confirm that `n_kept` equals the sum of distinct keys. Document the resulting rule actually used (it may be "concatenate" if parts are splits).

### 4.3 Negatives, zeros, missing
| Case | Action | Why |
|---|---|---|
| Key absent from the release | no row (never zero-filled in the release) | absence is information (no recorded export, or not listed); a zero-fill helper lives in the code for users |
| Key present with value 0 | keep 0 | an explicit zero is different from absent |
| Key present with blank/non-numeric value | **move to `rejects`** (reason `value_not_numeric`), do not fill | no defensible fill |
| Negative cumulative value | keep as released, set `flag_negative = True` | could be a source correction; never clip or abs() |
| Duplicated exact row | collapse, count | not information |
| Missing description | **fill** from `dim_hs` (most frequent non-empty description for the code); record `description_filled` | descriptive field only, not a value |
| Missing/variant country name | **fill** with canonical name from `dim_country` | descriptive field only |
| Values (value_usd_cum) | NO forward fill, no interpolation, no imputation | would invent data |
| De-cumulated monthly value negative | keep, `flag_negative_period` | revision signal (Step 5.4) |

### 4.4 Countries: names, ISO2, ISO3, non-country rows
Build `dim_country` from every `(iso2, name)` pair seen. Canonical name = most frequent normalised name per iso2; all variants kept in `name_variants_seen`. ISO3 via `pycountry`, overridable by `configs/country_overrides.csv` (columns `iso2, iso3, name_canonical, is_country, note`). Anything that is not a valid ISO 3166 alpha-2 (or whose name suggests an aggregate: total, world, others, unspecified, region, ship stores, EU) is flagged `is_country = False` or `needs_review`, moved to `aggregate_rows`, and excluded from sums. Historical code changes (splits or new states) are noted in `note`, not retrofitted. The ISO2 versus name one-to-many relationships are reported.
```python
# ---- Cell 4.2: dim_country ----
import pycountry
AGG_RE = re.compile(r'\b(TOTAL|WORLD|OTHERS?|UNSPECIFIED|UNKNOWN|REGION|ALL COUNTRIES|STORES?|EUROPEAN UNION|NOT ELSEWHERE)\b', re.I)

def norm_cname(s): return re.sub(r'\s+', ' ', norm(s).upper()).strip(' .,-')

pairs = []
for p in PARSED.glob('*.parquet'):
    if p.name.startswith('REJECTS'): continue
    d = pd.read_parquet(p, columns=['fy', 'country_iso2', 'country_name']).drop_duplicates()
    pairs.append(d)
pairs = pd.concat(pairs).drop_duplicates()
pairs['name_norm'] = pairs.country_name.map(norm_cname)

cnt = pairs.groupby(['country_iso2', 'name_norm']).fy.nunique().reset_index(name='n_fy')
canon = cnt.sort_values(['country_iso2', 'n_fy'], ascending=[True, False]).drop_duplicates('country_iso2')[['country_iso2', 'name_norm']]
variants = cnt.groupby('country_iso2').name_norm.apply(lambda s: ' | '.join(sorted(set(s)))).rename('name_variants_seen')
fy_span = pairs.groupby('country_iso2').fy.agg(first_fy='min', last_fy='max')
dim_country = canon.rename(columns={'name_norm': 'name_canonical'}).set_index('country_iso2').join(variants).join(fy_span).reset_index()

def a2_to_a3(a2):
    c = pycountry.countries.get(alpha_2=a2)
    return c.alpha_3 if c else None
dim_country['iso3'] = dim_country.country_iso2.map(a2_to_a3)
dim_country['is_aggregate_name'] = dim_country.name_canonical.str.contains(AGG_RE)
dim_country['is_country'] = dim_country.iso3.notna() & ~dim_country.is_aggregate_name
dim_country['needs_review'] = ~dim_country.is_country | dim_country.name_variants_seen.str.contains(r'\|')

ov_path = WORK / 'configs' / 'country_overrides.csv'
if ov_path.exists():
    ov = pd.read_csv(ov_path, dtype=str)
    dim_country = dim_country.set_index('country_iso2').combine_first(ov.set_index('iso2').rename(columns={'iso3': 'iso3'})).reset_index()
print(dim_country.needs_review.sum(), 'rows need manual review')
print(dim_country[dim_country.needs_review][['country_iso2', 'name_canonical', 'name_variants_seen', 'iso3', 'first_fy', 'last_fy']].to_string())
# one name -> several ISO2?
print(dim_country.groupby('name_canonical').country_iso2.nunique().loc[lambda s: s > 1])
dim_country.to_csv(WORK / 'configs' / 'country_review.csv', index=False, encoding='utf-8-sig')   # edit overrides by hand
```
Manual step: review `country_review.csv`, write decisions in `country_overrides.csv`, rerun. Do not guess codes that `pycountry` does not know.

### 4.5 HS hygiene
Checks and actions: code is text, digits only, length 2/4/6/8 (enforced by the parser); chapter in 01..97 else flag `flag_chapter_unusual`; every HS-4/6/8 row has its parent in the same country block and release (orphans flagged `flag_orphan`, kept); description normalised (NFC, whitespace); descriptions may differ across years for one code (`dim_hs` stores the code, level, first and last FY and the most frequent description). Leading zeros are preserved because codes are strings (Parquet type `string`).

### 4.6 HS-edition concordance (HS-6 only) and national 8-digit lines
Facts needed from outside the data (ASSUMPTION until checked): which HS edition each fiscal year follows (the plan assumes HS2012, HS2017, HS2022; boundaries unknown). Step A, find the boundaries empirically; Step B, build chains from the WCO/UNSD correlation tables; Step C, tag, never overwrite.

- **Step A (edition boundary detection).** For each consecutive pair of FYs (annual cutoff 12 where available) compute the number and value share of HS-6 codes that appear or vanish. A spike at a boundary indicates an edition change. Write the decision in `configs/hs_edition_by_fy.csv` (`fy, edition`), based on this evidence plus the national tariff documents.
- **Step B (chains).** Load correlation tables from the WCO or UNSD (downloaded by the author; check their reuse terms before redistributing them). Nodes are `edition:code`; edges are the listed correspondences (including 1:1). Connected components are **chains** (Pierce-Schott style: codes linked through splits, merges and many-to-many form one stable unit). `hs6_chain_id` is the component id.
- **Step C.** Add `edition_hs6` (from the FY table) and `hs6_chain_id`; if a source HS-6 code is not in the table for its assumed edition, leave the chain null and flag `flag_hs6_not_in_concordance`; report the value share mapped per FY.
- **8-digit national lines.** Digits 7 to 8 are national extensions, not covered by WCO tables. They are NOT harmonised. They keep `hs_code` as published; add `hs6_source = hs_code[:6]`, and a per-line `hs8_n_fy` (number of FYs where present) plus `hs8_persistent` (present in every full-year FY). Births and deaths of lines may be code changes, not product changes (Van Beveren et al., 2012, in the project collection); this is stated in Usage Notes.

```python
# ---- Cell 4.3: edition-boundary evidence (annual cutoff 12 where present) ----
def hs6_codes_by_fy(cutoff=12):
    out = {}
    for fy in sorted(inv[inv.status == 'to_parse'].fy.unique()):
        df = load_fy(fy)
        if df.empty: continue
        d = df[(df.hs_level == 6) & (df.cutoff_month == df.cutoff_month.max())]
        out[fy] = (set(d.hs_code), d.groupby('hs_code').value_usd.sum())
    return out
codes = hs6_codes_by_fy()
fys = list(codes)
rows = []
for a, b in zip(fys[:-1], fys[1:]):
    A, B = codes[a][0], codes[b][0]
    new, gone = B - A, A - B
    rows.append(dict(from_fy=a, to_fy=b, n_a=len(A), n_b=len(B), n_new=len(new), n_gone=len(gone),
                     share_value_new=codes[b][1].reindex(list(new)).sum() / codes[b][1].sum(),
                     share_value_gone=codes[a][1].reindex(list(gone)).sum() / codes[a][1].sum()))
bound = pd.DataFrame(rows); print(bound.to_string())       # inspect: spikes mark candidate edition changes
bound.to_csv(WORK / 'validation' / 'hs6_edition_boundary_evidence.csv', index=False)
```
```python
# ---- Cell 4.4: chains from correlation tables (user supplies CSVs: edition_from, code_from, edition_to, code_to) ----
corr = pd.read_csv(WORK / 'configs' / 'hs_correlation_all.csv', dtype=str)       # built by the author from WCO/UNSD tables
parent = {}
def find(x):
    parent.setdefault(x, x)
    while parent[x] != x:
        parent[x] = parent[parent[x]]; x = parent[x]
    return x
def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb: parent[rb] = ra
for r in corr.itertuples():
    union(f'{r.edition_from}:{r.code_from}', f'{r.edition_to}:{r.code_to}')
roots = {n: find(n) for n in list(parent)}
root_ids = {r: f'C{i:05d}' for i, r in enumerate(sorted(set(roots.values())))}
node_chain = {n: root_ids[r] for n, r in roots.items()}
conc = corr.assign(chain_id=[node_chain[f'{r.edition_from}:{r.code_from}'] for r in corr.itertuples()])
# relation type per chain: 1:1, split, merge, many-to-many
sz = conc.groupby('chain_id').agg(n_from=('code_from', 'nunique'), n_to=('code_to', 'nunique'))
sz['relation_type'] = np.select([(sz.n_from == 1) & (sz.n_to == 1), (sz.n_from == 1), (sz.n_to == 1)], ['1:1', 'split', 'merge'], 'many-to-many')
conc = conc.merge(sz[['relation_type']], left_on='chain_id', right_index=True)
conc.to_parquet(WORK / 'harmonised' / 'hs_concordance.parquet', index=False)
ed_by_fy = pd.read_csv(WORK / 'configs' / 'hs_edition_by_fy.csv', dtype=str).set_index('fy').edition.to_dict()
```
Check: share of value mapped to a chain per FY (printed in Step 7); chains with `many-to-many` relation are listed in documentation.

### 4.7 Fiscal-year definition and annual value choice
Fiscal year runs July to June (consistent with the July-start file names; verify on the profile that no file starts in another month, `period_status == 'non_july_start'`). `fy_label` e.g. `2015-16`; `fy_start_year = 2015`. `cutoff_month` is the fiscal position of the last month (July = 1 ... June = 12); calendar month of cutoff is `(cutoff_month + 5) % 12 + 1`. **Annual value** = the July-June release (cutoff 12) only; other cutoffs are partial-year cumulative. Flags: `is_full_year = (cutoff_month == 12)`; FY2026-27 and any FY lacking a cutoff-12 file are partial and appear only in the cumulative table, never in the annual table, with the FY listed in the README as provisional or incomplete.

### 4.8 Outlier flags (flag, never silently delete)
Flags are computed on annual values by `(country, hs_code)` series: `flag_yoy_extreme` when the base year is at least `min_base_usd` and the ratio exceeds `max_ratio` in either direction, or the log-ratio is beyond the `log_ratio_q` quantile; plus `flag_single_year_spike` when a value is more than `max_ratio` times both neighbours. Flagged rows are reviewed by sampling and are left unchanged. The thresholds are ASSUMPTIONS to tune after profiling.

### 4.9 Putting Step 4 together: per-FY cleaning and writing the harmonised fact table
```python
# ---- Cell 4.5: clean + harmonise one FY and write partitioned Parquet ----
import pyarrow as pa, pyarrow.parquet as pq
HARM = WORK / 'harmonised'; (HARM / 'fact_export').mkdir(exist_ok=True)
dim_c = pd.read_csv(WORK / 'configs' / 'country_review.csv', dtype=str)       # after manual overrides
country_ok = set(dim_c[dim_c.is_country.astype(str).str.lower() == 'true'].country_iso2)
name_canon = dim_c.set_index('country_iso2').name_canonical.to_dict()
iso3_map = dim_c.set_index('country_iso2').iso3.to_dict()

def clean_fy(fy: str):
    raw = load_fy(fy)
    if raw.empty: return None
    kept, losers, st = resolve_fy(raw)
    kept = kept.rename(columns={'value_usd': 'value_usd_cum'})
    # rejects: non-numeric value
    bad = kept[kept.value_usd_cum.isna()]
    kept = kept[kept.value_usd_cum.notna()]
    # country totals
    ctot = kept[kept.hs_level == 0].drop(columns=['hs_code', 'description', 'hs_level'])
    fact = kept[kept.hs_level > 0].copy()
    # aggregates / non-country
    is_c = fact.country_iso2.isin(country_ok)
    aggr = fact[~is_c]; fact = fact[is_c]
    ctot_ok = ctot[ctot.country_iso2.isin(country_ok)]
    # fiscal fields, hierarchy columns
    for d in (fact, ctot_ok):
        d['fy_label'] = d['fy']; d['fy_start_year'] = d['fy'].str[:4].astype(int)
        d['is_full_year'] = d['cutoff_month'] == 12
        d['country_name'] = d['country_iso2'].map(name_canon)
    fact['hs2'] = fact.hs_code.str[:2]; fact['hs4'] = fact.hs_code.where(fact.hs_level >= 4).str[:4]
    fact['hs6'] = fact.hs_code.where(fact.hs_level >= 6).str[:6]
    fact['flag_negative'] = fact.value_usd_cum < 0
    fact['flag_chapter_unusual'] = ~fact.hs2.between('01', '97')
    # orphan flag: parent present in same (fy, cutoff, country)
    present = set(zip(fact.cutoff_month, fact.country_iso2, fact.hs_code))
    fact['flag_orphan'] = [(lvl > 2) and ((cm, c, code[:-2]) not in present)
                           for cm, c, code, lvl in zip(fact.cutoff_month, fact.country_iso2, fact.hs_code, fact.hs_level)]
    fact['edition_hs6'] = ed_by_fy.get(fy) if 'ed_by_fy' in globals() else None
    fact['value_usd_unrounded'] = fact.get('value_usd_8digit_sheet')
    keep_cols = ['fy_label', 'fy_start_year', 'cutoff_month', 'is_full_year', 'country_iso2', 'hs_level', 'hs_code',
                 'hs2', 'hs4', 'hs6', 'description', 'value_usd_cum', 'value_usd_unrounded', 'flag_negative',
                 'flag_revised', 'flag_orphan', 'flag_chapter_unusual', 'edition_hs6', 'release_id', 'source_file', 'row_order']
    fact = fact[keep_cols].rename(columns={'row_order': 'source_row'})
    # write partitions fy=/cutoff=
    for cm, g in fact.groupby('cutoff_month'):
        pdir = HARM / 'fact_export' / f'fy={fy}' / f'cutoff={int(cm):02d}'
        pdir.mkdir(parents=True, exist_ok=True)
        g.to_parquet(pdir / 'part-0.parquet', index=False, compression='snappy')
    ctot_ok.to_parquet(HARM / f'fact_country_total__{fy}.parquet', index=False)
    losers.to_parquet(HARM / f'revisions__{fy}.parquet', index=False)
    aggr.to_parquet(HARM / f'aggregate_rows__{fy}.parquet', index=False)
    bad.to_parquet(HARM / f'rejects_value__{fy}.parquet', index=False)
    return dict(fy=fy, **st, n_fact=len(fact), n_aggr=len(aggr), n_bad_value=len(bad), n_negative=int(fact.flag_negative.sum()),
                n_orphans=int(fact.flag_orphan.sum()))

summ = []
for fy in sorted(inv[inv.status == 'to_parse'].fy.unique()):
    s = clean_fy(fy)
    if s: summ.append(s); print(s)
pd.DataFrame(summ).to_csv(WORK / 'validation' / 'cleaning_summary.csv', index=False)
sync(WORK / 'harmonised', DRIVE / 'harmonised')
```
Chain tagging (`hs6_chain_id`) is added after the concordance exists, as a join on `edition:hs6` in a second pass (`fact.assign(hs6_chain_id=(fact.edition_hs6 + ':' + fact.hs6).map(node_chain))`), so that the first pass is not blocked by the external tables. Memory: one FY is processed at a time; the largest, FY2015-16, is parsed last because it has 72 files; the size of the full table is unknown until parsing finishes (do not quote a size before that).

---

## 5. Harmonised panel design

### 5.1 Schemas
1. `fact_export` (long, tidy, one row per fiscal-year, cutoff, country, HS code): the main release table (columns in the dictionary below).
2. `fact_country_total`: `fy_label, fy_start_year, cutoff_month, country_iso2, country_name, value_usd_cum, release_id, source_file, source_row`.
3. `fact_export_annual`: `fact_export` filtered to `cutoff_month == 12`, columns renamed `value_usd` (annual).
4. `fact_export_monthly` (derived, optional): de-cumulated values with flags (5.4).
5. Dimensions: `dim_country`, `dim_hs`, `dim_period`, `hs_concordance`, `file_inventory`, `revisions`, `aggregate_rows`, `validation_results`.
6. Optional wide pivots (e.g. HS-2 chapters by country by FY) are produced as views (Step 9), not as the master.

Keys: `fact_export` primary key = `(fy_label, cutoff_month, country_iso2, hs_code)` (`hs_level` is determined by `hs_code` length). Foreign keys: `country_iso2 -> dim_country`, `(fy_label, cutoff_month) -> dim_period`, `hs_code -> dim_hs`, `source_file -> file_inventory`. Units: US dollars, nominal, as released (basis FOB or other is NOT verified; state "as released by EPB" until checked in file headers or EPB documentation).

### 5.2 Hierarchy tables
`dim_hs`: `hs_code, hs_level, parent_code, hs2, hs4, hs6, description_mode, descriptions_seen_n, first_fy, last_fy, n_fy_present, hs8_persistent`. `parent_code = hs_code[:-2]` for levels 4 to 8, null for level 2. The table lets users roll HS-8 up to HS-2 without parsing codes.
```python
# ---- Cell 5.1: dim_hs and dim_period ----
import pyarrow.dataset as ds
fact_ds = ds.dataset(HARM / 'fact_export', format='parquet', partitioning='hive')
dh = fact_ds.to_table(columns=['fy_label', 'hs_level', 'hs_code', 'description', 'cutoff_month']).to_pandas()
mode_desc = (dh[dh.description.fillna('') != ''].groupby('hs_code').description
             .agg(lambda s: s.value_counts().index[0]).rename('description_mode'))
ndesc = dh.groupby('hs_code').description.nunique().rename('descriptions_seen_n')
span = dh.groupby('hs_code').fy_label.agg(first_fy='min', last_fy='max', n_fy_present='nunique')
dim_hs = pd.concat([mode_desc, ndesc, span], axis=1).reset_index()
dim_hs['hs_level'] = dim_hs.hs_code.str.len()
dim_hs['parent_code'] = dim_hs.hs_code.str[:-2].where(dim_hs.hs_level > 2)
full_fy = sorted(set(dh[dh.cutoff_month == 12].fy_label))
n_full = dh[dh.cutoff_month == 12].groupby('hs_code').fy_label.nunique()
dim_hs['hs8_persistent'] = (dim_hs.hs_level == 8) & dim_hs.hs_code.map(n_full).eq(len(full_fy))
dim_hs.to_parquet(HARM / 'dim_hs.parquet', index=False)

MONTHS_EN = ['July', 'August', 'September', 'October', 'November', 'December', 'January', 'February', 'March', 'April', 'May', 'June']
dim_period = (inv[inv.status == 'to_parse'][['fy', 'cutoff_month']].drop_duplicates().rename(columns={'fy': 'fy_label'})
              .assign(cutoff_month_en=lambda d: d.cutoff_month.map(lambda m: MONTHS_EN[m - 1]),
                      calendar_month_end=lambda d: (d.cutoff_month + 5) % 12 + 1,
                      is_full_year=lambda d: d.cutoff_month == 12))
dim_period.to_parquet(HARM / 'dim_period.parquet', index=False)
```

### 5.3 Storage, naming, versioning, partitioning
- **Parquet** (pyarrow, snappy), Hive-partitioned `fy=<label>/cutoff=<MM>/part-0.parquet` for the master (partition by FY and cutoff; `hs_level` is a column, with a pruned HS-6 view available). For repository deposit, also write one Parquet per FY (`..._fy2015-16.parquet`) to keep file counts small.
- **CSV** (UTF-8, comma, header, `.csv.gz` for large files) for the annual July-June cut and the dimension tables, for users without Parquet. CSV preserves codes as text only if the user reads them as strings; the README says so.
- Naming: `bd_epb_export_panel_v1.0.0_fact_export_fy2015-16.parquet`, `bd_epb_export_panel_v1.0.0_dim_country.csv`.
- Semantic versioning: major for a schema change, minor for new FY or files, patch for corrections; `CHANGELOG.md`.
- Estimate sizes only after the first full parse.

### 5.4 Derived tables: annual and de-cumulated monthly
```python
# ---- Cell 5.2: annual and monthly (de-cumulated) tables, per FY ----
def decumulate(fy_df: pd.DataFrame) -> pd.DataFrame:
    """x(m) = cum(m) - cum(m-1) only if release m-1 exists for that key's FY; first release: x = cum.
    Not available (NaN) when the previous cutoff release is missing from the folder."""
    d = fy_df.sort_values(['country_iso2', 'hs_code', 'cutoff_month']).copy()
    present_cut = sorted(d.cutoff_month.unique())
    d['prev_cum'] = d.groupby(['country_iso2', 'hs_code']).value_usd_cum.shift(1)
    d['prev_cut'] = d.groupby(['country_iso2', 'hs_code']).cutoff_month.shift(1)
    # previous release exists in the FY but this key was absent there -> previous cumulative is 0 (key first appears)
    prev_rel = d.cutoff_month.map({c: (present_cut[i - 1] if i > 0 else None) for i, c in enumerate(present_cut)})
    d['expected_prev'] = prev_rel
    d['prev_cum'] = np.where(d.prev_cut.eq(d.expected_prev), d.prev_cum, np.where(d.expected_prev.isna(), 0.0, 0.0))
    consecutive = d.cutoff_month - d.expected_prev.fillna(0)
    d['month_gap'] = consecutive
    d['value_usd_period'] = d.value_usd_cum - d.prev_cum
    d.loc[d.month_gap != 1, 'value_usd_period'] = np.nan            # not a one-month difference -> multi-month span, not a month
    d['flag_negative_period'] = d.value_usd_period < 0
    return d[['fy_label', 'cutoff_month', 'country_iso2', 'hs_level', 'hs_code', 'value_usd_cum', 'value_usd_period',
              'month_gap', 'flag_negative_period']]
```
Decision documented: when a key is absent from the previous release it is treated as 0 cumulative in that release (a product first exported mid-year); this is an ASSUMPTION flagged by `month_gap` and tested in Step 6.4 (keys that vanish are counted separately). If a previous release is missing from the folder (e.g. FY2022-23), `value_usd_period` is NaN, not a multi-month value presented as one month.

### 5.5 Data dictionary (`fact_export`)
| Column | Type | Unit | Allowed values | Description |
|---|---|---|---|---|
| fy_label | string | - | `YYYY-YY`, FY2010-11 .. FY2026-27 | Bangladesh fiscal year (July-June) |
| fy_start_year | int16 | year | 2010 .. 2026 | first calendar year of the FY |
| cutoff_month | int8 | fiscal month | 1..12 (July=1 .. June=12) | last month included in the cumulative report |
| is_full_year | bool | - | true if cutoff_month = 12 | July-June release |
| country_iso2 | string(2) | - | ISO 3166-1 alpha-2 (plus reviewed exceptions) | destination country as coded by EPB |
| hs_level | int8 | - | 2, 4, 6, 8 | digits in `hs_code` |
| hs_code | string | - | digits only, length = hs_level, leading zeros kept | HS code as published (national 8-digit lines unharmonised) |
| hs2, hs4, hs6 | string | - | ancestor codes; null above the row level | hierarchy helper columns |
| description | string | - | free text, NFC | line description as published (filled from dim_hs when empty) |
| value_usd_cum | float64 | US$ nominal | may be 0; negative flagged | cumulative export value from 1 July to the cutoff month, as released |
| value_usd_unrounded | float64 | US$ | HS-8 only; nullable | unrounded value from the `8 Digit` sheet where available |
| flag_negative | bool | - | | value_usd_cum < 0 |
| flag_revised | bool | - | | another release carried a different value for the key; the kept value is from the highest report id |
| flag_orphan | bool | - | | parent code absent in the same release and country |
| flag_chapter_unusual | bool | - | | chapter outside 01..97 |
| edition_hs6 | string | - | e.g. HS2012, HS2017, HS2022 (ASSUMPTION; set in config) | assumed HS edition of the FY |
| hs6_chain_id | string | - | `C#####`; null if unmapped | concordance chain at HS-6 |
| release_id | string | - | `r<id>_<part>` | source release id and part |
| source_file | string | - | file name | provenance (matches `file_inventory`) |
| source_row | int32 | row | 0-based sheet row | provenance |
| (derived tables) value_usd_period | float64 | US$ | nullable | month value from de-cumulation; null if the previous release is missing |
| (derived tables) flag_negative_period | bool | - | | de-cumulated value < 0 |
| (annual table) value_usd | float64 | US$ | | cutoff 12 value |
| (annual table) flag_yoy_extreme | bool | - | | Step 4.8 flag |

### 5.6 Schema test (pandera)
```python
# ---- Cell 5.3: schema validation of the harmonised panel (per partition) ----
try:
    import pandera.pandas as pa_
except ImportError:
    import pandera as pa_
schema = pa_.DataFrameSchema({
    'fy_label': pa_.Column(str, pa_.Check.str_matches(r'^\d{4}-\d{2}$')),
    'fy_start_year': pa_.Column(int, pa_.Check.in_range(2010, 2026)),
    'cutoff_month': pa_.Column(int, pa_.Check.in_range(1, 12)),
    'country_iso2': pa_.Column(str, pa_.Check.str_matches(r'^[A-Z]{2}$')),
    'hs_level': pa_.Column(int, pa_.Check.isin([2, 4, 6, 8])),
    'hs_code': pa_.Column(str, pa_.Check.str_matches(r'^\d{2}(\d{2}(\d{2}(\d{2})?)?)?$')),
    'value_usd_cum': pa_.Column(float, nullable=False),
    'source_file': pa_.Column(str),
}, unique=['fy_label', 'cutoff_month', 'country_iso2', 'hs_code'], strict=False,
   checks=pa_.Check(lambda d: d.hs_code.str.len() == d.hs_level, error='hs_level != len(hs_code)'))
bad_parts = []
for p in sorted((HARM / 'fact_export').rglob('part-0.parquet')):
    d = pd.read_parquet(p)
    d['fy_label'] = d['fy_label'].astype(str)
    try: schema.validate(d, lazy=True)
    except Exception as e: bad_parts.append((str(p), str(e)[:300]))
print('partitions failing schema:', len(bad_parts)); print(bad_parts[:5])
```

---

## 6. Technical validation suite

Every check writes a row to `validation/validation_summary.csv` (`check_id, scope, n_tested, n_pass_strict, n_pass_relative, n_fail, tolerance, note`) and a sample of the worst failures to `validation/fail_<check_id>.csv`. Failures are reported in the paper, not hidden. Tolerance origin: each value is rounded to cents, so a parent and n children differ by at most `0.005 * (n + 1)` from rounding alone (strict rule); a relative rule of `1e-3` (ASSUMPTION, tune after profiling) catches larger but small discrepancies.

### 6.1 Parent equals the sum of children, every level
For country c, release r, parent code p at level L, children K at level L+1 with codes starting with p:
```
gap = value(p) - sum_k value(k)
rg  = |gap| / max(|value(p)|, 1)
pass_strict  : |gap| <= 0.005 * (n_children + 1)
pass_relative: rg <= 1e-3
```
Also counted separately: parents with no children listed (`parent_no_children`) and children whose parent is absent (`orphans`). Caution: if lists are filtered or contain residual lines, gaps are structural, documented, not errors.
Hypothetical example (not data): parent HS-4 "6109" = 1,000,000.00; children 610910 = 600,000.00, 610990 = 399,999.00 -> sum 999,999.00; gap 1.00; rg = 0.000001; pass_relative, fail_strict (rounding alone allows 0.015). Another: parent 2,000,000; children sum 1,700,000; rg = 0.15; fail, logged.

### 6.2 Chapter sum versus country total
`sum over HS-2 codes of value = country total (level-0 row)`, same tolerance. Hypothetical: HS-2 sum 5,000,000.00 vs reported 5,000,300.00; rg = 0.00006; pass_relative, fail_strict. If profiling shows the parts of one period split countries by HS range, the comparison must be made after concatenation (it is: the checks run on the resolved release).

```python
# ---- Cell 6.1: hierarchy checks per release (fy, cutoff); memory-safe ----
VAL = WORK / 'validation'
fact_ds = ds.dataset(HARM / 'fact_export', format='parquet', partitioning='hive')
ctot_all = pd.concat([pd.read_parquet(p) for p in HARM.glob('fact_country_total__*.parquet')], ignore_index=True)
A = CFG['tolerance']['abs_per_value']; R = CFG['tolerance']['rel_hier']

def hier_check(rel: pd.DataFrame, ctot: pd.DataFrame):
    """rel: fact rows of ONE release (all levels). ctot: country totals of that release."""
    res = []
    parents = {0: ctot.rename(columns={'value_usd_cum': 'pv'})[['country_iso2', 'pv']].assign(parent='')}
    for L in (2, 4, 6, 8):
        ch = rel[rel.hs_level == L].copy()
        ch['parent'] = ch.hs_code.str[:L - 2] if L > 2 else ''
        s = ch.groupby(['country_iso2', 'parent']).value_usd_cum.agg(csum='sum', n='size').reset_index()
        if L == 2:
            par = parents[0]
        else:
            par = rel[rel.hs_level == L - 2][['country_iso2', 'hs_code', 'value_usd_cum']].rename(
                columns={'hs_code': 'parent', 'value_usd_cum': 'pv'})
        m = par.merge(s, on=['country_iso2', 'parent'], how='outer', indicator=True)
        m['level_parent'] = L - 2
        res.append(m)
    m = pd.concat(res, ignore_index=True)
    both = m[m._merge == 'both'].copy()
    both['gap'] = both.pv - both.csum
    both['rg'] = both.gap.abs() / both.pv.abs().clip(lower=1)
    both['pass_strict'] = both.gap.abs() <= A * (both.n + 1) + 1e-6
    both['pass_rel'] = both.rg <= R
    return both, int((m._merge == 'left_only').sum()), int((m._merge == 'right_only').sum())

hrows, fails = [], []
for fy in sorted(inv[inv.status == 'to_parse'].fy.unique()):
    for cm in range(1, 13):
        t = fact_ds.to_table(filter=(ds.field('fy') == fy) & (ds.field('cutoff') == cm)) if False else None
        # partitions are read directly (hive keys are fy=<label>/cutoff=<MM>)
        p = HARM / 'fact_export' / f'fy={fy}' / f'cutoff={cm:02d}' / 'part-0.parquet'
        if not p.exists(): continue
        rel = pd.read_parquet(p)
        ct = ctot_all[(ctot_all.fy_label == fy) & (ctot_all.cutoff_month == cm)]
        both, n_nochild, n_orphan = hier_check(rel, ct)
        for L, g in both.groupby('level_parent'):
            hrows.append(dict(fy=fy, cutoff=cm, level_parent=L, n=len(g), pass_strict=int(g.pass_strict.sum()),
                              pass_rel=int(g.pass_rel.sum()), median_rg=g.rg.median(), p99_rg=g.rg.quantile(.99)))
        fails.append(both[~both.pass_rel].assign(fy=fy, cutoff=cm).nlargest(50, 'rg'))
        hrows.append(dict(fy=fy, cutoff=cm, level_parent=-1, n=0, parent_no_children=n_nochild, orphan_children=n_orphan))
hier = pd.DataFrame(hrows); fails = pd.concat(fails, ignore_index=True)
hier.to_csv(VAL / 'hier_summary_by_release.csv', index=False); fails.to_csv(VAL / 'fail_hierarchy_top.csv', index=False)
tot = hier[hier.level_parent >= 0].groupby('level_parent')[['n', 'pass_strict', 'pass_rel']].sum()
tot['share_strict'] = tot.pass_strict / tot.n; tot['share_rel'] = tot.pass_rel / tot.n
print(tot)           # report these as MEASURED values; do not write expected values in the paper before running
```
(The two lines with the unused `ds.field` expression are intentionally inert; delete them if the field names differ. The direct partition path is the one used.)

### 6.3 Country totals versus the file `Total` row and the `Country Summary` sheet
(a) `sum over countries of level-0 totals` versus the file's `Total` row (stored as `file_total_row` at parse time): relative difference per file. (b) `Country Summary` is treated as **unreliable until alignment is verified** (it looked misaligned in the inspected file: `AF:AFGHANISTAN` showed the UAE total). The code below tests whether summary labels and values line up with the `Country Details` totals for the same labels, at offsets -3..3. Report the count of misaligned files as a data-quality finding; use the sheet as an oracle only for files where offset 0 matches.
```python
# ---- Cell 6.2: file total + Country Summary alignment test ----
chk = plog.assign(rel_total_gap=lambda d: (d.sum_country_totals - d.file_total_row).abs() / d.file_total_row.abs())
tol_file = 1e-6
print('files with sum(country totals) != Total row (rel > 1e-6):', int((chk.rel_total_gap > tol_file).sum()), 'of', len(chk))

def summary_alignment(row):
    xl = open_book(row.path)
    ss = pick_sheet(xl, CFG['parse']['sheet_summary']); sd = pick_sheet(xl, CFG['parse']['sheet_details'])
    if ss is None: return dict(file_name=row.file_name, summary_found=False)
    lc, vc = CFG['parse']['label_col'], CFG['parse']['value_col']
    # NOTE: summary layout is ASSUMED to be (label, value) in the same columns; inspect it first (profiling cell)
    raw = xl.parse(ss, header=None, dtype=object).iloc[:, [lc, vc]]; raw.columns = [0, 1]
    srec, _, _ = parse_block_sheet(raw, 0, 1)
    sm = srec[srec.hs_level == 0][['country_iso2', 'value_usd']].reset_index(drop=True)
    det = parse_block_sheet(xl.parse(sd, header=None, usecols=[lc, vc], dtype=object).set_axis([0, 1], axis=1), 0, 1)[0]
    dt = det[det.hs_level == 0].set_index('country_iso2').value_usd
    out = dict(file_name=row.file_name, summary_found=True, n_summary=len(sm))
    for k in range(-3, 4):
        v = sm.value_usd.shift(-k)              # pair label i with value i+k
        ok_ = (v - sm.country_iso2.map(dt)).abs() <= 0.01
        out[f'match_off{k:+d}'] = float(ok_.mean())
    return out
# run on a sample first, then all
samp = inv[(inv.status == 'to_parse')].sample(n=min(15, (inv.status == 'to_parse').sum()), random_state=SEED)
sa = pd.DataFrame([summary_alignment(r) for r in samp.itertuples()]); print(sa.to_string())
```
Caveat: the Summary layout is not verified for any file; if `parse_block_sheet` finds no level-0 rows in the Summary sheet, inspect the sheet by eye and write a dedicated reader.

### 6.4 Cross-release consistency within a fiscal year
Cumulative values must be non-decreasing in cutoff month for every key: `cum(m) >= cum(m-1)`. Violations are revisions or errors. Count and list: (a) decreases between consecutive available releases; (b) keys that vanish (present at cutoff m, absent later in the same FY while the later release exists), reported separately because the de-cumulation treats a missing previous as zero. Also compare the same period if two report ids carry it (`rel_diff = |a-b| / mean(a,b)`), taken from the `revisions` table. Hypothetical: cum(Jul-Aug) = 10,000, cum(Jul-Sep) = 9,500 -> period value -500, flagged. Identity check: sum of de-cumulated months for a key whose releases are all present equals its cutoff-12 cumulative value by construction; the test guards against code errors, not data errors.
```python
# ---- Cell 6.3: monotonicity of cumulative values, per FY and level ----
def monotonic_report(fy: str, level: int, tol=0.011):
    parts = []
    for cm in range(1, 13):
        p = HARM / 'fact_export' / f'fy={fy}' / f'cutoff={cm:02d}' / 'part-0.parquet'
        if p.exists():
            d = pd.read_parquet(p, columns=['cutoff_month', 'country_iso2', 'hs_code', 'hs_level', 'value_usd_cum'])
            parts.append(d[d.hs_level == level])
    if len(parts) < 2: return None
    d = pd.concat(parts).sort_values(['country_iso2', 'hs_code', 'cutoff_month'])
    g = d.groupby(['country_iso2', 'hs_code'])
    d['delta'] = g.value_usd_cum.diff()
    d['prev_cut'] = g.cutoff_month.shift(1)
    consec = d.dropna(subset=['delta'])
    viol = consec[consec.delta < -tol]
    last_cut = g.cutoff_month.transform('max'); fy_max = d.cutoff_month.max()
    vanish = d[(last_cut == d.cutoff_month) & (d.cutoff_month < fy_max)]
    return dict(fy=fy, level=level, n_pairs=len(consec), n_decrease=len(viol), share_decrease=len(viol) / max(1, len(consec)),
                n_vanishing_keys=vanish[['country_iso2', 'hs_code']].drop_duplicates().shape[0],
                worst=viol.nsmallest(5, 'delta')[['country_iso2', 'hs_code', 'cutoff_month', 'delta']].to_dict('records'))

mono = [r for fy in sorted(inv[inv.status == 'to_parse'].fy.unique()) for L in (2, 6, 8)
        if (r := monotonic_report(fy, L))]
mono = pd.DataFrame(mono); mono.to_csv(VAL / 'monotonicity.csv', index=False); print(mono.drop(columns='worst'))
```

### 6.5 Year-over-year plausibility
For each country and HS-2 chapter (and optionally HS-6) on annual values: `g = value(t)/value(t-1) - 1`; flag log-ratios beyond the configured quantile or ratios above `max_ratio` with a base above `min_base_usd`. Flags are reviewed manually, not auto-corrected. Known broad shocks (COVID-19 in 2020, disruption in 2024) should appear as broad movements across many series, not as isolated spikes: this is a plausibility reading, not a result.
```python
# ---- Cell 6.4: annual YoY flags and plausibility ----
ann = pd.concat([pd.read_parquet(HARM / 'fact_export' / f'fy={fy}' / 'cutoff=12' / 'part-0.parquet',
                                 columns=['fy_label', 'fy_start_year', 'country_iso2', 'hs_level', 'hs_code', 'value_usd_cum'])
                 for fy in sorted(inv.fy.dropna().unique())
                 if (HARM / 'fact_export' / f'fy={fy}' / 'cutoff=12' / 'part-0.parquet').exists()], ignore_index=True)
ann = ann.rename(columns={'value_usd_cum': 'value_usd'})
O = CFG['outlier']
def yoy(ann_lvl: pd.DataFrame):
    d = ann_lvl.sort_values(['country_iso2', 'hs_code', 'fy_start_year']).copy()
    g = d.groupby(['country_iso2', 'hs_code'])
    d['prev'] = g.value_usd.shift(1); d['prev_year'] = g.fy_start_year.shift(1)
    d = d[(d.prev_year == d.fy_start_year - 1) & (d.prev >= O['min_base_usd']) & (d.value_usd > 0)]
    d['log_ratio'] = np.log(d.value_usd / d.prev)
    q_hi, q_lo = d.log_ratio.quantile(O['log_ratio_q']), d.log_ratio.quantile(1 - O['log_ratio_q'])
    d['flag_yoy_extreme'] = (d.log_ratio.abs() > np.log(O['max_ratio'])) | (d.log_ratio > q_hi) | (d.log_ratio < q_lo)
    return d
y2 = yoy(ann[ann.hs_level == 2]); y6 = yoy(ann[ann.hs_level == 6])
print(y2.groupby('fy_start_year').agg(n=('log_ratio', 'size'), median=('log_ratio', 'median'), share_flag=('flag_yoy_extreme', 'mean')))
y2.to_parquet(VAL / 'yoy_hs2.parquet'); y6.to_parquet(VAL / 'yoy_hs6.parquet')
```

### 6.6 Optional mirror comparison (EXTERNAL data, label as such)
Compare Bangladesh's EPB exports to partner p at HS-6 with partner p's reported imports from Bangladesh (UN Comtrade or BACI; neither is part of this dataset; check licence and access; bulk Comtrade may need a key or a subscription). Differences arise from CIF versus FOB, partner attribution (origin versus last-known destination), re-exports, classification differences and timing, so a large difference is not an EPB error. Fiscal versus calendar years: a July-June FY does not align with a calendar year; the rough check compares FY `t` (July t to June t+1) with the average of calendar years `t` and `t+1`, labelled approximate (an exact comparison needs monthly mirror data). Metric: `rd = |a-b| / ((a+b)/2)` (symmetric relative difference); OECD-style alternative `|a-b|/(a+b)` is half of it. Hypothetical: EPB 100, mirror 130 -> rd = 30/115 = 0.26. Use top partners and top HS-6 only; report median and interquartile range of rd.
```python
# ---- Cell 6.5: mirror comparison (needs a user-supplied extract; columns assumed below) ----
mirror = pd.read_csv(WORK / 'configs' / 'mirror_extract.csv', dtype={'hs6': str})   # year, partner_iso3 (importer), hs6, value_usd
# ASSUMPTION: extract holds partner imports from Bangladesh, HS-6, calendar years, nominal US$, same HS edition handling to be checked
epb6 = ann[ann.hs_level == 6].assign(iso3=lambda d: d.country_iso2.map(iso3_map), hs6=lambda d: d.hs_code)
# approximate calendar alignment: FY t ~ mean(calendar t, calendar t+1)
m = mirror.pivot_table(index=['partner_iso3', 'hs6'], columns='year', values='value_usd', aggfunc='sum').fillna(0)
rows = []
for fy_y in sorted(epb6.fy_start_year.unique()):
    if fy_y not in m.columns or (fy_y + 1) not in m.columns: continue
    mm = ((m[fy_y] + m[fy_y + 1]) / 2).rename('b').reset_index()
    e = epb6[epb6.fy_start_year == fy_y].groupby(['iso3', 'hs6']).value_usd.sum().rename('a').reset_index()
    j = e.merge(mm, left_on=['iso3', 'hs6'], right_on=['partner_iso3', 'hs6'], how='inner')
    j = j[(j.a + j.b) > 0]
    j['rd'] = (j.a - j.b).abs() / ((j.a + j.b) / 2); j['fy_start_year'] = fy_y
    rows.append(j)
mir = pd.concat(rows)
print(mir.groupby('fy_start_year').rd.describe(percentiles=[.25, .5, .75]))
mir.to_parquet(VAL / 'mirror_rd.parquet')
```

### 6.7 Additional checks (cheap, always run)
Primary-key uniqueness (schema test, Cell 5.3); code validity against the edition code list (needs the external WCO list; flag invalid); hierarchy integrity (`flag_orphan` share); country integrity (all ISO2 valid, number of countries per FY); coverage consistency with the coverage matrix; reproducibility (run Steps 3 to 5 twice and compare SHA-256 of outputs; Parquet writes can differ in metadata, so compare after sorting and via a content hash such as `pd.util.hash_pandas_object`).

### 6.8 Report tables and figures for the paper
Tables: T1 file counts by FY and format (inventory); T2 per-file parse checks summary; T3 hierarchy pass rates by level (strict and relative); T4 country-total checks (file Total, Summary alignment counts); T5 cumulative-monotonicity violations by FY; T6 revision/duplicate counts; T7 concordance coverage (value share mapped per FY); T8 mirror rd quantiles (if run). Figures: F1 coverage heatmap (Cell 2.3); F2 pipeline diagram; F3 number of HS-6 and HS-8 codes per FY with edition-boundary candidates (Cell 4.3); F4 distribution of parent-child relative gaps on a log axis (`np.log10(rg[rg>0])`); F5 mirror rd distribution; F6 value share by HS-2 chapter over FYs. All values come from the printed or saved outputs; no value is typed by hand.
```python
# ---- Cell 6.6: figure F4 (relative gaps) ----
f = pd.read_csv(VAL / 'fail_hierarchy_top.csv')
fig, ax = plt.subplots(figsize=(6, 4))
ax.hist(np.log10(f.rg[f.rg > 0]), bins=40); ax.set_xlabel('log10 relative gap (failures above tolerance, top 50 per release)')
ax.set_ylabel('count'); fig.tight_layout(); fig.savefig(VAL / 'fig_rel_gap.png', dpi=200)
```
(For the paper, plot the distribution of *all* gaps; store `rg` for all parent rows if memory allows, else bin per release inside `hier_check`.)

---

## 7. Summary statistics and descriptive outputs

Print (do not state expected values): number of files by FY and extension; rows by FY, cutoff and level; number of distinct countries per FY; distinct HS-2/4/6/8 codes per FY; value coverage mapped to chains per FY; number of flagged rows by flag; coverage by FY of cutoff-12 availability; top destinations and top chapters by annual value (descriptive only; the journal excludes extensive analysis); persistent HS-8 lines count; negative values count.
```python
# ---- Cell 7.1: descriptive statistics for the paper ----
def stats_fy(fy):
    rows = []
    for cm in range(1, 13):
        p = HARM / 'fact_export' / f'fy={fy}' / f'cutoff={cm:02d}' / 'part-0.parquet'
        if not p.exists(): continue
        d = pd.read_parquet(p, columns=['hs_level', 'hs_code', 'country_iso2', 'value_usd_cum', 'flag_negative', 'flag_revised', 'flag_orphan'])
        r = dict(fy=fy, cutoff=cm, n_rows=len(d), n_countries=d.country_iso2.nunique(),
                 n_neg=int(d.flag_negative.sum()), n_revised=int(d.flag_revised.sum()), n_orphan=int(d.flag_orphan.sum()))
        for L in (2, 4, 6, 8):
            r[f'n_codes_hs{L}'] = d[d.hs_level == L].hs_code.nunique(); r[f'rows_hs{L}'] = int((d.hs_level == L).sum())
        rows.append(r)
    return rows
st = pd.DataFrame([r for fy in sorted(inv.fy.dropna().unique()) for r in stats_fy(fy)])
st.to_csv(VAL / 'descriptive_by_release.csv', index=False)
print(st.groupby('fy')[['n_rows', 'n_countries', 'n_codes_hs6', 'n_codes_hs8']].max())
print('total rows in master:', int(st.n_rows.sum()))
top_dest = ann[ann.hs_level == 2].groupby(['fy_start_year', 'country_iso2']).value_usd.sum().groupby(level=0, group_keys=False).nlargest(10)
print(top_dest)
```

---

## 8. Packaging

### 8.1 Contents of `release/`
`README.md`; `LICENSE_DATA` (placeholder: the licence EPB permits, not chosen until the reply; do not assume CC-BY); `LICENSE_CODE` (OSI licence, e.g. MIT or Apache-2.0, for code only); `DATA_NOTICE.md` (EPB source, date accessed, permission statement); `metadata.json` (DataCite-style); `datapackage.json` (Frictionless, optional); `CHECKSUMS.txt`; `DATA_CARD.md`; `CHANGELOG.md`; data files; `validation/` reports; `code/` and `configs/`. If `release.scope` is `derived`, filter before writing (Cell 8.1); if `code_only`, copy only code, configs, dictionary and validation summaries.

### 8.2 Write release data files, checksums, metadata
```python
# ---- Cell 8.1: assemble release files (scope-aware), checksums, metadata ----
REL = WORK / 'release'; (REL / 'data').mkdir(parents=True, exist_ok=True)
VER = CFG['release']['version']; PFX = f'bd_epb_export_panel_v{VER}'
scope = CFG['release']['scope']
assert scope in ('full', 'derived', 'code_only'), scope

def scope_filter(d: pd.DataFrame) -> pd.DataFrame:
    if scope == 'full': return d
    if scope == 'derived':                        # example: HS-6 and above, July-June releases only (adjust to EPB's answer)
        return d[(d.hs_level <= 6) & (d.cutoff_month == 12)]
    return d.iloc[0:0]

if scope != 'code_only':
    for fy in sorted(inv.fy.dropna().unique()):
        parts = [pd.read_parquet(p) for p in sorted((HARM / 'fact_export' / f'fy={fy}').glob('cutoff=*/part-0.parquet'))]
        if not parts: continue
        d = scope_filter(pd.concat(parts, ignore_index=True))
        if len(d): d.to_parquet(REL / 'data' / f'{PFX}_fact_export_fy{fy}.parquet', index=False, compression='snappy')
    for name in ['dim_country', 'dim_hs', 'dim_period']:
        pass
    dim_hs.to_csv(REL / 'data' / f'{PFX}_dim_hs.csv.gz', index=False, encoding='utf-8')
    dim_period.to_csv(REL / 'data' / f'{PFX}_dim_period.csv', index=False, encoding='utf-8')
    dim_c.to_csv(REL / 'data' / f'{PFX}_dim_country.csv', index=False, encoding='utf-8')
    ann.to_csv(REL / 'data' / f'{PFX}_fact_export_annual.csv.gz', index=False, encoding='utf-8')
    inv.drop(columns=['path', 'mtime']).to_csv(REL / 'data' / f'{PFX}_file_inventory.csv', index=False, encoding='utf-8')

# validation reports are copied for every scope (check that aggregated validation statistics may be published)
for f in VAL.glob('*.csv'): shutil.copy(f, REL / f.name)

# checksums
def write_checksums(root: Path, out='CHECKSUMS.txt'):
    lines = []
    for p in sorted(root.rglob('*')):
        if p.is_file() and p.name != out:
            lines.append(f'{sha256(p)}  {p.relative_to(root).as_posix()}')
    (root / out).write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return len(lines)

# DataCite-style metadata (fill every TODO before deposit; nothing here is a confirmed fact)
meta = {
  'titles': [{'title': "A Harmonized Country-by-Product Panel of Bangladesh's Merchandise Exports (HS-2 to HS-8, FY2010-11 to FY2025-26)"}],
  'creators': [{'name': 'TODO surname, given name', 'affiliation': 'TODO', 'nameIdentifiers': 'TODO ORCID'}],
  'publisher': 'TODO repository (Zenodo/Figshare/Dataverse/Mendeley Data)',
  'publicationYear': 'TODO',
  'resourceType': {'resourceTypeGeneral': 'Dataset'},
  'version': VER,
  'descriptions': [{'descriptionType': 'Abstract', 'description': 'TODO (derived from the paper abstract)'},
                   {'descriptionType': 'Methods', 'description': 'Parsed from Export Promotion Bureau Bangladesh country-wise export files; see README and code.'}],
  'subjects': [{'subject': 'international trade'}, {'subject': 'Harmonized System'}, {'subject': 'Bangladesh'}],
  'dates': [{'date': 'TODO date raw files accessed', 'dateType': 'Collected'}, {'date': 'TODO', 'dateType': 'Issued'}],
  'rightsList': [{'rights': 'TODO: licence confirmed by EPB (UNCONFIRMED at planning time)', 'rightsURI': 'TODO'}],
  'relatedIdentifiers': [{'relatedIdentifier': 'TODO code repository DOI', 'relationType': 'IsSupplementedBy'},
                         {'relatedIdentifier': 'TODO article DOI', 'relationType': 'IsDocumentedBy'}],
  'geoLocations': [{'geoLocationPlace': 'Bangladesh'}],
  'sizes': [], 'formats': ['application/vnd.apache.parquet', 'text/csv'],
  'sources': 'Export Promotion Bureau (Bangladesh), Country-Wise Export Goods files (permission status: see DATA_NOTICE.md)',
  'release_scope': scope,
}
meta['sizes'] = [f'{p.stat().st_size} bytes: {p.name}' for p in sorted((REL / 'data').glob('*'))]
(REL / 'metadata.json').write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding='utf-8')
```
README skeleton (write as `README.md`, complete after the run): purpose; source and access date; coverage (print from `descriptive_by_release.csv`); file list; schema and pointer to the dictionary (Section 5.5); known issues (partial FY2026-27; missing periods in FY2013-14 and FY2022-23 as found in the folder; unreliable `Country Summary`; HS edition assumptions); how zero and absent are represented; how to choose annual versus cumulative versus de-cumulated values; citation; licence and permission statement; contact.
Data card (`DATA_CARD.md`): motivation, composition, collection process, preprocessing steps (list of Steps 3 to 5 with config hashes), uses and non-uses (not an official statistic; no re-export or mirror adjustment), maintenance and versioning.

### 8.3 Optional Frictionless data package
```python
# ---- Cell 8.2: frictionless data package (optional; skip if the library is unavailable) ----
try:
    from frictionless import Package, describe
    pkg = Package.describe(str(REL / 'data' / '*.csv'))          # CSV resources only (Parquet is not described by frictionless)
    pkg.title = meta['titles'][0]['title']; pkg.version = VER
    pkg.to_json(str(REL / 'datapackage.json'))
    rep = pkg.validate(); print('datapackage valid:', rep.valid)
except Exception as e:
    print('frictionless step skipped:', repr(e))
n = write_checksums(REL); print('checksummed files:', n)
```

### 8.4 Repository deposit options (verify each repository's current terms and the journal's list before choosing)
Zenodo (DOI, versioning, general-purpose), Figshare, Harvard Dataverse, Mendeley Data. Scientific Data expects a public, community-recognised repository (private reviewer link allowed before publication, per search summaries); Data in Brief names Mendeley Data as a generalist option and prefers specialised repositories. Checks before deposit: file-size limits per file and per record, licence options compatible with EPB's answer, whether the repository accepts restricted-access records, DOI reservation for the manuscript, a private reviewer URL. Deposit order: reserve DOI, upload files, add metadata, keep unpublished until the manuscript is submitted.

### 8.5 Code repository layout, tests, CI, reproducibility record
```
epb_panel/
  README.md  LICENSE  DATA_NOTICE.md  CHANGELOG.md  environment.yml  requirements.lock.txt  Makefile
  configs/ config.yaml month_map.csv country_overrides.csv hs_edition_by_fy.csv layouts.yaml
  src/ inventory.py parse.py clean.py harmonise.py validate.py package.py
  notebooks/ 00_setup.ipynb ... 07_package.ipynb
  tests/ test_month_map.py test_parser.py test_schema.py
  .github/workflows/tests.yml     # runs pytest on synthetic fixtures; raw data never in CI
  .gitignore                      # data/raw/, interim/, harmonised/, release/data/
```
Export the notebook cells into `src/` modules once they run. Minimal tests (synthetic workbook, no EPB data):
```python
# tests/test_parser.py (untested - run the profiling cells first)
import pandas as pd, numpy as np, openpyxl, tempfile, os
from src.parse import parse_block_sheet, norm, month_lookup, parse_period

def test_state_machine_optional_space_and_leading_zero():
    rows = [('Value US$', None), (None, 'AE:UNITED ARAB EMIRATES'), (None, None),
            ('AE: UNITED ARAB EMIRATES', 1000.0), ('03:Fish', 600.0), ('0306:Crustaceans', 600.0),
            ('03061700:Other shrimps', 600.0), ('62: Apparel', 400.0), ('Total', 1000.0)]
    df, rej, tot = parse_block_sheet(pd.DataFrame(rows), 0, 1)
    assert tot == 1000.0 and df.hs_level.tolist() == [0, 2, 4, 8, 2]
    assert df.loc[df.hs_level == 8, 'hs_code'].iloc[0] == '03061700'
    assert len(rej) >= 2                      # title and pivot artefact rows are logged, not lost

def test_month_variants():
    assert month_lookup('জানুয়ারী') == month_lookup('জানুয়ারি') == 1
    assert month_lookup('ফ্রেবুয়ারি') == month_lookup('ফেব্রুয়ারি') == 2
    assert parse_period('জুলাই-অক্টোবর')['cutoff_month'] == 4
    assert parse_period('July-April')['cutoff_month'] == 10
```
Reproducibility record: `config.yaml` (with seed and tolerances), `requirements.lock.txt` (from `pip freeze`), `python --version`, Colab runtime info, SHA-256 of every raw file (`file_inventory.csv`) and every output (`CHECKSUMS.txt`), the git commit of the code at release, and a rebuild instruction in README. Rebuild test: re-run from raw in a fresh runtime and compare content hashes of the outputs (Section 6.7).
```python
# ---- Cell 8.3: environment record ----
rec = dict(python=sys.version, platform=platform.platform(), seed=SEED, config=CFG,
           packages={m: getattr(__import__(m), '__version__', '?') for m in ['pandas', 'numpy', 'pyarrow', 'openpyxl', 'xlrd', 'pandera', 'pycountry', 'yaml']},
           built_utc=pd.Timestamp.utcnow().isoformat())
(REL / 'reproducibility_record.json').write_text(json.dumps(rec, indent=2, default=str), encoding='utf-8')
subprocess.run('pip freeze > ' + str(WORK / 'configs' / 'requirements.lock.txt'), shell=True)
write_checksums(REL)
sync(WORK / 'release', DRIVE / 'release'); sync(WORK / 'validation', DRIVE / 'validation'); sync(WORK / 'configs', DRIVE / 'configs')
```

---

## 9. Optional modelling views (derived from the release; no training here)

These are convenience tables for users. They are built from `fact_export_annual` and `fact_export_monthly` only, are labelled derived, and carry the flags through. Nothing in them is imputed unless the option says so.

| View | Grain | Schema | Notes |
|---|---|---|---|
| `view_annual_product_panel` | country x HS-6 x FY (cutoff 12) | country_iso2, hs6, hs6_chain_id, fy_start_year, value_usd, flags | absent = no row; `zero_fill=True` helper for users; HS-6 only |
| `view_country_chapter_matrix` | FY x country x HS-2 | wide: one column per chapter `ch_01..ch_97`, values US$ | sparse; missing is NaN in the view, documented |
| `view_hierarchy_monthly` | month x country x HS level (2, 4, 6) | fy_label, cal_month, country_iso2, hs_code, value_usd_period, flag_negative_period | only where consecutive releases exist (Paper 7 links here) |
| `view_country_totals` | FY x cutoff x country | value_usd_cum | from `fact_country_total` |

```python
# ---- Cell 9.1: build views ----
VW = REL / 'views'; VW.mkdir(exist_ok=True)
a6 = ann[ann.hs_level == 6].rename(columns={'hs_code': 'hs6'})
a6.to_parquet(VW / f'{PFX}_view_annual_product_panel.parquet', index=False)
a2 = ann[ann.hs_level == 2].assign(ch=lambda d: 'ch_' + d.hs_code)
mat = a2.pivot_table(index=['fy_start_year', 'country_iso2'], columns='ch', values='value_usd', aggfunc='sum')
mat.reset_index().to_parquet(VW / f'{PFX}_view_country_chapter_matrix.parquet', index=False)

def zero_fill_panel(df, idx=('country_iso2', 'hs6'), t='fy_start_year', v='value_usd'):
    """USER HELPER (not in the release): full grid with zeros for absent keys. Documents the zero-vs-absent assumption."""
    full = pd.MultiIndex.from_product([df[c].unique() for c in idx] + [sorted(df[t].unique())], names=list(idx) + [t])
    return df.set_index(list(idx) + [t])[v].reindex(full, fill_value=0.0).reset_index()

for fy in sorted(inv.fy.dropna().unique()):
    parts = [pd.read_parquet(p, columns=['fy_label', 'cutoff_month', 'country_iso2', 'hs_level', 'hs_code', 'value_usd_cum'])
             for p in sorted((HARM / 'fact_export' / f'fy={fy}').glob('cutoff=*/part-0.parquet'))]
    if len(parts) < 2: continue
    d = pd.concat(parts); d = d[d.hs_level.isin([2, 4, 6])]
    decumulate(d).to_parquet(VW / f'{PFX}_view_monthly_fy{fy}.parquet', index=False)
```
Usage notes to include in the README for these views: July-June definition and calendar conversion caveat; HS-6 chain ids for cross-edition continuity; HS-8 lines are not harmonised; negative de-cumulated values are revision signals; train/test splitting is the user's responsibility (time-based splits are the recommended practice in the collection plan).

---

## 10. Definition of done and Colab runbook

### 10.1 Definition-of-done checklist (before manuscript writing)
- [ ] EPB written reply (or documented no-reply) recorded; `release.scope` set; repository visibility recorded and acted on.
- [ ] Colab environment runs; versions pinned from a real `pip freeze`.
- [ ] `file_inventory.csv`, `coverage_matrix.csv`, `anomalies.csv`, heatmap written; every file parsed or logged as an anomaly; the `.jpg` excluded.
- [ ] One `.xls` and one `.xlsx` profiled; decision table (2.5) answered for the actual findings; layout signatures reviewed.
- [ ] Canonical source (Details vs 8 Digit) decided with measured agreement; rounding tolerance documented.
- [ ] Release rule for repeated releases/parts decided from the overlap diagnostic and documented; conflicting-key counts recorded.
- [ ] Country harmonisation reviewed by hand (`country_overrides.csv`); non-country rows listed.
- [ ] HS-edition boundaries decided from evidence; concordance built (or its absence documented) with per-FY mapped value share.
- [ ] Schema test passes on all partitions; primary key unique.
- [ ] Validation suite run (6.1 to 6.7); failures listed with causes; `Country Summary` alignment findings recorded.
- [ ] Descriptive statistics produced; all numbers in the paper traceable to saved outputs.
- [ ] Release package built: README, licence placeholder replaced by the confirmed licence, metadata, data card, checksums, reproducibility record.
- [ ] Clean-runtime rebuild matches content hashes.
- [ ] Repository chosen (journal-compatible), DOI reserved, private reviewer link prepared.

### 10.2 Runbook: ordered notebooks and cells
| Notebook | Cells | Purpose | RAM / time (guess, not measured) | Failure handling |
|---|---|---|---|---|
| `00_setup` | 1.3 | mount, layout, installs, config | low / minutes | if Drive mount fails, reconnect runtime and rerun |
| `01_inventory` | 2.2 to 2.3 | inventory, coverage | low / minutes (hashing 421 MB) | unmapped month label: extend `MONTH_VARIANTS`, rerun |
| `02_profile` | 2.4 | profile one .xls and one .xlsx; signatures | low / minutes | fill the decision table; update `layouts` before parsing |
| `03_parse` | 3.1 to 3.3 | parse all files to per-file Parquet | moderate; the largest sheets drive RAM / long (FY2015-16 last) | resumable: rerun the loop; errors listed in `parse_log.csv`; if the session dies, restore `interim/` from Drive |
| `04_clean_harmonise` | 4.1 to 4.5, 5.1 | resolve releases, countries, HS, write panel | one FY at a time to stay within about 12 GB | process per FY; if a FY exceeds RAM, process per cutoff or per `hs_level` |
| `05_validate` | 5.3, 6.1 to 6.6, 7.1 | schema and validation, statistics, figures | moderate | validate per partition; save results incrementally |
| `06_package` | 8.1 to 8.3, 9.1 | release, views, checksums, metadata | low-moderate | rerun is idempotent; rebuild `CHECKSUMS.txt` last |

Cross-cutting failure handling: Colab free runtimes disconnect and the local disk is wiped, so each notebook starts by restoring its inputs from Drive and ends by syncing outputs to Drive; never rely on the ephemeral disk across sessions. If a parse error appears for a file group (same layout signature), fix the parser per signature rather than by file. If validation shows widespread parent-child gaps, first suspect parsing (regex, split parts), then the source.

---

## 11. Risks and assumptions

| Assumption | How to test | Fallback |
|---|---|---|
| EPB allows redistribution | written reply (Step 1.1) | derived release, code-only release, other journal route |
| Raw files in the GitHub repository are not public (unchecked) | `gh repo view ... --json visibility` | make private or remove files; history rewrite with advice |
| `.xls` files share the .xlsx sheet names and A:B layout | profiling cell 2.4, layout signatures | per-signature layout config; LibreOffice headless conversion to .xlsx |
| `.xls` 65,536-row limit forces splits (FY2015-16 parts) | check nrows == 65536 and part overlap diagnostic | treat parts as splits; verify totals after concatenation |
| `Country Details` is the best canonical source | 8 Digit agreement within 0.0051 per line | use 8 Digit for HS-8 values and Details for the hierarchy |
| Latest report id wins for repeated releases | id order vs content/dates; overlap diagnostic; EPB portal | file-level rule; or keep all versions in `revisions` and release the earliest |
| Parts `_01.._06` are splits of one report | disjoint keys; sum of part totals vs period total | de-duplicate by overlap rule |
| Filename period labels are all mappable and July-start | `period_status` column; unmapped list | extend map; flag non-July starts and exclude from the cumulative chain |
| Level = code length; label format `CODE: description` holds for all files | reject reason counts; per-file `n_rejects` | per-layout regexes |
| `Country Summary` is unreliable (misaligned in one file) | alignment test 6.3 | exclude from validation; report as a data-quality finding |
| ISO2 codes are valid and stable; non-country entries exist | `dim_country` review; `pycountry` lookup | manual overrides; separate `aggregate_rows` |
| HS editions HS2012/HS2017/HS2022 apply by FY | boundary evidence (Cell 4.3); tariff documents | keep source codes; HS-6 chains only where the edition is confirmed; flag the rest |
| Values are nominal US$ on one basis in all years | sheet headings in `.xls` and `.xlsx`; EPB notes | state the basis as "as released"; add a note per FY if it changes |
| Cumulative values are non-decreasing | Cell 6.3 | flag and report; do not correct |
| Key absent in the previous release means zero cumulative | counts of vanishing and appearing keys | report separately; do not release de-cumulated values for affected keys |
| Folder holds all EPB releases (FY2013-14, FY2022-23 look sparse) | EPB portal check | document missing periods; do not reconstruct |
| Free Colab RAM (about 12 GB) is enough | memory check per FY | split by cutoff or level; use pyarrow datasets; smaller dtypes |
| Tolerances (1e-3 relative; 0.005 per value rounding) are appropriate | distribution of gaps after the first run | tune and document; keep strict and relative pass rates |
| Mirror data licence permits comparison and publishing statistics | licence reading | skip the mirror comparison (optional in the paper) |
