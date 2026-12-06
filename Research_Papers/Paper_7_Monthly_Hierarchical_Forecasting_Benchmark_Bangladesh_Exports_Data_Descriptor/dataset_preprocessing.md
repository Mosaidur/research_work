# Dataset Preprocessing Plan (Google Colab): from raw EPB files to a benchmark-ready dataset

Paper 7: *A Monthly Hierarchical Forecasting Benchmark for Bangladesh's Exports: De-cumulated Country-by-HS Series with Release Vintages and Baseline Results.*

Companion to `implementation_plan.md`, `research_plan.md` (this folder) and `C:\Resreach\IMPLEMENTATION_PLAN.md`. Written 6 December 2026. End state: benchmark files ready for the baseline models; **no model is trained here.**

## Conventions and epistemic status (read first)

- **Verified facts about the raw data** (the only things not labelled ASSUMPTION): 230 files in `data\raw` (131 .xls binary, 98 .xlsx, 1 .jpg screenshot to exclude), about 421 MB; the file-name pattern `<FY short>_<FY long>[-](<period>)_r<report id>_<NN part>_Country_Wise_Export_Goods[...]`; Bengali month names with spelling variants (জানুয়ারী/জানুয়ারি, ফ্রেবুয়ারি/ফেব্রুয়ারি, stray '্', trailing '-', a few English such as 'July-April'); files per fiscal year (FY2010-11: 1; 2011-12: 12; 2012-13: 12; 2013-14: 1; 2014-15: 12; 2015-16: 72 = 12 periods x 6 parts; 2016-17: 12; 2017-18: 12; 2018-19: 13; 2019-20: 12; 2020-21: 12; 2021-22: 12; 2022-23: 5; 2023-24: 12; 2024-25: 12; 2025-26: 13; 2026-27: 4); .xls up to FY2018-19 and .xlsx after; releases are cumulative July-start. One .xlsx (2017-18 Jul-Oct, r167_01) was inspected in detail: sheets `Country Details` (28,658 rows, columns A:B, A1 = 'Value US$', B3 pivot-artefact header string such as 'AE:UNITED ARAB EMIRATES', data from row 4: country row then HS 2/4/6/8 rows, last row 'Total'), `Country Summary` (183 rows, looks misaligned, unreliable), `2 Digit`, `4 Digit`, `6 Digit`, `8 Digit`; labels 'CODE: description' with inconsistent spacing after the colon; 'Country Details' rounded to 2 decimals, '8 Digit' unrounded.
- **Everything else is an ASSUMPTION** and is labelled so: the older .xls layout, the meaning of r-numbers and parts `_01.._06`, whether true revisions of the same period exist, HS edition per year, quantity fields, aggregates among countries, the number of recoverable months.
- **No code has been executed.** Every code block is labelled *untested - run the profiling cells first*. Blocks contain asserts and prints so that failures are loud. **No results are claimed.** Worked examples are hypothetical. Numbers called "proposal" are design proposals, not findings.
- Steps marked **[shared with Paper 6 (same code)]** are implemented once in the shared package and reused by Paper 6 (annual harmonised panel). Paper 6 owns the parser, cleaning and the HS concordance; this paper adds de-cumulation, vintages, hierarchy and the benchmark protocol.

---

## 0. Purpose, inputs, outputs, flow

**Purpose.** Turn 229 cumulative EPB country-wise export workbooks (plus the .jpg to exclude) into (a) a monthly series for every fiscal year with a recoverable cumulative chain, (b) a vintage table, (c) a country x HS hierarchy with a summing matrix, (d) frozen train/validation/test files and metadata that any baseline can read.

**Inputs.** `raw/` (230 files, read-only), `configs/` (month map, country map, optional HS concordance from Paper 6), this plan's `config.yaml`.

**Outputs (details in Section 9).**

| Folder | Main files |
|---|---|
| `interim/` | `inventory.parquet`, `parsed/*.parquet` (one per source file), `parse_validation.csv`, `cumulative_canonical.parquet` |
| `monthly/` | `monthly_long.parquet`, `aggregates_2month.parquet`, `fy_qualification.csv`, `recovery_report.csv` |
| `vintages/` | `vintages_long.parquet`, `revision_stats.csv`, `vintage_kind.txt` |
| `hierarchy/` | `S_core.npz` + `S_core_index.csv`, `S_deep.npz` + index, `series_metadata.parquet`, `coherence_report.csv` |
| `benchmark/` | `core_all_levels.parquet`, `train.parquet`, `valid.parquet`, `test.parquet`, `eval_origins.parquet`, `realtime_snapshots.parquet`, `splits.json`, `scales_train.parquet`, baseline-input adapters |
| `reports/` | coverage matrix, qualification table, profiling output, data hash manifest |

**Flow.**

```
raw/*.xls, *.xlsx  (cumulative, July-start, Bengali labels)          [.jpg excluded]
        |  Section 2: inventory, month map, coverage FY x cut-off, split-vs-revision test
        v
interim/parsed/*.parquet   long table, one row per (file, country, hs level, code)   [shared with Paper 6]
        |  Section 4: cleaning, release resolution, country/HS hygiene                [shared with Paper 6]
        v
interim/cumulative_canonical.parquet   (fy, k, series) cumulative US$ per canonical release
        |  Section 5: de-cumulation  m_k = C_k - C_{k-1}, flags, recovery test
        v
monthly/monthly_long.parquet  --------------+--> Section 6: vintages/vintages_long.parquet
        |                                   |
        |  Section 7: series selection, hierarchy, S, metadata
        v
hierarchy/S_*.npz, series_metadata.parquet
        |  Section 8: horizons, rolling-origin splits, leakage rules, adapters
        v
benchmark/train|valid|test.parquet, eval_origins, realtime_snapshots   --> baselines (not in this plan)
```

---

## 1. Permission gate and Colab setup

### 1.1 GATE: redistribution rights (go/no-go, before any release step)

Processing for private research can proceed; **publishing the derived data cannot** until this gate is cleared. Facts: no EPB terms of use found; data.gov.bd licence "not specified"; the raw files are already in the author's GitHub repository (visibility unchecked).

Checklist (author actions; none done here):

1. Check repository visibility (GitHub: Settings; or `gh repo view --json visibility` on the author's PC). If public and the licence is unclear, set it to private until the gate is cleared; removing raw files from history needs proper tooling and a backup first.
2. Read the EPB site footer/disclaimer pages; write to EPB (and, if needed, the Ministry of Commerce) asking whether derived monthly series and the hierarchy may be redistributed under an open licence with attribution, whether raw file redistribution is allowed, and for a preferred citation. Keep the reply.
3. Record the decision with date and evidence in `DECISIONS.md`.

| Outcome | What happens in this plan |
|---|---|
| A. Redistribution allowed | Run Sections 1-9 in full; package everything including HS-8 values (Section 9.5). |
| B. Only aggregated/derived data allowed | Run in full privately; at packaging, release only levels permitted (for example Total, Country, HS-2, Country x HS-2, HS-4), withhold raw files and fine HS-8 values (`release_levels` in `config.yaml`). |
| C. Not allowed or no reply in about 4 weeks | Release code, schema, checksums and a "rebuild from user-downloaded EPB files" script only; re-scope to a forecasting paper with protocol (consistent with `implementation_plan.md`), since Scientific Data needs public availability on acceptance (per earlier search extracts). |

A cell at the top of every notebook prints the recorded gate status from `configs/config.yaml` and refuses to run Section 9 packaging cells unless `gate_status` is `A` or `B`.

### 1.2 Drive layout

```
MyDrive/epb_bench/
  raw/         (upload here; never edited)
  interim/     (parsed/, cumulative_canonical.parquet, reports of parsing)
  monthly/
  hierarchy/
  vintages/
  benchmark/
  reports/
  code/        (epbbench/*.py copied from the shared package, or notebooks)
  configs/     (config.yaml, month_map.csv, country_map.csv, hs_concordance_hs6.csv from Paper 6)
```

### 1.3 Upload route (not via Git)

- Upload the 230 files (or only the 229 data files) with the Google Drive web "Upload folder" or Drive for desktop, **not** by cloning the GitHub repository (it is large and visibility is unchecked).
- Caution (ASSUMPTION to check): zipping Bengali-named files with Windows PowerShell 5.1 `Compress-Archive` can mangle non-ASCII names; prefer folder upload or a UTF-8-aware tool (for example 7-Zip with UTF-8 names). After upload, verify the count (230) and compare SHA-256 values against a local list made with `Get-FileHash -Algorithm SHA256` (done by the author on the PC); mismatches are listed by the cell in 2.1.
- Normalise file names to Unicode NFC when reading (cell 2.2); never rename the raw files.

### 1.4 Colab setup cells (untested - run the profiling cells first)

```python
# Cell 1.A  - mount Drive, paths, seeds, config
from google.colab import drive
drive.mount('/content/drive')

import os, sys, json, random, hashlib, shutil, re, unicodedata, difflib, time, platform
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path('/content/drive/MyDrive/epb_bench')
P = {k: ROOT / k for k in
     ['raw','interim','monthly','hierarchy','vintages','benchmark','reports','code','configs']}
for p in P.values():
    p.mkdir(parents=True, exist_ok=True)
(P['interim'] / 'parsed').mkdir(exist_ok=True)

SEED = 42                       # proposal; recorded in config.yaml
random.seed(SEED); np.random.seed(SEED)
os.environ['PYTHONHASHSEED'] = str(SEED)   # only fully effective for new processes; recorded anyway

CFG = dict(
    seed=SEED,
    gate_status='UNKNOWN',      # set to A, B or C after Section 1.1 (author decision)
    tol_usd=0.011,              # ASSUMPTION: Country Details rounded to 2 decimals -> diff error up to 0.01
    part_mode='unknown',        # set to 'split' | 'revision' | 'duplicate' after Section 2.5
    horizons=[1, 3, 6, 12],     # proposal
    season=12,
    val_months=12,              # proposal
    test_months=24,             # proposal
    origin_step=3,              # proposal: a forecast origin every 3 months
    topN_countries=20,          # proposal
    topM_chapters=20,           # proposal
    sparse_min_nonzero=12,      # proposal
    sparse_per_class=250,       # proposal
    sparse_min_observed_share=0.9,  # proposal
    adi_cut=1.32, cv2_cut=0.49,     # general knowledge (Syntetos-Boylan-Croston style); VERIFY source
    realtime_lag=12,            # proposal, months after which latest vintage is used
    outlier_z=6.0,              # proposal, flag only
)
print('Gate status:', CFG['gate_status'])
print(platform.python_version(), pd.__version__, np.__version__)
```

```python
# Cell 1.B  - packages (untested). Colab already has pandas/numpy; install the rest.
# Do NOT pin to versions invented here: run once, then freeze what actually worked.
%pip install -q xlrd openpyxl pyarrow scipy statsmodels statsforecast hierarchicalforecast lightgbm matplotlib pycountry tqdm pyyaml
import importlib
for m in ['xlrd','openpyxl','pyarrow','scipy','statsmodels','statsforecast','hierarchicalforecast','lightgbm','matplotlib','pycountry','tqdm','yaml']:
    mod = importlib.import_module(m)
    print(f'{m:22s}', getattr(mod, '__version__', '?'))
import xlrd
assert int(xlrd.__version__.split('.')[0]) >= 2, 'xlrd>=2 reads .xls only, which is what we need'
```

```python
# Cell 1.C  - freeze environment and snapshot config (re-run at the end of every notebook)
import subprocess, yaml
freeze = subprocess.run([sys.executable, '-m', 'pip', 'freeze'], capture_output=True, text=True).stdout
(P['reports'] / 'requirements_lock.txt').write_text(freeze, encoding='utf-8')
(P['configs'] / 'config.yaml').write_text(yaml.safe_dump(CFG, sort_keys=True), encoding='utf-8')
```

**Pinning.** The lock file is the pin: a later session installs from `requirements_lock.txt` (`%pip install -r`). Pin Python version as printed by Cell 1.A; Colab images change over time, so record the date.

**Seeds.** One seed in `config.yaml`; sampling steps use `np.random.default_rng(CFG['seed'])` explicitly (never the global state).

**Checkpointing.** Every long step writes a Parquet per unit (per file, per fiscal year) to Drive via a temp file then rename; a step skips units whose output exists (unless `FORCE=True`). The Colab disk is ephemeral: for speed copy `raw/` once per session to `/content/raw_local` and read from there; write outputs to Drive.

```python
# Cell 1.D  - helpers: atomic parquet write, local copy of raw
def write_parquet_atomic(df, path):
    path = Path(path); tmp = path.with_suffix(path.suffix + '.tmp')
    df.to_parquet(tmp, index=False); tmp.replace(path)

RAW_LOCAL = Path('/content/raw_local')
if not RAW_LOCAL.exists():
    shutil.copytree(P['raw'], RAW_LOCAL)        # about 421 MB; a few minutes (guess)
print(len(list(RAW_LOCAL.iterdir())), 'files in local raw copy (expect 230)')
```

---

## 2. File inventory and the "which fiscal years qualify" rule

### 2.1 Inventory from file names (what / why)

What: one row per file with fiscal year, normalised period, cut-off index (1 = July ... 12 = June), report id, part, extension, size, SHA-256 and a magic-byte sniff. Why: the monthly series exist only where a chain of cut-offs exists, and the file name is the only information available before parsing. The magic-byte sniff protects against an `.xls` that is really HTML or `.xlsx` (ASSUMPTION: the extension is honest).

### 2.2 Month map and inventory code (untested - run the profiling cells first)

The Bengali spellings below are typed from the verified variants listed above plus common forms; **treat the map as ASSUMPTION** and complete it from the "unparsed labels" report that the cell prints (fuzzy matching is a safety net, and every fuzzy hit is flagged).

```python
# Cell 2.A  - month normalisation (untested - run the profiling cells first)
BN_MONTHS = {
    'জুলাই':7, 'আগস্ট':8, 'আগষ্ট':8, 'সেপ্টেম্বর':9, 'অক্টোবর':10, 'নভেম্বর':11, 'ডিসেম্বর':12,
    'জানুয়ারী':1, 'জানুয়ারি':1, 'ফেব্রুয়ারি':2, 'ফেব্রুয়ারী':2, 'ফ্রেবুয়ারি':2, 'ফ্রেবুয়ারী':2,
    'মার্চ':3, 'এপ্রিল':4, 'মে':5, 'জুন':6,
}
EN_MONTHS = {'jul':7,'july':7,'aug':8,'august':8,'sep':9,'sept':9,'september':9,'oct':10,'october':10,
             'nov':11,'november':11,'dec':12,'december':12,'jan':1,'january':1,'feb':2,'february':2,
             'mar':3,'march':3,'apr':4,'april':4,'may':5,'jun':6,'june':6}
ZW = dict.fromkeys(map(ord, '\u200c\u200d\u200b\ufeff'), None)   # zero-width chars

def clean_token(t):
    t = unicodedata.normalize('NFC', t).translate(ZW).strip()
    t = t.strip('-').strip()
    t = t.rstrip('\u09cd')            # stray trailing virama (hasanta) variant
    return t

ALL_KEYS = list(BN_MONTHS) + list(EN_MONTHS)

def token_to_month(tok):
    """Return (month_number or None, how) with how in {'exact','fuzzy','none'}."""
    t = clean_token(tok)
    if t in BN_MONTHS:            return BN_MONTHS[t], 'exact'
    if t.lower() in EN_MONTHS:    return EN_MONTHS[t.lower()], 'exact'
    cand = difflib.get_close_matches(t.lower() if t.isascii() else t, ALL_KEYS, n=1, cutoff=0.75)
    if cand:
        k = cand[0]
        return (BN_MONTHS.get(k) or EN_MONTHS.get(k)), 'fuzzy'
    return None, 'none'

def fiscal_index(cal_month):          # Jul=1 ... Jun=12
    return (cal_month - 7) % 12 + 1

def parse_period(label):
    toks = [x for x in re.split(r'\s*[-\u2013\u2014]\s*', unicodedata.normalize('NFC', label)) if clean_token(x)]
    if not toks:
        return dict(first_m=None, last_m=None, cutoff_k=None, flags=['empty_period'])
    (m1, h1), (m2, h2) = token_to_month(toks[0]), token_to_month(toks[-1])
    flags = []
    if m1 is None or m2 is None: flags.append('unparsed_month')
    if 'fuzzy' in (h1, h2):      flags.append('fuzzy_month')
    k = fiscal_index(m2) if m2 else None
    if m1 is not None and m1 != 7: flags.append('not_july_start')
    return dict(first_m=m1, last_m=m2, cutoff_k=k, flags=flags)

FN_RE = re.compile(
    r'^(?P<fy_short>\d{4}-\d{2})_(?P<fy_long>\d{4}-\d{4})-?\s*\((?P<period>[^)]*)\)_r(?P<rid>\d+)_(?P<part>\d+)'
    r'_Country_Wise_Export_Goods(?P<tail>.*)\.(?P<ext>xlsx?|XLSX?)$')

def sniff(path):
    with open(path, 'rb') as f: b = f.read(8)
    if b[:4] == b'\xd0\xcf\x11\xe0': return 'ole2_xls'
    if b[:2] == b'PK':              return 'zip_xlsx'
    if b[:1] == b'<':               return 'html_or_xml'
    return 'other'

def sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for blk in iter(lambda: f.read(chunk), b''): h.update(blk)
    return h.hexdigest()

rows = []
for p in sorted(RAW_LOCAL.iterdir()):
    name = unicodedata.normalize('NFC', p.name)
    r = dict(file_name=p.name, name_nfc=name, ext=p.suffix.lower(), size_bytes=p.stat().st_size)
    if p.suffix.lower() not in ('.xls', '.xlsx'):
        r.update(is_data=False, flags=['non_data_extension']); rows.append(r); continue
    m = FN_RE.match(name)
    if not m:
        r.update(is_data=False, flags=['name_pattern_fail']); rows.append(r); continue
    d = m.groupdict(); per = parse_period(d['period'])
    flags = list(per['flags'])
    if d['tail'].strip(): flags.append('name_tail:' + d['tail'].strip())
    fy_start = int(d['fy_short'][:4])
    r.update(is_data=True, fy=d['fy_short'], fy_start=fy_start, fy_long=d['fy_long'],
             period_raw=d['period'], first_m=per['first_m'], last_m=per['last_m'],
             cutoff_k=per['cutoff_k'], release_id=int(d['rid']), part=int(d['part']),
             sniff=sniff(p), sha256=sha256(p), flags=flags)
    rows.append(r)

inv = pd.DataFrame(rows)
inv['flags'] = inv['flags'].apply(lambda x: ';'.join(x) if isinstance(x, list) else '')
inv['parquet_name'] = [f'{i:03d}.parquet' for i in range(len(inv))]   # ASCII name for per-file output
assert len(inv) == 230, len(inv)
print(inv['ext'].value_counts())
print('non-data files:', inv.loc[~inv.is_data, 'file_name'].tolist())     # expect only the .jpg
print('unparsed / flagged:'); print(inv.loc[inv.is_data & (inv.flags != ''), ['file_name', 'flags']].to_string())
print('sniff vs ext:'); print(pd.crosstab(inv.ext, inv.sniff))
inv.to_parquet(P['interim'] / 'inventory.parquet', index=False)
inv.drop(columns=['name_nfc']).to_csv(P['reports'] / 'inventory.csv', index=False, encoding='utf-8-sig')
```

Check: the number of data files must be 229 (230 minus the .jpg). Any row flagged `unparsed_month`, `fuzzy_month`, `not_july_start`, `name_tail:*` or `name_pattern_fail` is reviewed by hand; extend `BN_MONTHS` and re-run. **Also check that the period embedded in the file name agrees with the period inside the workbook** (not verified that the workbook states its period; ASSUMPTION: it may not).

### 2.3 Coverage matrix and chain-completeness test

```python
# Cell 2.B  (untested - run the profiling cells first)
d = inv[inv.is_data & inv.cutoff_k.notna()].copy()
d['cutoff_k'] = d.cutoff_k.astype(int)

cov_files = d.pivot_table(index='fy', columns='cutoff_k', values='file_name', aggfunc='count', fill_value=0)
cov_rids  = d.pivot_table(index='fy', columns='cutoff_k', values='release_id', aggfunc='nunique', fill_value=0)
cov_files = cov_files.reindex(columns=range(1, 13), fill_value=0)
cov_rids  = cov_rids.reindex(columns=range(1, 13), fill_value=0)

chain = pd.DataFrame({
    'n_files': d.groupby('fy').size(),
    'cutoffs_present': cov_files.gt(0).sum(axis=1),
    'chain_complete': cov_files.gt(0).all(axis=1),                    # rule R1
    'max_files_per_cutoff': cov_files.max(axis=1),
    'max_rids_per_cutoff': cov_rids.max(axis=1),
})
def missing_list(row): return [k for k in range(1, 13) if row.get(k, 0) == 0]
chain['missing_cutoffs'] = cov_files.apply(lambda r: ','.join(map(str, missing_list(r))), axis=1)
print(cov_files.to_string()); print(chain.to_string())
print('FYs with complete chain (R1, names only):', chain.index[chain.chain_complete].tolist())
cov_files.to_csv(P['reports'] / 'coverage_files.csv'); cov_rids.to_csv(P['reports'] / 'coverage_rids.csv')
chain.to_csv(P['reports'] / 'coverage_chain.csv')
```

Test: compare the count of `chain_complete` fiscal years with the ASSUMPTION "about 11" in the plans; print, do not adjust.

**Qualification rule (a fiscal year enters the monthly benchmark if all hold).**

| Rule | Test | Where decided |
|---|---|---|
| R1 | all 12 cut-offs present (by name, then by content) | 2.3, re-checked after parsing |
| R2 | each cut-off is a complete release (parts concatenated per 2.5 cover all countries; grand total consistent) | 2.5, Section 3 validation |
| R3 | Total-level cumulative is non-decreasing within tolerance | Section 5 |
| R4 | per-file parse validation passes (children sum to parent) | Section 3 |

A fiscal year failing R1 may still give *partial* months (months between two adjacent present cut-offs), exported flagged `partial_fy` and **excluded from the core benchmark grid**; where a cut-off k is missing, only the two-month sum `C_{k+1} - C_{k-1}` is recoverable (Section 5).

### 2.4 Profiling cell: open ONE .xls and ONE .xlsx

Run this before anything else in Section 3. It prints what is really in the files; **do not trust the parser until this output is read.**

```python
# Cell 2.C  (untested - run the profiling cells first)
import openpyxl, xlrd
first_xls  = inv[inv.is_data & (inv.ext == '.xls')].sort_values(['fy', 'cutoff_k']).iloc[0]
first_xlsx = inv[inv.is_data & (inv.ext == '.xlsx')].sort_values(['fy', 'cutoff_k']).iloc[0]
print('xls :', first_xls.file_name); print('xlsx:', first_xlsx.file_name)

wb = xlrd.open_workbook(str(RAW_LOCAL / first_xls.file_name), on_demand=True)
print('XLS sheets:', wb.sheet_names())
for sn in wb.sheet_names():
    sh = wb.sheet_by_name(sn); print(f'  [{sn}] nrows={sh.nrows} ncols={sh.ncols}')
sh = wb.sheet_by_index(0)
for i in range(min(12, sh.nrows)): print('   ', i, sh.row_values(i)[:6])
wb.release_resources()

wb = openpyxl.load_workbook(RAW_LOCAL / first_xlsx.file_name, read_only=True, data_only=True)
print('XLSX sheets:', wb.sheetnames)
for sn in wb.sheetnames:
    ws = wb[sn]; print(f'  [{sn}] dims={ws.dimensions}')
ws = wb[wb.sheetnames[0]]
for i, r in enumerate(ws.iter_rows(min_col=1, max_col=4, values_only=True)):
    print('   ', i, r)
    if i >= 11: break
wb.close()
# Questions to answer from this output (write answers into reports/profiling_notes.md):
# 1) Same sheet names in .xls and .xlsx?  2) Same A/B layout?  3) Is there any "as of" date, unit or quantity text?
# 4) Is the Country Summary sheet misaligned in .xls too?  5) Are there more columns than A:B anywhere?
```

### 2.5 Shared row reader and the "splits or revisions?" test

The meaning of `r<report id>` and `_01.._06` is **not verified**. Possibilities: (i) parts are **splits** of one workbook (disjoint countries), (ii) parts are **revisions/re-issues** of the same content (overlapping keys), (iii) duplicates, (iv) r-numbers are a global publication counter (one per publication event; then repeated periods may not exist).

```python
# Cell 2.D  - shared row reader and row grammar (shared with Paper 6 (same code))   (untested)
import openpyxl, xlrd

def find_sheet(names, wanted='country details'):
    for n in names:
        if n.strip().lower() == wanted: return n
    for n in names:
        if wanted.split()[0] in n.strip().lower(): return n
    return None

def read_ab_rows(path, sheet='country details'):
    """Return list of (A, B) cell values for the sheet, or None if the sheet is missing."""
    path = Path(path)
    if path.suffix.lower() == '.xlsx':
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        sn = find_sheet(wb.sheetnames, sheet)
        if sn is None: wb.close(); return None
        rows = [(r[0], r[1] if len(r) > 1 else None)
                for r in wb[sn].iter_rows(min_col=1, max_col=2, values_only=True)]
        wb.close(); return rows
    wb = xlrd.open_workbook(str(path), on_demand=True)
    sn = find_sheet(wb.sheet_names(), sheet)
    if sn is None: wb.release_resources(); return None
    sh = wb.sheet_by_name(sn)
    rows = [(sh.cell_value(i, 0), sh.cell_value(i, 1) if sh.ncols > 1 else None) for i in range(sh.nrows)]
    wb.release_resources(); return rows

LABEL_RE = re.compile(r'^\s*(?P<code>[A-Za-z]{2}|\d{2}|\d{4}|\d{6}|\d{8})\s*:\s*(?P<desc>.*?)\s*$')

def to_float(v):
    if isinstance(v, (int, float, np.number)) and not isinstance(v, bool): return float(v)
    if isinstance(v, str):
        s = v.replace(',', '').strip()
        try: return float(s)
        except ValueError: return np.nan
    return np.nan

def parse_rows(rows):
    """Row grammar from the one inspected workbook (ASSUMPTION for .xls). Returns (df, stats)."""
    recs, stats = [], dict(n_rows=len(rows), skipped_header=0, skipped_nonnumeric=0, skipped_nolabel=0, grand_total=np.nan)
    iso, cname = None, None
    for i, (a, b) in enumerate(rows):
        if not isinstance(a, str) or not a.strip():
            stats['skipped_nolabel'] += 1; continue
        lab = unicodedata.normalize('NFC', a).strip()
        if lab.lower() == 'total':
            stats['grand_total'] = to_float(b); continue
        m = LABEL_RE.match(lab)
        if not m:
            stats['skipped_header'] += 1; continue               # 'Value US$', pivot header, notes
        v = to_float(b)
        if np.isnan(v):
            stats['skipped_nonnumeric'] += 1; continue
        code, desc = m.group('code'), m.group('desc')
        if code.isalpha():
            iso, cname = code.upper(), desc; level, hs = 0, 'ALL'
        else:
            if iso is None: stats['skipped_header'] += 1; continue
            level, hs = len(code), code
        recs.append((iso, cname, level, hs, desc, v, i))
    df = pd.DataFrame(recs, columns=['country_iso2', 'country_name', 'hs_level', 'hs_code', 'description', 'value_usd', 'row_order'])
    return df, stats
```

```python
# Cell 2.E  - split-vs-revision test (untested - run the profiling cells first)
# Run on every (fy, cutoff_k) group with more than one file; start with FY2015-16 (72 files) and FY2018-19 (13).
def keyset_and_values(path):
    rows = read_ab_rows(path)
    df, st = parse_rows(rows)
    df = df[df.hs_level.isin([0, 2])]                        # light: country totals + chapters
    return df.set_index(['country_iso2', 'hs_code'])['value_usd'], st

def compare_pair(f1, f2):
    s1, st1 = keyset_and_values(RAW_LOCAL / f1); s2, st2 = keyset_and_values(RAW_LOCAL / f2)
    common = s1.index.intersection(s2.index)
    both = pd.concat([s1.loc[common], s2.loc[common]], axis=1, keys=['a', 'b'])
    return dict(n_a=len(s1), n_b=len(s2), n_common=len(common),
                share_common_of_smaller=len(common) / max(1, min(len(s1), len(s2))),
                n_diff=int(((both.a - both.b).abs() > CFG['tol_usd']).sum()),
                gt_a=st1['grand_total'], gt_b=st2['grand_total'])

grp = inv[inv.is_data].groupby(['fy', 'cutoff_k'])
multi = [(k, g) for k, g in grp if len(g) > 1]
print(len(multi), 'periods with >1 file')
res = []
for (fy, k), g in multi[:40]:                                 # cap for time; extend if needed
    g = g.sort_values(['release_id', 'part'])
    fnames = g.file_name.tolist()
    for i in range(1, len(fnames)):
        out = compare_pair(fnames[0], fnames[i])
        out.update(fy=fy, cutoff_k=int(k), file_a=fnames[0], file_b=fnames[i],
                   rid_a=int(g.iloc[0].release_id), rid_b=int(g.iloc[i].release_id),
                   part_a=int(g.iloc[0].part), part_b=int(g.iloc[i].part))
        res.append(out)
test_df = pd.DataFrame(res)
print(test_df[['fy','cutoff_k','rid_a','rid_b','part_a','part_b','n_a','n_b','n_common','share_common_of_smaller','n_diff','gt_a','gt_b']].to_string())
test_df.to_csv(P['reports'] / 'split_vs_revision_test.csv', index=False)
```

**Decision table** (read from `split_vs_revision_test.csv`; the thresholds 0.05 / 0.95 are proposals):

| Observation (pairs sharing a period) | Interpretation | `part_mode` | Consequence |
|---|---|---|---|
| `share_common` near 0 (< 0.05): disjoint country sets, grand totals equal or absent | parts are **splits**: concatenate by country | `split` | R2 requires all parts of the release present; check sum of countries equals `Total` |
| `share_common` >= 0.95 and `n_diff` = 0 | exact **duplicates** | `duplicate` | keep one; flag; no vintage |
| `share_common` >= 0.95 and `n_diff` > 0, different `release_id` | **revisions** (re-releases) | `revision` (by `release_id`) | genuine vintages possible (Section 6, case A) |
| `share_common` >= 0.95 and `n_diff` > 0, same `release_id`, different `part` | parts are revisions or different report variants | `revision` by (`release_id`, `part`) | same as above, order by (`release_id`, `part`); label ASSUMPTION |
| mixed overlaps | parts cut by something else (for example by HS section) | `unknown` | stop; inspect manually, extend the parser |
| groups of one file only everywhere | each period appears once; r-number likely increases with time | `single` | only cut-off vintages exist (Section 11 rename) |

Also test whether `release_id` increases with `cutoff_k` within a fiscal year and with the fiscal year (a monotone counter would support "r-number order = publication order", needed for vintage ordering). Print `inv.groupby(['fy','cutoff_k']).release_id.min()` as a matrix. Write the final decision into `CFG['part_mode']` and into `reports/decisions_profiling.md`.

---

## 3. Parsing to the long table  [shared with Paper 6 (same code)]

Target schema (one row per source row that is a country total or an HS row):

`fy, cutoff_month (1..12 fiscal order), release_id, part, source_file, country_iso2, country_name, hs_level, hs_code, description, value_usd, row_order`

(`hs_level` = 0 for a country total, 2/4/6/8 for HS rows; the workbook's grand total row is stored in the validation table, not as a data row.)

**Canonical source sheet (ASSUMPTION).** `Country Details` holds every level in one place, so it is the default (values rounded to 2 decimals). `8 Digit` has unrounded floats; **decision deferred** to the rounding audit in 3.3: if the audit shows that rounding noise matters for de-cumulation, use `8 Digit` for HS-8 values and rebuild HS-8 parents from them (tolerance then `1e-6` USD); otherwise stay on `Country Details` with `tol_usd = 0.011`. `Country Summary` is **not used** (misaligned in the inspected file).

### 3.1 Per-file parser with per-file Parquet and validation (untested - run the profiling cells first)

```python
# Cell 3.A  (shared with Paper 6 (same code); untested - run the profiling cells first)
from tqdm.auto import tqdm
PARSED = P['interim'] / 'parsed'

def validate_parsed(df, stats, abs_tol_per_row=None):
    """Children-vs-parent checks. Returns dict of counts (no exceptions: failures are recorded)."""
    abs_tol_per_row = abs_tol_per_row or CFG['tol_usd']
    out = dict(n_rows=len(df), n_countries=df.loc[df.hs_level == 0, 'country_iso2'].nunique(),
               n_country_rows=int((df.hs_level == 0).sum()))
    tot = df[df.hs_level == 0]
    out['dup_country_rows'] = int(tot.duplicated('country_iso2').sum())
    c = tot.drop_duplicates('country_iso2').set_index('country_iso2')['value_usd']
    out['sum_countries'] = float(c.sum()); out['grand_total'] = stats['grand_total']
    out['grand_total_diff'] = (float(c.sum()) - stats['grand_total']) if not np.isnan(stats['grand_total']) else np.nan
    for L in (2, 4, 6, 8):
        sub = df[df.hs_level == L]
        s = sub.groupby('country_iso2')['value_usd'].sum(); n = sub.groupby('country_iso2').size()
        diff = (s.reindex(c.index).fillna(0) - c).abs()
        tol = abs_tol_per_row * (n.reindex(c.index).fillna(0) + 1) + 1e-9 * c.abs()
        out[f'L{L}_vs_country_nfail'] = int((diff > tol).sum()); out[f'L{L}_vs_country_maxdiff'] = float(diff.max())
    for L in (4, 6, 8):                                   # child level vs parent level, within country
        ch = df[df.hs_level == L].assign(par=lambda x: x.hs_code.str[:L - 2])
        ps = ch.groupby(['country_iso2', 'par'])['value_usd'].agg(['sum', 'size']).reset_index()
        pr = df[df.hs_level == L - 2][['country_iso2', 'hs_code', 'value_usd']].rename(columns={'hs_code': 'par', 'value_usd': 'pv'})
        mm = ps.merge(pr, on=['country_iso2', 'par'], how='outer')
        mm['orphans'] = mm['pv'].isna(); mm['childless'] = mm['sum'].isna()
        mm['d'] = (mm['sum'].fillna(0) - mm['pv'].fillna(0)).abs()
        mm['tol'] = abs_tol_per_row * (mm['size'].fillna(0) + 1) + 1e-9 * mm['pv'].abs().fillna(0)
        out[f'L{L}_vs_L{L-2}_nfail'] = int((mm.d > mm.tol).sum())
        out[f'L{L}_orphan_parents'] = int(mm.orphans.sum())
    return out

def parse_one(r, force=False):
    outp = PARSED / r.parquet_name
    if outp.exists() and not force: return None
    rows = read_ab_rows(RAW_LOCAL / r.file_name, 'country details')
    if rows is None: return dict(file_name=r.file_name, error='no_country_details_sheet')
    df, st = parse_rows(rows)
    if df.empty: return dict(file_name=r.file_name, error='empty_parse', **st)
    df.insert(0, 'fy', r.fy); df.insert(1, 'cutoff_month', int(r.cutoff_k))
    df.insert(2, 'release_id', int(r.release_id)); df.insert(3, 'part', int(r.part))
    df.insert(4, 'source_file', r.file_name)
    df['hs_level'] = df['hs_level'].astype('int8'); df['value_usd'] = df['value_usd'].astype('float64')
    for col in ['fy', 'country_iso2', 'hs_code', 'source_file']: df[col] = df[col].astype('category')
    write_parquet_atomic(df, outp)
    return dict(file_name=r.file_name, parquet=r.parquet_name, **st, **validate_parsed(df, st))

todo = inv[inv.is_data & inv.cutoff_k.notna()]
vrows = []
for _, r in tqdm(todo.iterrows(), total=len(todo)):
    try:
        v = parse_one(r)
    except Exception as e:                                   # record, continue
        v = dict(file_name=r.file_name, error=repr(e))
    if v: vrows.append(v)
val_new = pd.DataFrame(vrows)
vfile = P['interim'] / 'parse_validation.csv'
val = pd.concat([pd.read_csv(vfile), val_new]) if vfile.exists() and len(val_new) else (val_new if len(val_new) else pd.read_csv(vfile))
val.to_csv(vfile, index=False)
print('files with errors:', val.get('error', pd.Series(dtype=object)).notna().sum())
print('files failing any children-vs-parent check:',
      int((val.filter(like='_nfail').fillna(0).sum(axis=1) > 0).sum()))
```

### 3.2 Per-file assertions and review (what to check, in order)

1. Count of parquet files equals the count of data files (229) minus any recorded errors.
2. For each file: `dup_country_rows == 0`; `grand_total_diff` near zero relative to the total (relative threshold proposal 1e-6, absolute rounding allowance a few cents x number of countries); `L2_vs_country_nfail == 0`.
3. Files failing: open them with the profiling cell; typical causes (ASSUMPTION): a different layout in older .xls, extra header rows, a split part without the grand total, values stored as text.
4. Print a summary table: rows per file by fiscal year and format. A sudden change in row count between consecutive cut-offs of the same FY is a prompt to inspect (more rows at later cut-offs is expected; fewer is suspect).
5. A random sample of 20 files (stratified by year and format) is re-read with a second library or with R `readxl`/`pandas read_excel` in a different engine and row counts compared (implementation plan Step 8). Write the comparison to `reports/parse_regression.csv`.

### 3.3 Rounding audit: `Country Details` vs `8 Digit` (decides the canonical source)

```python
# Cell 3.B  (untested - run the profiling cells first)
def rounding_audit(fname):
    rows8 = read_ab_rows(RAW_LOCAL / fname, '8 digit')
    if rows8 is None: return None
    d8, _ = parse_rows(rows8)                                   # ASSUMPTION: same A/B grammar in this sheet
    cd = pd.read_parquet(PARSED / inv.loc[inv.file_name == fname, 'parquet_name'].iloc[0])
    cd8 = cd[cd.hs_level == 8][['country_iso2', 'hs_code', 'value_usd']]
    d8 = d8[d8.hs_level == 8][['country_iso2', 'hs_code', 'value_usd']]
    m = cd8.merge(d8, on=['country_iso2', 'hs_code'], how='outer', suffixes=('_cd', '_8d'), indicator=True)
    both = m[m._merge == 'both']
    err = (both.value_usd_cd - both.value_usd_8d).abs()
    return dict(file=fname, n_both=len(both), n_only_cd=int((m._merge == 'left_only').sum()),
                n_only_8d=int((m._merge == 'right_only').sum()), max_abs=float(err.max()),
                share_gt_0_005=float((err > 0.005 + 1e-9).mean()))
sample_files = inv[inv.is_data].sample(6, random_state=CFG['seed']).file_name
print(pd.DataFrame([x for x in map(rounding_audit, sample_files) if x]).to_string())
# Decision: if max_abs <= 0.005 everywhere and n_only_* == 0, Country Details is sufficient (tol 0.011).
```

---

## 4. Cleaning (what, why, code, check)  [shared with Paper 6 (same code)]

### 4.1 Overview table

| Item | What | Why | Rule |
|---|---|---|---|
| Non-data rows | headers, pivot artefact (B3), `Total`, blank labels | not observations | already dropped in 3.1; counts kept per file in `parse_validation.csv` |
| Repeated releases | several files for one (fy, cut-off) | the same period must enter the cumulative table once per release | per `part_mode` (4.2); **ASSUMPTION: latest report id is canonical** |
| Duplicate rows | same key twice inside one release | would double-count | identical -> drop one; conflicting -> stop, list |
| NaN values | row present, value not numeric | cannot be used | **DELETE** (counted) |
| Negative cumulative value | C < 0 | cumulative export value should be >= 0 | **KEEP, flag** `neg_cumulative` (never clip) |
| Zero cumulative value | C = 0 row present | a real zero (series exists) | **KEEP** (zero is information) |
| Row absent | series not in a release | zero or missing? see 4.3 | zero only in the leading position; otherwise missing |
| Forward fill | carrying earlier values forward | invents data | **NEVER** for values |
| Non-country rows | aggregates/regions among 2-letter codes (ASSUMPTION they may exist) | double counting | flag, move to a side table, exclude from hierarchy if they overlap countries |
| HS codes | strings, zero-padded; unstable codes | leading zeros lost; edition changes | 4.5 |
| Outliers | extreme months | real events (COVID, disruptions) | **flag, keep** (4.6) |

### 4.2 Resolve releases and duplicates (untested - run the profiling cells first)

Depends on `CFG['part_mode']` from Section 2.5.

```python
# Cell 4.A
def load_fy(fy):
    ids = inv.loc[(inv.fy == fy) & inv.is_data & inv.cutoff_k.notna(), 'parquet_name']
    fs = [PARSED / x for x in ids if (PARSED / x).exists()]
    return pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True) if fs else pd.DataFrame()

KEY = ['fy', 'cutoff_month', 'release_key', 'country_iso2', 'hs_level', 'hs_code']

def add_release_key(df, part_mode):
    df = df.copy()
    for c in ['fy', 'country_iso2', 'hs_code', 'source_file']: df[c] = df[c].astype(str)
    if part_mode in ('split', 'duplicate', 'single', 'unknown'):
        df['release_key'] = df['release_id'].astype('int64') * 100          # parts share one release
    elif part_mode == 'revision':
        df['release_key'] = df['release_id'].astype('int64') * 100 + df['part'].astype('int64')
    else:
        raise ValueError(part_mode)
    return df

def dedupe(df):
    dup = df.duplicated(KEY, keep=False)
    if not dup.any(): return df, 0, 0
    g = df[dup].groupby(KEY)['value_usd'].agg(['min', 'max', 'size']).reset_index()
    conflicting = g[(g['max'] - g['min']).abs() > CFG['tol_usd']]
    n_conf = len(conflicting)
    if n_conf: conflicting.to_csv(P['reports'] / 'conflicting_duplicates.csv', mode='a', index=False)
    return df.drop_duplicates(KEY, keep='first'), int(dup.sum()), n_conf

def clean_fy(fy):
    df = load_fy(fy)
    if df.empty: return df, {}
    df = add_release_key(df, CFG['part_mode'])
    n0 = len(df)
    df = df[df.value_usd.notna()]                                           # DELETE NaN
    df, n_dup, n_conf = dedupe(df)
    df['neg_cumulative'] = df.value_usd < 0                                 # flag, keep
    stats = dict(fy=fy, n_in=n0, n_after=len(df), n_dup_rows=n_dup, n_conflicting_dups=n_conf,
                 n_neg_cumulative=int(df.neg_cumulative.sum()))
    assert n_conf == 0 or CFG['part_mode'] == 'unknown', f'{fy}: conflicting duplicates, inspect conflicting_duplicates.csv'
    return df, stats
```

**Canonical release (the latest wins).** *ASSUMPTION:* within a (fy, cut-off), the largest `release_key` is the most recent. The canonical table keeps one release per (fy, cut-off), and **all** releases go to the vintage table (Section 6). If `part_mode == 'split'` all parts have the same `release_key`, so concatenation is automatic. Check: for every canonical (fy, cut-off) the set of countries equals the union over its parts and the sum of country totals equals the workbook grand total (Section 3 validation).

```python
# Cell 4.B  - canonical cumulative table (one row per fy, k, series) (untested)
def canonical_cumulative(df):
    last = df.groupby(['fy', 'cutoff_month'])['release_key'].transform('max')
    out = df[df.release_key == last].copy()
    out['n_releases_for_period'] = out.groupby(['fy', 'cutoff_month'])['release_key'].transform('nunique')
    return out[['fy', 'cutoff_month', 'release_key', 'country_iso2', 'country_name',
                'hs_level', 'hs_code', 'description', 'value_usd', 'neg_cumulative']]

all_clean, all_stats = [], []
fys = sorted(inv.loc[inv.is_data & inv.cutoff_k.notna(), 'fy'].unique())
for fy in fys:
    df, st = clean_fy(fy)
    if df.empty: continue
    all_stats.append(st)
    write_parquet_atomic(df.drop(columns=['description']) if False else df, P['interim'] / f'clean_{fy}.parquet')   # full releases, for vintages
    all_clean.append(canonical_cumulative(df))
cum = pd.concat(all_clean, ignore_index=True)
write_parquet_atomic(cum, P['interim'] / 'cumulative_canonical.parquet')
pd.DataFrame(all_stats).to_csv(P['reports'] / 'cleaning_stats.csv', index=False)
print(cum.shape, cum.memory_usage(deep=True).sum() / 1e6, 'MB')
```

(If RAM is tight, convert `description`, `country_name` to categories or drop `description` from the canonical table and keep a separate dimension table.)

### 4.3 Negatives, zeros, missing: precise rules

- **Delete:** rows with non-numeric value; exact duplicate rows inside a release; rows that fail the row grammar. Nothing else is deleted.
- **Keep and flag:** negative cumulative values, zero values, conflicting duplicates (stop).
- **Fill (only):** the **leading implied zero**. If a series first appears at cut-off j > 1 within a fiscal year, and cut-offs 1..j-1 exist as releases, then `C_k = 0` for k < j. *ASSUMPTION (to test):* releases list only series with non-zero cumulative value. Test: for series that appear first at cut-off j, `C_j` should be of the order of one month of exports, not a full-year cumulative; and country totals plus grand total must reconcile at every cut-off. Flagged `implied_zero`. If the test fails, set `leading_zero_fill=False`, and such cells become missing.
- **Never fill:** a series that is present at cut-off k-1 and absent at k+1... is **missing** (flag `absent_gap`), not zero, because cumulative values cannot fall to zero; no forward fill, interpolation or zero fill is applied to *values* in the core data.
- **Zero vs missing (sparse series).** In the monthly table a month is a **real zero** if both cut-offs are observed (or C_{k-1} is a leading implied zero) and the difference is within tolerance of zero. A month is **missing** if either cumulative is unobserved after the series' first appearance, or the cut-off file itself is absent (`missing_cutoff`). A series that does not appear at all in a **qualifying** fiscal year is a real zero for that year in the benchmark grid (flag `implied_zero_absent`), because the file chain is complete and the series is simply not listed; it is **missing** in non-qualifying years. The count of each flag is reported.

### 4.4 Country and ISO harmonisation (untested)

What: the ISO-2 code comes from the row label; names are taken as the most frequent per code; manual `country_map.csv` records canonical name, `is_country`, and an optional region group. Why: names and codes may drift; non-country rows (ASSUMPTION: for example "other/unspecified" or regional totals) would double count.

```python
# Cell 4.C  (shared with Paper 6 (same code); untested)
cdim = (cum[cum.hs_level == 0].groupby('country_iso2')
        .agg(n_names=('country_name', 'nunique'),
             name_mode=('country_name', lambda s: s.mode().iloc[0]),
             first_fy=('fy', 'min'), last_fy=('fy', 'max'), total_usd=('value_usd', 'sum'))
        .reset_index())
import pycountry
iso_ok = {c.alpha_2 for c in pycountry.countries}
cdim['in_iso3166'] = cdim.country_iso2.isin(iso_ok)
print(cdim.sort_values('total_usd', ascending=False).head(30).to_string())
print('codes not in ISO 3166-1:', cdim.loc[~cdim.in_iso3166, ['country_iso2', 'name_mode', 'total_usd']].to_string())
print('codes with several names:', cdim.loc[cdim.n_names > 1, ['country_iso2', 'name_mode', 'n_names']].to_string())
cdim.to_csv(P['configs'] / 'country_map_DRAFT.csv', index=False)
# MANUAL STEP: review, save as configs/country_map.csv with columns
#   country_iso2, name_canonical, is_country (bool), region_group (optional)
# Do NOT rename codes silently; document each decision in reports/decisions_profiling.md.
```

Check (hierarchy-relevant): at every cut-off, sum of country totals (including non-country rows) equals the grand total; if non-country rows are aggregates of countries, the sum of *countries only* must equal the grand total minus aggregates. Test with the parse validation (`grand_total_diff`).

### 4.5 HS hygiene and concordance at HS-6

- HS codes are strings; lengths in {2, 4, 6, 8}; zero-padding preserved (never read as numbers).
- Parent consistency (done in 3.1): every HS-4 row must have an HS-2 parent in the same country/release, and so on. Orphans are counted.
- **HS edition (ASSUMPTION: HS2012, HS2017, HS2022 over this period; to verify with Paper 6).** Codes can be created, split, merged or deleted at edition boundaries. Test: the birth/death profile below. A cluster of births/deaths at the same cut-off across many codes indicates an edition switch.
- **Concordance (shared with Paper 6):** `configs/hs_concordance_hs6.csv` with columns `hs6_from, hs6_to, edition_from, edition_to` (from the WCO correlation tables, to be supplied by Paper 6; **not verified here**). Codes linked by many-to-many correspondences are grouped into **families** by connected components; the family representative (smallest code) is the harmonised HS-6 code.
- Scope in this paper: HS-2 (core) is read directly from the chapter rows, so no concordance is needed (chapter definitions are stable in most cases; flag exceptions). HS-4 and HS-6 use harmonised families; HS-8 are national tariff lines and are **not** harmonised: they are an *experimental stratum* with an `hs_unstable` flag.

```python
# Cell 4.D  (untested - run the profiling cells first)
# (a) birth/death profile of HS-6 codes at (fy, cut-off) granularity
hs6 = cum[cum.hs_level == 6][['fy', 'cutoff_month', 'hs_code']].drop_duplicates()
hs6['t'] = hs6.fy.str[:4].astype(int) * 12 + hs6.cutoff_month
first_seen = hs6.groupby('hs_code').t.min(); last_seen = hs6.groupby('hs_code').t.max()
births = first_seen.value_counts().sort_index(); deaths = last_seen.value_counts().sort_index()
print('top birth clusters (time index=fy_start*12+k):'); print(births.sort_values(ascending=False).head(10))
print('top death clusters:');                             print(deaths.sort_values(ascending=False).head(10))

# (b) HS-6 family map from a concordance, if available
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
conc_path = P['configs'] / 'hs_concordance_hs6.csv'
if conc_path.exists():
    conc = pd.read_csv(conc_path, dtype=str)
    nodes = pd.Index(pd.unique(pd.concat([conc.hs6_from, conc.hs6_to])))
    i = nodes.get_indexer(conc.hs6_from); j = nodes.get_indexer(conc.hs6_to)
    A = coo_matrix((np.ones(len(conc)), (i, j)), shape=(len(nodes),) * 2)
    ncomp, lab = connected_components(A, directed=False)
    fam = pd.DataFrame({'hs6': nodes, 'fam': lab})
    fam['hs6_family'] = fam.groupby('fam').hs6.transform('min')
    hs6_family = fam.set_index('hs6').hs6_family.to_dict()
    print('HS-6 codes:', len(nodes), 'families:', ncomp)
else:
    hs6_family = {}
    print('No concordance file: HS-6 stays raw; set hs_unstable from birth/death only')
# flag unstable codes: seen only in a part of the period, or in a birth/death cluster
total_t = hs6.t.nunique()
life = pd.DataFrame({'first_t': first_seen, 'last_t': last_seen, 'n_t': hs6.groupby('hs_code').t.nunique()})
life['hs_unstable'] = (life.n_t < 0.8 * total_t)          # proposal threshold
life['hs6_family'] = [hs6_family.get(c, c) for c in life.index]
life.to_parquet(P['interim'] / 'hs6_lifespan.parquet')
```

### 4.6 Outlier policy (flag, keep)

Outliers are flagged after de-cumulation (needs monthly values; function defined here, called in 5.5). Rule (proposal): within a series, on `log1p(y)` with `y >= 0`, a robust z-score with median and MAD over a centred 25-month window; flag where |z| > `outlier_z` (6). Flagged values are **kept** in the data; known events (COVID-19 spring 2020, July-August 2024 disruptions, per `IMPLEMENTATION_PLAN.md`) are listed in an annotation table for the paper but are **not** used to remove anything.

```python
# Cell 4.E  (untested)
def flag_outliers(y_wide, z_thr=None, win=25):
    """y_wide: DataFrame index=series, columns=months (ascending). Returns boolean DataFrame."""
    z_thr = z_thr or CFG['outlier_z']
    L = np.log1p(y_wide.clip(lower=0))
    med = L.T.rolling(win, center=True, min_periods=win // 2).median().T
    mad = (L - med).abs().T.rolling(win, center=True, min_periods=win // 2).median().T
    z = 0.6745 * (L - med) / mad.replace(0, np.nan)
    return (z.abs() > z_thr).fillna(False)
```

---

## 5. De-cumulation

### 5.1 Formulas

Fix a series s (country x HS code at one level) and a fiscal year with cut-offs k = 1..12 (1 = July). Let `C_k` be the cumulative US$ of release k (July through month k), `C_0 := 0`, and `m_k` the monthly value.

- `m_1 = C_1` (July cumulative is July).
- `m_k = C_k - C_{k-1}` for k = 2..12 when both are observed.
- **Missing cut-off in the file chain.** If release j is absent (all series), then `m_j` and `m_{j+1}` are **not separately recoverable**; only the two-month aggregate `A_{j,j+1} = C_{j+1} - C_{j-1}` is. Default: mark both months `missing_cutoff` (unrecoverable) and store the aggregate in `aggregates_2month.parquet`. **Distribute** (for example equal split, or proportional to the same two months at a higher level) only as an optional, labelled sensitivity column `y_distributed`, never in the core `y`. A run of r consecutive missing cut-offs gives an (r+1)-month aggregate.
- **Series-level absence** (release present, series not listed): leading -> implied zero (4.3); after first appearance -> missing, flag `absent_gap`; months k and k+1 unrecoverable for that series.
- **Rounding.** With values rounded to 2 decimals, `m_k` carries an error up to 0.01 (two roundings of at most 0.005 each); tolerance `tol_usd = 0.011` (ASSUMPTION; use `1e-6` if the unrounded sheet is adopted). If `-tol <= m_k < 0`: flag `neg_rounding`, set the benchmark value `y = 0` and keep the raw value in `y_raw`. This is the only silent-looking adjustment and it is flagged and counted.
- **Negatives from revisions.** If `m_k < -tol`: flag `neg_revision`; keep `y = y_raw` (negative) and **never clip silently**; the series gets `has_neg_revision = True` in the metadata. How metrics treat negatives is decided in the protocol (default: keep, report share per level; implementation plan: if negatives exceed about 5 percent of non-zero bottom values, emphasise upper levels).
- **Recovery test (re-accumulation).** For every series and every k with all months 1..k recoverable: `sum_{j<=k} m_j` must equal `C_k` (max absolute difference <= 1e-4 USD for float noise). It is an identity when computed from the same canonical release, so it protects against **indexing and alignment bugs**, not against data errors; the data-error tests are R3 (monotone totals) and the coherence checks (Section 7).

### 5.2 Hypothetical worked example (invented numbers, illustration only)

| k | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| C_k | 100 | 210 | 300 | 295 | 295 | 410 |
| m_k | 100 | 110 | 90 | -5 | 0 | 115 |
| flag | ok | ok | ok | neg_revision | ok (real zero) | ok |

If release 3 were absent: `m_2 = 110`, `m_3` and `m_4` are unrecoverable, `A_{3,4} = C_4 - C_2 = 85`, and `m_5 = 0`, `m_6 = 115` remain recoverable.

### 5.3 Code: de-cumulation by fiscal year and level (untested - run the profiling cells first)

```python
# Cell 5.A
def decumulate_wide(C, avail, tol=None, leading_zero_fill=True):
    """
    C     : DataFrame, index = series (MultiIndex), columns = any subset of 1..12 (cumulative US$, NaN = absent)
    avail : length-12 boolean list, avail[k-1] = a release exists for cut-off k
    Returns monthly raw values M (1..12), a flag DataFrame F, and 2-or-more-month aggregates (long).
    """
    tol = tol or CFG['tol_usd']
    C = C.reindex(columns=range(1, 13)).astype('float64')
    av = np.array(avail, dtype=bool)
    avm = pd.DataFrame(np.tile(av, (len(C), 1)), index=C.index, columns=C.columns)

    seen = C.notna().cummax(axis=1)                                   # observed at or before k
    lead0 = C.isna() & ~seen & avm if leading_zero_fill else C.isna() & False
    absent_gap = C.isna() & seen & avm                                # present earlier, absent now
    Cf = C.mask(lead0, 0.0)

    prev = Cf.shift(1, axis=1); prev[1] = 0.0                         # C_0 = 0
    M = Cf - prev                                                     # NaN if either is NaN

    flag = pd.DataFrame('ok', index=C.index, columns=C.columns, dtype=object)
    flag = flag.mask(Cf.isna(), 'missing')
    flag = flag.mask(~avm, 'missing_cutoff')
    prev_missing_cut = pd.DataFrame(np.tile(np.r_[False, ~av[:-1]], (len(C), 1)), index=C.index, columns=C.columns)
    flag = flag.mask(prev_missing_cut & (flag == 'missing'), 'missing_cutoff')   # month after a missing cut-off
    flag = flag.mask(absent_gap | absent_gap.shift(1, axis=1, fill_value=False), 'absent_gap')
    flag = flag.mask((flag == 'ok') & lead0.shift(1, axis=1, fill_value=False) & (M > 0), 'implied_zero_prev')
    flag = flag.mask((flag == 'ok') & (M < 0) & (M >= -tol), 'neg_rounding')
    flag = flag.mask((flag == 'ok') & (M < -tol), 'neg_revision')
    M = M.mask(flag == 'neg_rounding', 0.0, axis=None)                # y = 0; raw kept separately by caller
    # raw values (before neg_rounding zeroing) are recomputed by the caller as Cf - prev

    # aggregates over runs of unavailable cut-offs
    aggs = []
    avl = list(av)
    for k in range(1, 13):
        if avl[k - 1] and (k == 1 or not avl[k - 2]):
            j = k - 1
            while j >= 1 and not avl[j - 1]: j -= 1                   # last available cut-off before the gap (0 if none)
            if j < k - 1:
                base = Cf[j] if j >= 1 else 0.0
                val = Cf[k] - base
                aggs.append(pd.DataFrame({'month_from': j + 1, 'month_to': k, 'value_usd': val}).reset_index())
    agg = pd.concat(aggs, ignore_index=True) if aggs else pd.DataFrame()
    raw = Cf - prev
    return M, raw, flag, agg, Cf


def recovery_test(Cf, raw, avail, tol=1e-4):
    """Re-accumulate raw monthly values and compare with cumulative; returns per-series max abs difference."""
    recon = raw.cumsum(axis=1, skipna=False)                          # NaN propagates after first gap
    diff = (recon - Cf).abs()
    return diff.max(axis=1, skipna=True)
```

Notes on the code: the `flag` assignments are ordered so that later statements override earlier ones; read the tests in 5.4 on a hand-made frame (the 5.2 example) **before** running on real data. The `mask(..., axis=None)` call is a placeholder: if pandas complains, use `M = M.where(flag != 'neg_rounding', 0.0)`.

```python
# Cell 5.B  - run per fiscal year and level; qualify the year (untested)
levels = [0, 2, 4, 6, 8]
avail_by_fy = {fy: [(g.cutoff_k == k).any() for k in range(1, 13)]
               for fy, g in inv[inv.is_data & inv.cutoff_k.notna()].assign(cutoff_k=lambda x: x.cutoff_k.astype(int)).groupby('fy')}

out_monthly, out_aggs, qual_rows, rec_rows = [], [], [], []
for fy in sorted(avail_by_fy):
    sub = cum[cum.fy == fy]
    if sub.empty: continue
    avail = avail_by_fy[fy]
    fy0 = int(fy[:4])
    for L in levels:
        s = sub[sub.hs_level == L]
        if s.empty: continue
        C = s.pivot_table(index=['country_iso2', 'hs_code'], columns='cutoff_month', values='value_usd', aggfunc='last')
        M, raw, flag, agg, Cf = decumulate_wide(C, avail)
        rec = recovery_test(Cf, raw, avail)
        rec_rows.append(dict(fy=fy, level=L, n_series=len(C), max_recovery_diff=float(rec.max()), n_fail=int((rec > 1e-4).sum())))
        long = (pd.concat({'y': M.stack(dropna=False), 'y_raw': raw.stack(dropna=False), 'flag': flag.stack(dropna=False)}, axis=1)
                  .reset_index().rename(columns={'level_2': 'k', 'cutoff_month': 'k'}))
        long.insert(0, 'fy', fy); long.insert(1, 'hs_level', L)
        long['ds'] = pd.to_datetime(dict(year=fy0, month=7, day=1)) + pd.to_timedelta(0, unit='D')
        long['ds'] = [pd.Timestamp(fy0, 7, 1) + pd.DateOffset(months=int(k) - 1) for k in long.k]
        out_monthly.append(long)
        if len(agg): agg.insert(0, 'fy', fy); agg.insert(1, 'hs_level', L); out_aggs.append(agg)
    # qualification at Total/country level (R1, R3)
    tot = sub[(sub.hs_level == 0)].groupby('cutoff_month').value_usd.sum().reindex(range(1, 13))
    mono_ok = bool((tot.dropna().diff().dropna() >= -CFG['tol_usd'] * 300).all())   # tolerance proposal
    qual_rows.append(dict(fy=fy, chain_complete=all(avail), n_cutoffs=sum(avail), total_monotone=mono_ok,
                          provisional=(fy0 >= 2026)))                                # ASSUMPTION: latest FY is incomplete
monthly = pd.concat(out_monthly, ignore_index=True)
monthly['k'] = monthly['k'].astype('int8')
for c in ['fy', 'flag', 'country_iso2', 'hs_code']: monthly[c] = monthly[c].astype('category')
write_parquet_atomic(monthly, P['monthly'] / 'monthly_long.parquet')
if out_aggs: write_parquet_atomic(pd.concat(out_aggs, ignore_index=True), P['monthly'] / 'aggregates_2month.parquet')
qual = pd.DataFrame(qual_rows); rec_df = pd.DataFrame(rec_rows)
print(rec_df.to_string()); print(qual.to_string())
assert (rec_df.n_fail == 0).all(), 'recovery test failed: indexing bug, inspect before continuing'
rec_df.to_csv(P['monthly'] / 'recovery_report.csv', index=False)
```

Notes: `pivot_table(..., aggfunc='last')` hides duplicate keys: Cell 4.A already made keys unique, and an assert on `C.index.is_unique` must be added after the pivot. Memory: levels 6 and 8 are the heaviest (about 30k rows per cut-off in the inspected file; the real counts per file are unknown): run per fiscal year and delete frames; if RAM exceeds about 10 GB, process HS-8 per country chunk.

### 5.4 Unit test on the worked example (run before real data)

```python
# Cell 5.C
C = pd.DataFrame([[100, 210, 300, 295, 295, 410, np.nan, np.nan, np.nan, np.nan, np.nan, np.nan]],
                 index=pd.MultiIndex.from_tuples([('XX', '99')], names=['country_iso2', 'hs_code']), columns=range(1, 13))
M, raw, flag, agg, Cf = decumulate_wide(C, [True] * 6 + [False] * 6)
print(M.iloc[0, :6].tolist(), flag.iloc[0, :6].tolist())
assert M.iloc[0, :6].tolist() == [100, 110, 90, -5, 0, 115]
assert flag.iloc[0, 3] == 'neg_revision'
C2 = C.copy(); C2[3] = np.nan                                  # release 3 absent
M2, raw2, flag2, agg2, _ = decumulate_wide(C2, [True, True, False, True, True, True] + [False] * 6)
print(agg2)                                                    # expect A(3..4) = 85
assert float(agg2.value_usd.iloc[0]) == 85.0
```

### 5.5 Series-level quality flags, qualification table, outliers

- Per series (after the full grid is built in Section 7): `n_months`, `n_missing`, `n_neg_revision`, `n_neg_rounding`, `n_implied_zero`, `has_gap`, `quality` in {`A` (no flags), `B` (only rounding/implied-zero flags), `C` (gaps or negative revisions)}.
- `monthly/fy_qualification.csv` combines `chain_complete`, `total_monotone`, parse validation (R4), and the recovery test. A year qualifies when all four pass; `provisional` years never enter the core grid.
- Outliers: call `flag_outliers` on the final-vintage wide matrix in Section 7.

---

## 6. Vintage tables

### 6.1 Schema

| Column | Type | Meaning |
|---|---|---|
| `series_id` | string | node id (Section 7), or raw key `iso2|hs_code` before selection |
| `period` | date | month start (fiscal month k of FY) |
| `fy`, `k` | string, int8 | fiscal year, month index (1 = July) |
| `release_id` | int | report id of the release that supplied `C_k` |
| `release_key` | int | `release_id*100 (+part)` (4.2) |
| `release_order` | int | rank of the release among releases of the same (fy, k), 1 = first |
| `value` | float | monthly value (US$) as seen with that release |
| `value_cum` | float | cumulative value from that release |
| `is_first`, `is_latest` | bool | first / latest release for the period |
| `vintage_kind` | string | `official_rerelease` or `cutoff_chain` |

### 6.2 What is a vintage here (depends on the Section 2.5 test)

- **Case A: official re-releases exist** (several `release_key` for one (fy, k), `part_mode == 'revision'`, ordering by report id: ASSUMPTION; dates inside the sheets or file system dates should confirm, and file dates after a Git clone are unreliable). For release `r` of cut-off k, the monthly value as seen is `m_k^{(r)} = C_k^{(r)} - C_{k-1}^{(r')}`, where `r'` is the latest release of cut-off k-1 with a smaller report id (the information available when `r` appeared). The *final* value uses the latest release of both cut-offs. The revision of month k between releases is `m_k^{(v)} - m_k^{(1)}`.
- **Case B: cut-off chain only** (`part_mode` in {`split`, `single`, `duplicate`}: one release per cut-off). Then the "vintage" of a month is its **availability date**: it is known only when cut-off k appears; revisions are **not observable**. The vintage table holds one row per period, and the real-time view differs from the final view only in *which months exist* at an origin (publication lag), not in values. A weaker revision signal may still exist: the cumulative C_12 of FY vs sum of months, but that is an identity. **If only Case B holds, rename the contribution** (Section 11).

### 6.3 Build code (untested - run the profiling cells first)

```python
# Cell 6.A  - vintages from clean_<fy>.parquet (all releases)  (untested)
def build_vintages(fy, level, avail):
    df = pd.read_parquet(P['interim'] / f'clean_{fy}.parquet')
    df = df[df.hs_level == level]
    df = df[['cutoff_month', 'release_key', 'country_iso2', 'hs_code', 'value_usd']].rename(
        columns={'cutoff_month': 'k', 'value_usd': 'C'})
    df['sid'] = df.country_iso2.astype(str) + '|' + df.hs_code.astype(str)
    out = []
    for k in range(1, 13):
        cur = df[df.k == k][['sid', 'release_key', 'C']].sort_values('release_key')
        if cur.empty: continue
        if k == 1:
            cur['C_prev'] = 0.0
        else:
            pv = df[df.k == k - 1][['sid', 'release_key', 'C']].rename(columns={'release_key': 'rk_prev', 'C': 'C_prev'}).sort_values('rk_prev')
            if pv.empty:
                cur['C_prev'] = np.nan                                    # unrecoverable (missing cut-off)
            else:
                cur = pd.merge_asof(cur, pv, left_on='release_key', right_on='rk_prev', by='sid',
                                    direction='backward', allow_exact_matches=False)
                # ASSUMPTION: report ids are comparable across cut-offs; if all rk_prev are NaN, ids are not a clock
        cur['k'] = k
        out.append(cur)
    v = pd.concat(out, ignore_index=True)
    v['value'] = v['C'] - v['C_prev'].fillna(np.where(v.k == 1, 0.0, np.nan))
    v['release_order'] = v.groupby(['k', 'sid']).release_key.rank(method='dense').astype('int16')
    nrel = v.groupby(['k', 'sid']).release_key.transform('nunique')
    v['is_first'] = v.release_order == 1
    v['is_latest'] = v.release_order == v.groupby(['k', 'sid']).release_order.transform('max')
    v['vintage_kind'] = np.where(nrel > 1, 'official_rerelease', 'cutoff_chain')
    v['fy'] = fy; v['level'] = level
    v['period'] = [pd.Timestamp(int(fy[:4]), 7, 1) + pd.DateOffset(months=int(k) - 1) for k in v.k]
    return v.rename(columns={'C': 'value_cum', 'sid': 'series_id'})[
        ['series_id', 'period', 'fy', 'k', 'release_key', 'release_order', 'value', 'value_cum',
         'is_first', 'is_latest', 'vintage_kind', 'level']]

vlist = []
for fy in sorted(avail_by_fy):
    if not (P['interim'] / f'clean_{fy}.parquet').exists(): continue
    for L in (0, 2):                          # vintages for the levels used in the core benchmark; extend later
        vlist.append(build_vintages(fy, L, avail_by_fy[fy]))
vint = pd.concat(vlist, ignore_index=True)
write_parquet_atomic(vint, P['vintages'] / 'vintages_long.parquet')
kind = 'official_rerelease' if (vint.vintage_kind == 'official_rerelease').any() else 'cutoff_chain'
(P['vintages'] / 'vintage_kind.txt').write_text(kind)
print('vintage kind:', kind); print(vint.groupby('vintage_kind').size())
```

Revision statistics (only if Case A): for each (series, period) with more than one release, compute `rev = value_latest - value_first`, relative `rev / max(|value_first|, floor)` with a floor (proposal 1,000 US$ to avoid division by tiny values), and summarise the distribution by level, fiscal year and cut-off; save `vintages/revision_stats.csv`.

### 6.4 Real-time evaluation view vs final-vintage view

```python
# Cell 6.B  (untested)
def final_view(vint):
    return vint[vint.is_latest].set_index(['series_id', 'period'])['value']

def first_release_view(vint):
    return vint[vint.is_first].set_index(['series_id', 'period'])['value']

def asof_view(vint, origin, lag_months=None):
    """
    Values as they would be known at forecast origin `origin` (Timestamp = last observed month).
    Months within `lag_months` of the origin use their FIRST release (not yet revised);
    older months use the LATEST release. Months after the origin are absent.
    In Case B (cut-off chain) both views coincide in value; only availability differs.
    """
    lag_months = lag_months or CFG['realtime_lag']
    v = vint[vint.period <= origin]
    recent = v.period > origin - pd.DateOffset(months=lag_months)
    first = v[recent & v.is_first]; old = v[~recent & v.is_latest]
    return pd.concat([first, old])[['series_id', 'period', 'value']]
```

Leakage: a value revised after `origin` must not appear; Case A requires true publication dates (report id ordering is only a proxy, ASSUMPTION). If publication order cannot be established, the real-time track is reported as "proxy" or dropped (Section 11).

---

## 7. Hierarchy and series selection

### 7.1 Structure

Two views of the same data:

- **Product tree:** Total -> HS-2 -> HS-4 -> HS-6 -> HS-8.
- **Geography:** Total -> Country.
- **Grouped country x product structure (core):** Total, Country, HS-2, Country x HS-2 (bottom). The same total can be reached by summing countries or chapters first, so the structure is *grouped* rather than a single tree.
- **Deep track (sparse stratum):** Country x HS-8 series, with a residual child per touched Country x HS-2 parent, aggregating to Country x HS-2, Country, HS-2 and a "deep subset total". Its total is **not** the official total (design choice, stated in the paper).

### 7.2 Node ids and the summing matrix S

Node id format: `Total`; `C:US`; `P:03`; `C:US|P:03`; residuals use `OTHER` (`C:OTHER`, `P:OTHER`, `C:US|P:OTHER`). The summing matrix S has one row per node and one column per bottom series; `y_all = S @ y_bottom`, with S = rows of aggregation levels (top first) stacked on the identity.

**Small hypothetical example.** Two countries {A, B} and two chapters {x, y}; bottom series in the order `A|x, A|y, B|x, B|y` (4 columns). Nodes: Total (1), Country (A, B), Chapter (x, y), bottom (4) = 9 rows.

```
              A|x A|y B|x B|y
Total          1   1   1   1
C:A            1   1   0   0
C:B            0   0   1   1
P:x            1   0   1   0
P:y            0   1   0   1
A|x            1   0   0   0
A|y            0   1   0   0
B|x            0   0   1   0
B|y            0   0   0   1
```

(In the core design the bottom set is (top-N countries + `OTHER`) x (top-M chapters + `OTHER`), here 21 x 21 = 441 bottom series if the proposals N = M = 20 are kept, giving 1 + 21 + 21 + 441 = 484 nodes.)

```python
# Cell 7.A  - summing matrix (untested - run the profiling cells first)
from scipy import sparse

def build_S(bottom, level_keys):
    """
    bottom     : DataFrame, one row per bottom series, with 'unique_id' and key columns.
    level_keys : OrderedDict level_name -> list of key columns ([] means Total). Last entry must be the bottom level.
    Returns S (csr), node_index (DataFrame: unique_id, level), bottom_ids (list).
    """
    n = len(bottom)
    blocks, node_ids, node_levels = [], [], []
    for lvl, cols in level_keys.items():
        if not cols:
            ids = np.array(['Total'] * n)
        else:
            ids = bottom[cols].astype(str).agg('|'.join, axis=1).to_numpy()
        if lvl == list(level_keys)[-1]:
            ids = bottom['unique_id'].to_numpy()                       # bottom level keeps its own ids
        uniq, inv = np.unique(ids, return_inverse=True)
        blocks.append(sparse.csr_matrix((np.ones(n), (inv, np.arange(n))), shape=(len(uniq), n)))
        node_ids += list(uniq); node_levels += [lvl] * len(uniq)
    S = sparse.vstack(blocks).tocsr()
    idx = pd.DataFrame({'unique_id': node_ids, 'level': node_levels})
    assert idx.unique_id.is_unique, 'duplicate node ids across levels'
    assert (S[-n:].toarray() == np.eye(n)).all() or n > 3000
    return S, idx, bottom['unique_id'].tolist()

# hypothetical test
b = pd.DataFrame({'country': list('AABB'), 'chap': list('xyxy')})
b['unique_id'] = 'C:' + b.country + '|P:' + b.chap
b['cid'] = 'C:' + b.country; b['pid'] = 'P:' + b.chap
from collections import OrderedDict
S_t, idx_t, _ = build_S(b, OrderedDict([('Total', []), ('Country', ['cid']), ('Chapter', ['pid']), ('Bottom', ['unique_id'])]))
print(S_t.toarray().astype(int)); print(idx_t.to_string())
assert S_t.shape == (9, 4)
```

(Cross-check, optional: `hierarchicalforecast.utils.aggregate` with a spec of column tuples builds `Y_df, S_df, tags` itself; compare its S with this one on the hypothetical example. API details vary by version: verify against the installed version before relying on it.)

### 7.3 Final-vintage wide matrix and series selection

Selection uses the **training period only** (leakage rule, Section 8). It therefore needs the split dates first; run Section 8.1 (dates) before this cell, or pass `T1` explicitly.

```python
# Cell 7.B  - monthly grid of the qualifying months (untested)
qual = pd.read_csv(P['monthly'] / 'fy_qualification.csv') if (P['monthly'] / 'fy_qualification.csv').exists() else qual
qualifying = qual[(qual.chain_complete) & (qual.total_monotone) & (~qual.provisional)].fy.tolist()
print('qualifying FYs:', qualifying)               # compare with the ASSUMPTION of about 11

m = pd.read_parquet(P['monthly'] / 'monthly_long.parquet')
m = m[m.fy.isin(qualifying)]
m2 = m[m.hs_level == 2][['country_iso2', 'hs_code', 'ds', 'y', 'flag']]
GAP_FLAGS = {'missing', 'missing_cutoff', 'absent_gap'}
y2 = m2.pivot_table(index=['country_iso2', 'hs_code'], columns='ds', values='y', aggfunc='first')
g2 = m2.assign(g=m2.flag.astype(str).isin(GAP_FLAGS)).pivot_table(index=['country_iso2', 'hs_code'], columns='ds',
                                                                  values='g', aggfunc='max')
months = pd.DatetimeIndex(sorted(set(m.ds)))
y2 = y2.reindex(columns=months); g2 = g2.reindex(columns=months)
absent = y2.isna() & ~(g2.fillna(False).astype(bool))          # not listed in a qualifying year -> real zero
y2 = y2.mask(absent, 0.0)
print(y2.shape, 'implied_zero_absent cells:', int(absent.sum().sum()), 'missing cells:', int(y2.isna().sum().sum()))
```

**Core window and contiguity.** The benchmark needs contiguous months (statsforecast requires a regular grid): the core window is the **longest run of consecutive qualifying months** (computed in 8.1); other qualifying segments are kept as separate segments, not interpolated across gaps. Missing months inside the window are not filled: the series carry `NaN` and the metadata flags them; baselines that cannot handle `NaN` use the `y_filled0` convenience column documented as an imputation (never used for headline numbers without saying so).

```python
# Cell 7.C  - stratified series selection from the TRAIN window (untested)
def select_core(y2, T1, topN=None, topM=None):
    topN = topN or CFG['topN_countries']; topM = topM or CFG['topM_chapters']
    tr = y2.loc[:, y2.columns <= T1]
    byc = tr.groupby(level='country_iso2').sum().sum(axis=1).sort_values(ascending=False)
    byp = tr.groupby(level='hs_code').sum().sum(axis=1).sort_values(ascending=False)
    topC = byc.index[:topN].tolist(); topP = byp.index[:topM].tolist()
    mapc = pd.Series(np.where(y2.index.get_level_values('country_iso2').isin(topC),
                              y2.index.get_level_values('country_iso2'), 'OTHER'), index=y2.index)
    mapp = pd.Series(np.where(y2.index.get_level_values('hs_code').isin(topP),
                              y2.index.get_level_values('hs_code'), 'OTHER'), index=y2.index)
    key = pd.MultiIndex.from_arrays([mapc.values, mapp.values], names=['c', 'p'])
    Y = y2.groupby(key).sum(min_count=1)                                  # sums with NaN skipped; see n_missing below
    nmiss = y2.isna().groupby(key).sum()                                  # members missing at each month
    return Y, nmiss, topC, topP

# T1 comes from Section 8.1
Ycore, nmiss_core, topC, topP = select_core(y2, T1)
bottom = pd.DataFrame({'c': [i[0] for i in Ycore.index], 'p': [i[1] for i in Ycore.index]})
bottom['unique_id'] = 'C:' + bottom.c + '|P:' + bottom.p
bottom['cid'] = 'C:' + bottom.c; bottom['pid'] = 'P:' + bottom.p
S_core, idx_core, bottom_ids = build_S(bottom, OrderedDict([('Total', []), ('Country', ['cid']), ('HS2', ['pid']), ('Country_HS2', ['unique_id'])]))
print(S_core.shape, len(topC), len(topP), 'bottom series:', len(bottom))
sparse.save_npz(P['hierarchy'] / 'S_core.npz', S_core)
idx_core.to_csv(P['hierarchy'] / 'S_core_index.csv', index=False)
pd.Series(bottom_ids).to_csv(P['hierarchy'] / 'S_core_bottom_ids.csv', index=False, header=['unique_id'])
```

(Residual `OTHER` series are by construction `official aggregate minus selected series` when they sum all non-top members; where members are missing (`nmiss_core > 0`) the aggregate is incomplete and is flagged `agg_incomplete`.)

**Sparse HS-8 stratum (proposal: Country x HS-8).**

- Eligible: at least `sparse_min_nonzero` (12) non-zero months **in the training window**, and at least `sparse_min_observed_share` (90 percent) of training months observed (not missing), and `hs_unstable == False`.
- Stratified random sample, seeded, by ADI/CV^2 class (7.4), up to `sparse_per_class` (250) per class (all of them if fewer).
- The deep hierarchy's bottom set is the sample plus one residual child per touched (country, chapter) pair; parents are the Country x HS-2 nodes (built from the full data), then Country, HS-2 and a "deep subset total".

```python
# Cell 7.D  (untested - run the profiling cells first)
def build_deep(y8, T1, hs_unstable, classes, rng):
    """y8: wide DataFrame index=(country_iso2, hs_code[8]) columns=months, full qualifying window."""
    tr = y8.loc[:, y8.columns <= T1]
    nz = (tr.fillna(0) != 0).sum(axis=1); obs = tr.notna().mean(axis=1)
    ok = (nz >= CFG['sparse_min_nonzero']) & (obs >= CFG['sparse_min_observed_share'])
    ok &= ~pd.Series(y8.index.get_level_values('hs_code')).map(hs_unstable).fillna(False).to_numpy()
    cand = y8.index[ok.to_numpy()]
    cl = classes.reindex(cand)                           # class labels computed on train only (7.4)
    chosen = []
    for c, g in cl.groupby(cl):
        ids = list(g.index); k = min(len(ids), CFG['sparse_per_class'])
        chosen += [ids[i] for i in rng.choice(len(ids), size=k, replace=False)]
    return chosen
rng = np.random.default_rng(CFG['seed'])
# chosen = build_deep(y8, T1, hs_unstable_map, classes8, rng)     # y8 built like y2 from hs_level == 8
```

### 7.4 ADI and CV^2

For a training series `y_1..y_n` with non-zero demand occurrences at indices `t_1 < ... < t_q` (q = number of non-zero values):

- **ADI** (average demand interval) = `n / q` (equivalently the mean number of periods between non-zero demands, counting from the first observation); undefined (class `no_demand`) if q = 0.
- **CV^2** = `(sigma_nz / mu_nz)^2`, with mean `mu_nz` and standard deviation `sigma_nz` of the **non-zero** values only (undefined if q < 2).
- Classes with the commonly used cut-offs **ADI = 1.32 and CV^2 = 0.49** (from general knowledge of the Syntetos-Boylan-Croston style classification; **verify the source before citing**): *smooth* (ADI < 1.32, CV^2 < 0.49), *erratic* (ADI < 1.32, CV^2 >= 0.49), *intermittent* (ADI >= 1.32, CV^2 < 0.49), *lumpy* (ADI >= 1.32, CV^2 >= 0.49). Negative values (revisions) make CV^2 and "non-zero" ambiguous: computed on |y| and flagged.

```python
# Cell 7.E  (untested)
def adi_cv2(Y, T1, adi_cut=None, cv2_cut=None):
    adi_cut = adi_cut or CFG['adi_cut']; cv2_cut = cv2_cut or CFG['cv2_cut']
    tr = Y.loc[:, Y.columns <= T1].abs()
    n = tr.notna().sum(axis=1); nzmask = (tr > 0)
    q = nzmask.sum(axis=1)
    adi = (n / q.replace(0, np.nan))
    nzv = tr.where(nzmask)
    cv2 = (nzv.std(axis=1, ddof=0) / nzv.mean(axis=1)) ** 2
    cls = pd.Series('no_demand', index=Y.index, dtype=object)
    d = q > 1
    cls[d & (adi < adi_cut) & (cv2 < cv2_cut)] = 'smooth'
    cls[d & (adi < adi_cut) & (cv2 >= cv2_cut)] = 'erratic'
    cls[d & (adi >= adi_cut) & (cv2 < cv2_cut)] = 'intermittent'
    cls[d & (adi >= adi_cut) & (cv2 >= cv2_cut)] = 'lumpy'
    cls[q == 1] = 'single_demand'
    return pd.DataFrame({'adi': adi, 'cv2': cv2, 'adi_cv2_class': cls, 'n_obs_train': n, 'n_nonzero_train': q})
```

### 7.5 Coherence checks

Aggregates are built **from** the bottom, so S-coherence holds by construction; the informative checks compare with **independently de-cumulated official aggregates**.

1. Sum of bottom series (all countries, all chapters, no selection) vs de-cumulated `_ALL` grand total: report max absolute and relative difference per month. Nonzero difference means missing rows, non-country aggregates or revisions.
2. Per country: sum of chapters vs de-cumulated country total (hs_level 0); per chapter: HS-4 sum vs HS-2, HS-6 vs HS-4, HS-8 vs HS-6 inside a country (the cumulative versions were tested in 3.1; this repeats them on monthly values).
3. `OTHER` nodes non-negative (negative means a top series exceeds its aggregate: flag).
4. Tolerance per check: `tol_usd x (number of children + 1)` per month (rounding), larger differences are listed in `hierarchy/coherence_report.csv`.

```python
# Cell 7.F  (untested)
def coherence_report(m, Ycore, S_core, idx_core, qualifying):
    rows = []
    mm = m[m.fy.isin(qualifying)]
    tot_off = mm[(mm.hs_level == 0) & (mm.country_iso2 == '_ALL')].set_index('ds')['y'] if (mm.country_iso2 == '_ALL').any() else None
    ctry = mm[(mm.hs_level == 0) & (mm.country_iso2 != '_ALL')].pivot_table(index='country_iso2', columns='ds', values='y', aggfunc='first')
    ch = mm[mm.hs_level == 2].groupby(['country_iso2', 'ds'])['y'].sum(min_count=1).unstack('ds')
    both = ctry.index.intersection(ch.index)
    d = (ch.loc[both] - ctry.loc[both]).abs()
    rows.append(dict(check='country_total_vs_sum_chapters', max_abs=float(np.nanmax(d.values)), n_gt_tol=int((d > CFG['tol_usd'] * 98).sum().sum())))
    yb = Ycore.fillna(0).to_numpy()
    tot_bottom = yb.sum(axis=0)
    rows.append(dict(check='core_total_vs_sum_countries', max_abs=float(np.nanmax(np.abs(tot_bottom - ctry.sum(axis=0).reindex(Ycore.columns).to_numpy()))), n_gt_tol=-1))
    return pd.DataFrame(rows)
```

(The grand-total row `_ALL` is not stored as a data row in 3.1; if it is wanted here, store `stats['grand_total']` per file in the parse validation table and de-cumulate it separately; adapt this function accordingly.)

### 7.6 Series metadata table

One row per node (core and deep), columns:

`unique_id, level, track (core|deep), country_iso2, country_name, hs2, hs4, hs6, hs8, description, n_obs, n_obs_train, n_nonzero_train, n_missing, first_month, last_month, adi, cv2, adi_cv2_class, train_share_of_total, n_neg_revision, n_neg_rounding, n_implied_zero, has_gap, agg_incomplete, outlier_count, hs_unstable, quality (A|B|C), stratum (core|sparse), scale_mean_abs_train, scale_mase_train, scale_rmsse_train`.

Scales are computed in Section 8.5 (train only) and merged here. File: `hierarchy/series_metadata.parquet`.

---

## 8. Benchmark construction

### 8.1 Calendar, windows and split dates (proposals, to be set from the real coverage)

```python
# Cell 8.A  - segments, core window, split dates (untested - run the profiling cells first)
def segments(months):
    ms = pd.DatetimeIndex(sorted(months)); segs, start = [], 0
    for i in range(1, len(ms) + 1):
        if i == len(ms) or ms[i] != ms[i - 1] + pd.DateOffset(months=1):
            segs.append((ms[start], ms[i - 1], i - start)); start = i
    return segs
segs = segments(months)
print('segments (start, end, n_months):', segs)
core_start, core_end, n_core = max(segs, key=lambda s: s[2])
months_core = pd.date_range(core_start, core_end, freq='MS')
print('core window', core_start.date(), core_end.date(), n_core, 'months')

# Gate: coverage (implementation plan): fewer than about 96 months -> reduce horizons / single test year
if n_core < 96: print('WARNING: core window shorter than about 96 months: drop h=12 or use one test year')

nv, nt = CFG['val_months'], CFG['test_months']
T3 = months_core[-1]                              # end of test
T2 = months_core[-nt - 1]                         # end of validation = start of test minus 1 month
T1 = months_core[-nt - nv - 1]                    # end of train
assert months_core[0] < T1 < T2 < T3
print('train <=', T1.date(), '| valid (', (T1 + pd.DateOffset(months=1)).date(), '-', T2.date(), ') | test (',
      (T2 + pd.DateOffset(months=1)).date(), '-', T3.date(), ')')
```

Proposals: horizons h in {1, 3, 6, 12} (12 reported separately as a stress test); validation 12 months; test 24 months (two fiscal years); rolling origins every 3 months inside validation and test such that the longest horizon still fits (the final origins have only short horizons available and are used for h <= remaining months). **Out-of-time hold-out:** qualifying segments **after** the core window (for example the fiscal years after the gap) and the provisional FY2026-27 months are *frozen* and not used for any decision. Because a gap lies between them and the core window, they are evaluated as **separate short-history tasks** (train on the first part of the new segment, test on its last 12 months) or with a gap-aware horizon label; they are not forecast across the gap (the `h` would be > 12). *ASSUMPTION:* the new segment has at least 24 months; otherwise it is only an extra descriptive segment. The test window may include a COVID-19 recovery regime if the core window is as assumed: report regimes in the paper.

### 8.2 Rolling-origin table and block files

```python
# Cell 8.B  (untested)
def make_origins(T_start, T_end, step, hmax):
    """Origins o (last observed month) such that o in [T_start, T_end), every `step` months; targets o+1..o+hmax within T_end."""
    o = pd.date_range(T_start, T_end - pd.DateOffset(months=1), freq=f'{step}MS')
    rows = []
    for origin in o:
        for h in range(1, hmax + 1):
            ds = origin + pd.DateOffset(months=h)
            if ds <= T_end: rows.append((origin, h, ds))
    return pd.DataFrame(rows, columns=['origin', 'h', 'ds'])

hmax = max(CFG['horizons'])
val_o  = make_origins(T1, T2, CFG['origin_step'], hmax).assign(split='valid')
test_o = make_origins(T2, T3, CFG['origin_step'], hmax).assign(split='test')
eval_origins = pd.concat([val_o, test_o], ignore_index=True)
eval_origins = eval_origins[eval_origins.h.isin(CFG['horizons'])]
write_parquet_atomic(eval_origins, P['benchmark'] / 'eval_origins.parquet')
print(eval_origins.groupby(['split', 'h']).origin.nunique())
splits = dict(core_start=str(core_start.date()), core_end=str(core_end.date()), T1=str(T1.date()), T2=str(T2.date()), T3=str(T3.date()),
              horizons=CFG['horizons'], origin_step=CFG['origin_step'], seed=CFG['seed'])
(P['benchmark'] / 'splits.json').write_text(json.dumps(splits, indent=2))
```

### 8.3 Leakage rules (must hold; asserts in 8.6)

1. Everything that is **estimated from data** uses months `<= T1` only: top-N countries, top-M chapters, sparse eligibility and sampling, ADI/CV^2 classes, HS stability flags, outlier thresholds if any, scaling statistics, normalisation, feature statistics.
2. The same frozen selection is used for validation and test (no re-selection at later origins).
3. A forecast at origin `o` may use only `ds <= o`. In the real-time track values for months near `o` are first-release values; a value released after `o` never appears (Section 6).
4. Hyperparameters are tuned on the validation block only; the test block is touched once per method after the protocol is frozen.
5. The de-cumulation of a fiscal year uses cut-offs up to its end; **no data from a later cut-off contaminates earlier months** in the real-time view (in the final view it does, which is why the final view is labelled as analysis reference).

### 8.4 Evaluation-ready files

Long format, one row per (node, month): `unique_id, ds, y, level, track, split, y_first_release, is_missing, is_neg_revision, is_implied_zero, is_outlier, fy, in_core_window`.

```python
# Cell 8.C  (untested - run the profiling cells first)
Yb = Ycore.reindex(columns=months_core)                           # bottom, NaN preserved
Yall = pd.DataFrame(S_core @ Yb.fillna(0).to_numpy(), index=idx_core.unique_id, columns=months_core)   # NaN counted as 0 in sums
miss_cnt = pd.DataFrame(S_core @ Yb.isna().to_numpy().astype(float), index=idx_core.unique_id, columns=months_core)
agg_incomplete = miss_cnt > 0                                      # an aggregate with missing members is incomplete

long = (Yall.stack().rename('y').reset_index().rename(columns={'level_1': 'ds', 'level_0': 'unique_id'}))
long = long.merge(idx_core, on='unique_id')
long['is_missing'] = agg_incomplete.stack().reindex(pd.MultiIndex.from_frame(long[['unique_id', 'ds']])).to_numpy()
long['split'] = np.select([long.ds <= T1, long.ds <= T2], ['train', 'valid'], default='test')
long['track'] = 'core'; long['in_core_window'] = True
# first-release values (Case A only; in Case B equal to y)
long['y_first_release'] = long['y']
# (attach from vintages for the levels available; extend when Case A is confirmed)
write_parquet_atomic(long, P['benchmark'] / 'core_all_levels.parquet')
for sp in ['train', 'valid', 'test']:
    write_parquet_atomic(long[long.split == sp], P['benchmark'] / f'{sp}.parquet')
print(long.groupby(['level', 'split']).unique_id.nunique().unstack())
```

`train.parquet` holds months `<= T1`; `valid.parquet` the validation block; `test.parquet` the test block. A model fitted at origin `o` should use `core_all_levels.parquet` filtered to `ds <= o`; `eval_origins.parquet` lists which (origin, h, ds) triples to score and `test.parquet` provides the actuals. **Hold-out files** for the post-gap segments are written separately as `holdout_segments.parquet` after the protocol is frozen.

### 8.5 Scaling statistics (train only)

Raw values are stored **unscaled**; scale constants are stored per series from `ds <= T1` so evaluators and models reuse them without re-deriving.

```python
# Cell 8.D  (untested)
def train_scales(Yall, T1, m=None):
    m = m or CFG['season']
    tr = Yall.loc[:, Yall.columns <= T1]
    out = pd.DataFrame(index=Yall.index)
    out['scale_mean_abs_train'] = tr.abs().mean(axis=1)
    d_seas = tr.diff(axis=1, periods=m).abs();  d_1 = tr.diff(axis=1).abs()
    mase = d_seas.mean(axis=1)                                  # seasonal-naive in-sample scale (MASE)
    out['scale_mase_train'] = mase.where(mase > 0, d_1.mean(axis=1))      # fall back to lag 1 if zero
    out['scale_rmsse_train'] = np.sqrt((tr.diff(axis=1) ** 2).mean(axis=1))
    out['scale_zero'] = (out.scale_mase_train == 0) | out.scale_mase_train.isna()   # excluded or epsilon-handled by evaluator
    return out.reset_index().rename(columns={'index': 'unique_id'})
scales = train_scales(Yall, T1)
write_parquet_atomic(scales, P['benchmark'] / 'scales_train.parquet')
print('series with zero scale:', int(scales.scale_zero.sum()))
```

(Metric formulas (MASE, RMSSE, scaled pinball, etc.) are in `implementation_plan.md` Section 6.5; this plan only supplies the scales.)

### 8.6 Leakage and integrity asserts

```python
# Cell 8.E  (untested)
tr = pd.read_parquet(P['benchmark'] / 'train.parquet'); va = pd.read_parquet(P['benchmark'] / 'valid.parquet'); te = pd.read_parquet(P['benchmark'] / 'test.parquet')
assert tr.ds.max() <= T1 < va.ds.min() and va.ds.max() <= T2 < te.ds.min() and te.ds.max() == T3
assert set(te.unique_id) == set(tr.unique_id) == set(va.unique_id)
assert not (set(zip(tr.unique_id, tr.ds)) & set(zip(te.unique_id, te.ds)))
sel_train_only = (set(topC) == set(select_core(y2, T1)[2]))             # selection reproducible from train only
assert sel_train_only
# S reproduces aggregates
chk = (S_core @ Yb.fillna(0).to_numpy()) - Yall.to_numpy()
assert np.abs(chk).max() < 1e-6
print('shapes: train', tr.shape, 'valid', va.shape, 'test', te.shape)
```

### 8.7 Baseline-input formats (adapters only; no training here)

```python
# Cell 8.F  (untested - run the profiling cells first)
bn = pd.read_csv(P['hierarchy'] / 'S_core_bottom_ids.csv').unique_id.tolist()
S = sparse.load_npz(P['hierarchy'] / 'S_core.npz'); idx = pd.read_csv(P['hierarchy'] / 'S_core_index.csv')
full = pd.read_parquet(P['benchmark'] / 'core_all_levels.parquet')

# (1) statsforecast: columns unique_id, ds, y; one model fit per series, per origin (use cutoffs through its cross_validation or manual loop)
def sf_input(df, origin):
    d = df[df.ds <= origin][['unique_id', 'ds', 'y']].copy()
    d['y'] = d['y'].fillna(0.0)                         # documented imputation only if NaN present; count and report
    return d.sort_values(['unique_id', 'ds'])

# (2) hierarchicalforecast: Y_df, S_df (rows = all nodes in the order of S, columns = bottom ids), tags (level -> unique_ids)
S_df = pd.DataFrame(S.toarray(), index=idx.unique_id, columns=bn)
tags = {lvl: g.unique_id.to_numpy() for lvl, g in idx.groupby('level', sort=False)}
def hf_input(df, origin):
    return sf_input(df, origin)                         # same Y_df layout; reconcile with S_df/tags

# (3) LightGBM global model at the bottom level: lag features built per series with shift only (no future)
def lgb_frame(df_bottom, origin, lags=(1, 2, 3, 6, 12), roll=(3, 12)):
    d = df_bottom[df_bottom.ds <= origin].sort_values(['unique_id', 'ds']).copy()
    g = d.groupby('unique_id')['y']
    for L in lags: d[f'lag_{L}'] = g.shift(L)
    for w in roll:
        d[f'rm_{w}'] = g.shift(1).rolling(w, min_periods=1).mean().reset_index(level=0, drop=True)
        d[f'zs_{w}'] = g.shift(1).rolling(w, min_periods=1).apply(lambda x: (x == 0).mean(), raw=True).reset_index(level=0, drop=True)
    d['month'] = d.ds.dt.month; d['fy_month'] = (d.month - 7) % 12 + 1
    d = d.merge(scales[['unique_id', 'scale_mean_abs_train']], on='unique_id')       # train-only scale
    d['y_scaled'] = d['y'] / d['scale_mean_abs_train'].replace(0, np.nan)
    return d
```

(Leakage note for `lgb_frame`: rolling features use `shift(1)` before rolling, the scale comes from the train window only, and for forecasting at origin `o` the target month's features are built from values known at `o` (recursive or direct multi-horizon scheme to be chosen in the baseline plan).)

### 8.8 Real-time hold-out protocol

For every origin in `eval_origins` (test split), `realtime_snapshots.parquet` stores the as-of view (`asof_view`, 6.4): `origin, unique_id (bottom level), ds, value_asof`. Two scorings: against the **first-release** actuals and against **final-vintage** actuals. Reporting both quantifies how much revisions change the ranking. In **Case B** the snapshots differ from the final view only by availability; Track B is then reduced or dropped (Section 11).

---

## 9. Final outputs

### 9.1 Files, schemas and data dictionary

| File | Grain | Key columns |
|---|---|---|
| `interim/inventory.parquet` | one row per source file | file_name, fy, cutoff_k, release_id, part, sha256, flags |
| `interim/parsed/*.parquet` | source row | see Section 3 schema |
| `interim/cumulative_canonical.parquet` | (fy, k, series) | value_usd, release_key, neg_cumulative |
| `monthly/monthly_long.parquet` | (fy, k, series, level) | y, y_raw, flag, ds |
| `monthly/aggregates_2month.parquet` | multi-month aggregates | month_from, month_to, value_usd |
| `monthly/fy_qualification.csv` | fiscal year | chain_complete, total_monotone, provisional |
| `vintages/vintages_long.parquet` | (series, period, release) | value, value_cum, release_order, is_first, is_latest |
| `hierarchy/S_core.npz`, `S_core_index.csv`, `S_core_bottom_ids.csv` | summing matrix | sparse csr; node order = index rows |
| `hierarchy/series_metadata.parquet` | node | Section 7.6 |
| `benchmark/core_all_levels.parquet` | (node, month) | unique_id, ds, y, level, split, flags |
| `benchmark/train.parquet`, `valid.parquet`, `test.parquet` | (node, month) | same |
| `benchmark/eval_origins.parquet` | (origin, h, ds, split) | scoring triples |
| `benchmark/scales_train.parquet` | node | train-only scale constants |
| `benchmark/splits.json` | one | split dates, horizons, seed |
| `benchmark/realtime_snapshots.parquet` | (origin, bottom node, ds) | value_asof |

**Data dictionary (core columns).**

| Column | Type | Meaning | Unit/values |
|---|---|---|---|
| `unique_id` | string | node id (7.2) | `Total`, `C:US`, `P:03`, `C:US|P:03` |
| `ds` | date | month start, calendar | fiscal month k = (month - 7) mod 12 + 1 |
| `y` | float | monthly export value, final vintage, de-cumulated | US$ (nominal; unit ASSUMPTION: as in `Value US$`) |
| `y_raw` | float | monthly value before rounding-zeroing | US$ |
| `y_first_release` | float | value as first published (Case A) | US$ |
| `level` | category | Total, Country, HS2, Country_HS2 (and deep levels) | |
| `split` | category | train, valid, test | |
| `flag` | category | ok, neg_rounding, neg_revision, implied_zero_prev, missing_cutoff, absent_gap, missing | |
| `is_missing` | bool | the aggregate or value has missing members | |
| `adi`, `cv2`, `adi_cv2_class` | float, float, category | train-only intermittency descriptors | thresholds 1.32 / 0.49 (verify) |
| `quality` | category | A / B / C (5.5) | |

### 9.2 Shapes and sanity prints

```python
# Cell 9.A  (untested)
for name in ['core_all_levels', 'train', 'valid', 'test', 'eval_origins', 'scales_train']:
    f = pd.read_parquet(P['benchmark'] / f'{name}.parquet'); print(f'{name:18s}', f.shape)
meta = pd.read_parquet(P['hierarchy'] / 'series_metadata.parquet'); print('metadata', meta.shape); print(meta.level.value_counts())
full = pd.read_parquet(P['benchmark'] / 'core_all_levels.parquet')
print('months:', full.ds.nunique(), 'nodes:', full.unique_id.nunique())
print('share missing by level:'); print(full.groupby('level').is_missing.mean())
print('share negative y by level:'); print((full.y < 0).groupby(full.level).mean())
print('share zero y by level:');     print((full.y == 0).groupby(full.level).mean())
print('Total series, first 3 and last 3 months:'); print(full[full.unique_id == 'Total'].sort_values('ds').iloc[[0, 1, 2, -3, -2, -1]][['ds', 'y', 'split']])
```

### 9.3 Sanity checks list

- Coverage matrix, qualification table and recovery report exist and the assert in 5.3 passed.
- Total series is non-negative and seasonal pattern plausible on a plot (look, do not assume); no month equal to exactly the same value twice in a row for the Total (a duplicated release symptom).
- Sum of children equals parent for all nodes (8.6) and official-aggregate coherence report reviewed (7.5).
- Counts of flags per level reported (negatives, gaps, implied zeros).
- No `NaN` in train for the Total, Country and HS2 levels; if present, rule documented.

### 9.4 Definition of done (before baseline training)

- [ ] Gate status recorded (`DECISIONS.md`), `config.yaml` written.
- [ ] 229 data files inventoried; unparsed month labels = 0 or documented; .jpg excluded.
- [ ] Profiling notes written; `part_mode` decided with evidence (`split_vs_revision_test.csv`).
- [ ] Per-file parse validation reviewed; failing files resolved or excluded with reasons; rounding audit decision recorded (`tol_usd`).
- [ ] Canonical cumulative table built; releases resolved; conflicting duplicates = 0.
- [ ] Qualifying fiscal years listed; core window and split dates fixed; gap policy documented.
- [ ] Recovery test passed; negative/zero/missing counts reported; unit test on the worked example passed.
- [ ] Vintage kind determined; vintage table built; `vintage_kind.txt` written; contribution wording matches (Section 11).
- [ ] Core hierarchy: S built, coherence checks reviewed; sparse stratum selected (seeded); metadata table complete.
- [ ] train/valid/test, eval_origins, scales, splits.json written; leakage asserts passed.
- [ ] Baseline-input adapters run on one small series set (shape check only).
- [ ] Checksums and manifest written; reproducibility record complete (Section 10).

### 9.5 Packaging notes

- **Checksums:** SHA-256 of every output file in `reports/manifest.csv` (code in 10.2); the inventory already carries SHA-256 of each raw file.
- **README and metadata:** `README.md` (purpose, version, folder layout, how to load), `DATA_DICTIONARY.csv`, `CITATION` text; a machine-readable metadata file (for example Croissant JSON-LD if the target venue asks for it; **requirement to verify** per venue).
- **Licence:** only after the gate (1.1). Under outcome B release only permitted levels; under C release code plus a rebuild script and the schema, no data.
- **Raw files:** not included unless the gate allows; otherwise provide the file list with URLs/identifiers and the SHA-256 values so users can verify their own downloads.
- **Repository:** a data repository with a persistent identifier (for example Zenodo or figshare; **venue acceptance of the repository to verify**) and the code repository; store large Parquet in the data repository, not in Git (consider Git LFS only for small derived files).
- **Versioning:** semantic version in `splits.json` and README; any rule change (tolerance, canonical release, selection thresholds) bumps the minor version and is logged.

---

## 10. Colab runbook

### 10.1 Ordered notebooks and cells (times and RAM are guesses to be replaced by measurements)

| Notebook | Cells | Content | Time (guess) | RAM (guess) |
|---|---|---|---|---|
| NB00 setup | 1.A-1.D | mount, config, packages, local copy of raw | minutes | low |
| NB01 inventory | 2.A-2.E | inventory, coverage, profiling, split/revision test | 10-20 min (hashing) | low |
| NB02 parse | 3.A-3.B | per-file Parquet, validation, rounding audit | longest step; may need several sessions | below 4 GB per file |
| NB03 clean | 4.A-4.E | releases, canonical table, country, HS, lifespan | moderate | 4-8 GB at the largest year |
| NB04 decumulate | 5.A-5.C | monthly table, qualification | moderate | 6-10 GB at HS-8 (chunk if needed) |
| NB05 vintages | 6.A-6.B | vintage table, revision stats | short-moderate | moderate |
| NB06 hierarchy | 7.A-7.F, 8.A (dates) | selection, S, metadata, coherence | moderate | moderate |
| NB07 benchmark | 8.B-8.F, 9.A | splits, files, scales, asserts | short | moderate |
| NB08 package | 10.2 | manifest, README, hash (only if gate A/B) | short | low |

Dependency note: Cell 7.C needs `T1` from Cell 8.A. In the notebooks, run 8.A (dates only) at the top of NB06.

### 10.2 Failure handling

- **Session timeout or disconnect:** all long steps are per-file/per-year and skip finished outputs; re-run the notebook from its first cell.
- **Out of memory:** restart the runtime; process one fiscal year at a time; convert strings to categories; drop `description`; handle HS-8 per country chunk; write Parquet incrementally.
- **A file will not parse:** record in `parse_validation.csv`, continue, then decide (convert with LibreOffice if xlrd cannot read; document).
- **Drive I/O slow:** read from `/content/raw_local`, write outputs in batches.
- **Assert fails:** stop; the message names the cause; do not weaken the assert to proceed; fix the data or the rule and bump the version.

### 10.3 Reproducibility record (config and data hash)

```python
# Cell 10.A  (untested)
import yaml, datetime
def sha256_file(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for blk in iter(lambda: f.read(chunk), b''): h.update(blk)
    return h.hexdigest()

manifest = []
for folder in ['interim', 'monthly', 'vintages', 'hierarchy', 'benchmark']:
    for p in sorted((ROOT / folder).rglob('*')):
        if p.is_file() and p.suffix in ('.parquet', '.csv', '.npz', '.json', '.txt'):
            manifest.append(dict(path=str(p.relative_to(ROOT)), bytes=p.stat().st_size, sha256=sha256_file(p)))
pd.DataFrame(manifest).to_csv(P['reports'] / 'manifest.csv', index=False)

record = dict(date=datetime.datetime.now().isoformat(timespec='seconds'), python=platform.python_version(),
              pandas=pd.__version__, numpy=np.__version__, config=CFG,
              raw_files=int(inv.is_data.sum()), raw_sha256_of_hashes=hashlib.sha256(''.join(sorted(inv.loc[inv.is_data, 'sha256'])).encode()).hexdigest(),
              part_mode=CFG['part_mode'], splits=json.loads((P['benchmark'] / 'splits.json').read_text()))
(P['reports'] / 'run_record.yaml').write_text(yaml.safe_dump(record, sort_keys=False), encoding='utf-8')
```

`config.yaml` holds every tunable (tolerance, N, M, thresholds, seed, dates); `run_record.yaml` holds the environment, a single hash of all raw-file hashes (the "data hash") and the split dates; both go into the data package.

---

## 11. Risks and assumptions

| Assumption | How to test | Fallback |
|---|---|---|
| Redistribution allowed | Section 1.1 gate | Outcomes B/C; rebuild-script release; re-scope to a forecasting paper |
| Older .xls files share the `Country Details` layout and A:B columns | Cell 2.C profiling; 3.2 validation | Per-format parser variant; convert with LibreOffice; exclude failing years |
| `Country Details` rounding (2 decimals) is acceptable | 3.3 rounding audit | Use `8 Digit` for HS-8 with `tol=1e-6`; rebuild parents |
| Parts `_01.._06` are splits (disjoint countries) | 2.5 test, decision table | If revisions: vintages by (release_id, part); if mixed: stop and inspect |
| r-number order equals publication order | Monotonicity matrix in 2.5; sheet dates | Treat vintage as "proxy order" or drop Track B |
| Releases list only non-zero series (leading implied zero is valid) | 4.3 test via reconciliation of country totals/grand total at each cut-off | Set `leading_zero_fill=False`; months become missing |
| A complete 12-cut-off chain implies a recoverable month for every series | Recovery test; coverage matrix; R3 monotone totals | Flag as partial; two-month aggregates; exclude year |
| Total cumulative is non-decreasing | R3 in 5.3 (tolerance is a proposal) | Mark the year `revised` and exclude from core, or analyse revisions explicitly |
| Country codes are ISO-2 countries only | 4.4 (ISO check, grand-total reconciliation) | `country_map.csv` with `is_country`; drop aggregates; document |
| HS editions change at known dates; HS-6 families are stable | 4.5 birth/death clusters; Paper 6 concordance | HS-8 and HS-6 only as experimental; core uses HS-2 and countries |
| Core window long enough (about 96 months or more; proposal) | 8.1 | Horizons 1, 3, 6 only and one test year; or re-position as a quarterly study |
| Negatives are rare (below about 5 percent of non-zero bottom values; proposal) | 9.2 prints | Emphasise upper levels; HS-8 as experimental stratum |
| FY2013-14 and FY2022-23 gaps cannot be filled | 2.3 | Separate segments; no interpolation in core data; post-gap segments as short-history tasks |
| The partial FY2026-27 is provisional | Qualification table | Used only as frozen "live" extension |
| Unit is US$ nominal throughout | Profiling notes; consistency of totals across years | Document; no deflation in the core data (optional features later) |

**What to rename the contribution if only cut-off vintages exist.** If the 2.5 test and Section 6 show **no repeated releases of the same period** (Case B: `vintage_kind.txt` = `cutoff_chain`), do not claim "release vintages" or "revisions". Use a title along the lines of *"A Monthly Hierarchical Forecasting Benchmark for Bangladesh's Exports: De-cumulated Country-by-HS Series with Release-Calendar (Cut-off) Structure and Baseline Results"*, describe the vintage table as an **availability calendar** (when each month became known), drop or reduce Track B to publication-lag effects (months available at an origin), and move the revision-based research question out of the paper. If revisions exist for only some years, state the exact coverage ("official re-releases for fiscal years X to Y") rather than a blanket claim. This matches the vintage gate in `implementation_plan.md`.
