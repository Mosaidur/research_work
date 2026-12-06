# Implementation Plan: Harmonized Country-by-Product Panel of Bangladesh's Merchandise Exports (Data Descriptor)

Everything marked ASSUMPTION must be confirmed on the first profile of the files. Numbers in worked examples are HYPOTHETICAL and for illustration only. Facts about the raw files come from file names and one inspected .xlsx; the older .xls layout, the meaning of the r-numbers and the _01 to _06 parts, quantity fields and monthly fields are NOT verified.

## Step 0. Permission gate and environment

### 0.1 Licence and permission (go/no-go)
1. Write to EPB asking: may the country-wise export files be redistributed, in full or as derived data, under which licence, with what attribution? Keep the reply as a PDF in the project (not in the data repository unless allowed).
2. Search found no EPB terms of use; a data.gov.bd mirror lists licence as not specified. Until a written answer exists, treat the data as not redistributable.
3. Decision tree (summary; full tree in Step 10): permitted -> full release; partly permitted -> derived release; refused or no answer -> code-only release or a different journal route.
4. Check repository visibility now. The raw files (about 421 MB) were committed to the GitHub repository Mosaidur/research_work. Run `gh repo view Mosaidur/research_work --json visibility,licenseInfo` (or open Settings). If public: decide whether to make it private or purge files; note that removing files from history needs a history rewrite and does not recall copies already cloned. Add a LICENSE for the code and a DATA_NOTICE explaining that raw EPB files are not covered by the code licence.
5. Add `data/raw/` to `.gitignore` going forward; store raw files outside git (local drive or institutional storage), record SHA-256 hashes in a manifest that can be committed.

### 0.2 Environment
Python is not installed and pip is reportedly blocked. Options, in order of preference:
- Miniconda or Miniforge installed per-user (no admin), then `conda create -n epb python=3.11 pandas pyarrow openpyxl xlrd pandera frictionless pytest jupyter`.
- Google Colab (upload a sample first; do not upload the full raw set to a third party if licence is unclear).
- R with readxl, dplyr, arrow, janitor, validate, data.validator (alternative path).
- A python.org installer from an IT-approved source.
Pin versions in `environment.yml`. Note: xlrd 2.x reads only .xls (not .xlsx), which is what the old files need; openpyxl reads .xlsx. Large files: use `openpyxl` read-only mode or convert with LibreOffice headless if a file is too slow.

### 0.3 Project layout
```
epb_panel/
  config/config.yml        # paths, tolerances, mappings
  data/raw/                # not in git
  data/interim/            # per-file parsed parquet
  data/processed/          # release tables
  src/                     # inventory.py, parse_xlsx.py, parse_xls.py, clean.py, harmonise.py, validate.py, package.py
  tests/
  reports/                 # validation outputs
  environment.yml  Makefile  README.md  LICENSE
```

## Step 1. File inventory

### 1.1 Filename parser
Pattern from names: `<FY>_<FY long>-(<Bengali period>)_r<report id>_<NN part>_Country_Wise_Export_Goods[...]`. ASSUMPTION regex (adjust after listing names):
```
^(?P<fy>\d{4}-\d{2})_(?P<fy_long>[\d\-]+)-\((?P<period>[^)]+)\)_r(?P<rid>\d+)(?:_(?P<part>\d{2}))?_Country_Wise_Export_Goods.*\.(?P<ext>xlsx?|XLSX?)$
```
Unmatched names go to an `anomalies` table, not silently dropped. Output `file_inventory.csv`: file_name, size_bytes, sha256, ext, fy, period_raw, period_start_month=July (July-start assumption), cutoff_month (after mapping), report_id, part, is_multi_part, modified_time.

### 1.2 Coverage matrix
Pivot fiscal year x cutoff month (July only, July-August, ..., July-June) with counts of files. From file names only, files per fiscal year were: FY2010-11: 1; FY2011-12: 12; FY2012-13: 12; FY2013-14: 1; FY2014-15: 12; FY2015-16: 72; FY2016-17: 12; FY2017-18: 12; FY2018-19: 13; FY2019-20: 12; FY2020-21: 12; FY2021-22: 12; FY2022-23: 5; FY2023-24: 12; FY2024-25: 12; FY2025-26: 13; FY2026-27: 4 (partial). These counts sum to 229; with the one .jpg the folder has 230 items. Recompute with code.

### 1.3 Anomalies to resolve
- FY2010-11 (1 file) and FY2013-14 (1 file): likely only one cutoff period (probably full-year) present, or missing months. Determine which period each file covers; check EPB portal for the rest. Do not assume missing means not published.
- FY2022-23 (5 files): gap of seven periods; same check.
- FY2015-16 (72 files): 12 periods x 6 parts (_01 to _06). ASSUMPTION: the parts split one large report into pieces (for example by country alphabet or by HS range). Test: do parts of one period have disjoint country sets, or the same countries with different HS ranges? Is the sum of part totals consistent with the period total? If the parts overlap, de-duplicate.
- FY2018-19 (13) and FY2025-26 (13) have one extra file: find out whether the extra is a duplicate, a revision (different r-number), or a differently named period.
- FY2026-27 (4 files): partial year; include as provisional, flagged.
- .jpg screenshot: exclude from parsing; keep in the inventory with status `excluded_not_data`.
- Formats: .xls (binary OLE) for early years up to FY2017-18 or FY2018-19; .xlsx later.
- r-numbers: ASSUMPTION that they are report ids that stay fixed within a year or change between periods; tabulate r-number by fiscal year and period.

Deliverables: `file_inventory.csv`, `coverage_matrix.csv`, `anomalies.csv`, a heatmap figure.

## Step 2. Parsing rules

### 2.1 .xlsx (layout seen in one file)
Sheets: `Country Details`, `Country Summary`, `2 Digit`, `4 Digit`, `6 Digit`, `8 Digit`. Read `Country Details` as the primary, row-wise table with all levels; use the other sheets for cross-checks (see Step 6). Read with `header=None`, all cells as strings, so codes keep leading zeros.

Country Details structure (observed): a country row such as `AE: UNITED ARAB EMIRATES` with a US$ total, followed by rows for HS chapter, heading, subheading and tariff line, each with a US$ value; level indicated by code length.

ASSUMPTION regexes (confirm after profiling):
```
COUNTRY_ROW = r'^\s*([A-Z]{2})\s*:\s*(.+?)\s*$'
HS_ROW      = r'^\s*(\d{2}|\d{4}|\d{6}|\d{8})\s*[:\-]?\s*(.*)$'
```
Level = len(code) // 2 mapped to HS-2, 4, 6, 8. Rows matching neither (titles, totals, blanks, notes) are logged with row number, never silently dropped. Pitfalls: codes stored as numbers (leading zero lost for chapters 01 to 09; restore by zero-padding to the nearest of 2, 4, 6, 8 only if the column is numeric, and verify against the 2 Digit sheet); a country code with letters outside A-Z (for example special codes); values with thousands separators or text.

State machine: iterate rows; on COUNTRY_ROW set current country and record its total as `country_total_reported`; on HS_ROW emit (country, code, level, description, value). Track the last seen ancestors to fill `hs2`, `hs4`, `hs6` columns by slicing the code.

### 2.2 .xls (binary OLE; not yet opened)
Use `xlrd` (2.x supports .xls only). ASSUMPTION: same sheet names and the same row layout; the column positions, the sheet count, and the number of rows (65,536-row limit of the old .xls format!) may differ. If a country block exceeds 65,536 rows the old format would have forced splitting; this could be the reason for multi-part files such as the 72-file FY2015-16 set (hypothesis only; test it). Profile first: list sheet names, nrows, ncols, first 20 rows, for every .xls; cluster files by layout signature (sheet names tuple + column count + header text). Write one parser per distinct signature. If xlrd fails, convert with LibreOffice headless to .xlsx (`soffice --headless --convert-to xlsx`) and re-run the .xlsx parser; document this in the Methods.

### 2.3 Multi-part files (_01 to _06)
1. Parse each part independently to `data/interim/<file>.parquet`.
2. For each (fy, period, report id): compare country sets and code sets across parts. Cases: disjoint countries (concatenate), same countries with disjoint HS ranges (concatenate), overlapping rows (de-duplicate: keep identical rows once; if values differ, flag and keep the one from the highest part number or latest modified time, as an ASSUMPTION to review).
3. Check completeness: sum of part country totals versus the Country Summary of any part or versus the nearest complete release.
4. Record `n_parts_expected`, `n_parts_found` in the inventory.

### 2.4 Parser outputs and tests
Interim schema: source_file, sheet, row_number, country_iso2, country_name_raw, hs_code, hs_level, description_raw, value_usd_raw, country_total_reported. Unit tests (pytest) with small synthetic workbooks that mimic the layout, and with 2 to 3 real sample files kept outside git (or a trimmed, licence-cleared fixture). Test cases: leading zeros, blank rows, a country with no products, negative value, text in value cell.

## Step 3. Cleaning

3.1 Period labels. Build a mapping table (config) from raw period strings to a canonical cutoff month number 1 to 12 in fiscal order (July = 1). Include Bengali names and English names, and known spelling variants: for example ফ্রেবুয়ারি versus ফেব্রুয়ারি, জানুয়ারী versus জানুয়ারি, stray virama marks. Normalise Unicode (NFC), strip zero-width characters, collapse whitespace and map by lookup. Unmapped labels fail the build and are listed for manual mapping; do not guess. Verify each file's cutoff month against file ordering of report ids or modified times.

3.2 Fiscal-year definition. Bangladesh fiscal year July to June (consistent with the July-start reports); derive `fy_start_year`, `fy_label` such as `2015-16`. A full-year release is the July-June period.

3.3 Duplicates and revisions. When the same (fy, cutoff, country, code) appears in more than one file (different report ids, or re-uploads), apply the ASSUMPTION rule: keep the latest report by report id, and if report id is not ordered, by file modified time; store all candidate values in a `revisions` side table with differences. Report the number of conflicting keys. Do not average.

3.4 Negative and missing values. Keep raw values in `value_usd_raw`. Never replace negatives silently; flag `flag_negative`. Distinguish: (a) key absent in the release (missing), (b) key present with value 0, (c) key present with blank. In the tidy table keep zero as zero and absent as no row; provide an optional "zero-fill" helper in the code, not in the release.

3.5 Country-name and ISO harmonisation. The country row carries ISO2 plus a name. Build `dim_country`: iso2, iso3 (from a reference list such as ISO 3166 or pycountry), name_canonical, name_variants_seen, region (optional), is_aggregate flag. Resolve name variants for one ISO2 across years; flag cases where one ISO2 maps to several names or one name to several codes. Handle territories and non-ISO codes (for example codes for unspecified origin or ship stores) by flagging, not deleting. Historical changes (for example country splits) are recorded in notes, not retrofitted.

3.6 Aggregate or regional rows. Detect rows whose code is not ISO2 or whose name contains words such as total, world, region, others; keep them in a separate table `aggregate_rows`, excluded from sums to avoid double counting.

3.7 Value types. Parse to numeric (decimal); strip thousands separators; check that the unit is US$ (the sheet labels say US$ in the observed .xlsx; confirm for .xls). Store integer cents only if values are non-integers.

## Step 4. Harmonisation

4.1 HS editions. ASSUMPTION (verify against the files and national tariff documents): the series spans HS2012, HS2017 and HS2022 editions. First find the actual boundaries: compare the HS-6 code sets between consecutive years; a spike in codes appearing or disappearing at a fiscal-year boundary indicates an edition change (for example around FY2017-18 and FY2022-23; these are guesses).

4.2 Concordance. Harmonise at HS-6 only. Use WCO correlation tables between editions (published by the WCO; UNSD derives conversions to earlier editions and notes one-to-one, split, merge and many-to-many relationships). Method options: (a) map everything to a reference edition (latest, HS2022) with many-to-many handled via a Pierce and Schott style grouping (merge codes into chains of linked codes so a chain is a stable unit); (b) keep source codes and add `hs6_chain_id`. Prefer (b) so users can choose. Provide `hs_concordance.csv`: hs_edition_from, code_from, hs_edition_to, code_to, relation_type, chain_id. Run a check: for every year, share of value mapped to a chain (target: report the actual share).

4.3 National 8-digit tariff lines. Digits 7 and 8 are national extensions and are not covered by WCO tables; they can change when the national tariff changes. Do not harmonise them. Keep `hs8_source` with the first 6 digits as `hs6_source` and add `hs8_persistent` flag for lines present in every fiscal year. Report the number of persistent lines and of lines born or dying, per year (interpreted carefully: births and deaths may be code changes, not product changes; Van Beveren et al., 2012, show spurious adding and dropping when codes are not concorded).

4.4 Currency and value basis. Values are US$ as released; confirm in sheet headings whether FOB or other basis is stated (Not verified). Keep nominal US$; no deflation in the release; optional deflator table as a separate file.

4.5 Fiscal year and calendar year. Provide `fy_label`; provide a helper for calendar year conversion for annual users, with a caution that only July-June totals are exact.

## Step 5. Organising the data

### 5.1 Tidy long table `fact_export`
| Column | Type | Unit or values | Key | Notes |
|---|---|---|---|---|
| fy_label | string | e.g. 2015-16 | PK | July-June |
| fy_start_year | int | year | PK part | |
| cutoff_month | int | 1 to 12, July = 1 | PK | cumulative period end |
| country_iso2 | string(2) | ISO 3166 alpha-2 | PK | |
| hs_code | string | 2, 4, 6 or 8 digits | PK | text, keep zeros |
| hs_level | int | 2, 4, 6, 8 | PK part | |
| hs2, hs4, hs6 | string | ancestor codes | | |
| value_usd_cum | decimal | US$ cumulative since 1 July | | as released |
| value_usd_period | decimal | US$ in the month | | de-cumulated, nullable |
| flag_negative_period | bool | | | revision signal |
| flag_revised | bool | | | superseded value existed |
| source_file | string | file name | FK | provenance |
| source_row | int | | | |
| release_id | string | report id and part | FK | |
| edition_hs6 | string | assumed HS edition | | |
| hs6_chain_id | string | concordance chain | | |

### 5.2 Dimension and support tables
`dim_country`, `dim_hs` (code, level, description by year, hierarchy parent), `dim_period` (fy, cutoff_month, month names Bengali and English), `file_inventory`, `revisions`, `aggregate_rows`, `hs_concordance`, `validation_results`.

### 5.3 Storage, naming, versioning
- Partitioned Parquet: `fact_export/fy=2015-16/cutoff=03/part-0.parquet` (pyarrow, snappy). Also provide CSV (UTF-8, comma, header row) for the annual July-June cut, for users without Parquet. Estimate size after the first full parse; do not quote a size before then.
- File names: `bd_epb_export_panel_v1.0.0_fact_export_fy2015-16.parquet`.
- Semantic versioning: major for schema change, minor for new fiscal years or new files, patch for corrections. `CHANGELOG.md`.
- Hierarchy tables allow rolling HS-8 up to HS-2 without parsing codes.
- Provide an annual table `fact_export_annual` that uses only the July-June (cutoff 12) release, and a monthly table `fact_export_monthly` produced by de-cumulation (marked derived and revision-flagged).

## Step 6. Technical validation

Run all checks in `validate.py`; save results in `validation_results` (check_id, scope, n_tested, n_pass, n_fail, tolerance, examples). Report failures openly in the paper.

### 6.1 Parent equals sum of children
For a country c, release r, parent code p at level L, children K at level L+1 whose code starts with p:
`gap = value(p) - sum_k value(k)`; relative gap `rg = |gap| / max(value(p), 1)`.
Pass if `rg <= tol` (start with tol = 0.001 or an absolute gap below 1 US$ for rounding; tune after profiling; ASSUMPTION). Caution: if children lists are filtered (for example only non-zero), missing children produce gaps; if parents contain residual lines not listed, gaps are structural and should be documented.
Hypothetical example (not data): parent HS-4 "6109" = 1,000,000 US$; children 610910 = 600,000, 610990 = 399,999 -> sum 999,999; gap 1; rg = 0.000001; pass. Another hypothetical: parent 2,000,000; children sum 1,700,000; rg = 0.15; fail; log it.

### 6.2 HS-2 sum equals country total
`sum over HS-2 codes of value = country_total_reported`; same tolerance. Hypothetical: HS-2 sum 5,000,000 vs reported 5,000,300; rg = 0.00006; pass.

### 6.3 Country totals versus the Country Summary sheet
Compare each country total in `Country Details` with the same country's total in `Country Summary` (and with the 2, 4, 6, 8 Digit sheets, which should agree with the sum over countries of the respective level). Hypothetical: Details 120,000; Summary 120,000; equal. Count mismatches by file.

### 6.4 Cross-release consistency
Within a fiscal year, cumulative values must be non-decreasing in cutoff month for each key: `cum(m) >= cum(m-1)`. Violations are revisions or errors; count and list. De-cumulated period value `x(m) = cum(m) - cum(m-1)` with `x(1) = cum(1)`. Hypothetical: cum(Jul-Aug) = 10,000, cum(Jul-Sep) = 9,500 -> x = -500, flagged. Also check that the July-June release total equals the sum of de-cumulated months by construction (identity check on the code).
Also compare the same period if it appears in two reports (different report ids): relative difference `|a-b| / mean(a,b)` per key.

### 6.5 Year-over-year plausibility
For each country and HS-2, compute growth `g = value(t)/value(t-1) - 1` on full-year values; flag extreme ratios (for example above the 99.5th percentile of log ratios, or more than a factor of 10 with a base above a minimum threshold; thresholds to set after profiling). Flags are reviewed manually, not auto-corrected. Known shocks (COVID-19 in 2020; disruption in 2024) should appear as broad, not isolated, movements.

### 6.6 Optional mirror comparison with UN Comtrade (HS-6)
Compare Bangladesh's EPB exports to partner p at HS-6 with partner p's reported imports from Bangladesh (Comtrade). Convert fiscal year to a calendar-year comparison only for aggregate levels (a July-June year does not align with a calendar year; use the sum of two overlapping halves only with monthly data, or compare July-June to the average of two calendar years as a rough check, labelled so). Metric: `rd = |a - b| / ((a + b)/2)` (relative difference, symmetric). Hypothetical: EPB 100, Comtrade mirror 130 -> rd = 30/115 = 0.26. Alternative metric used by the OECD: `|a - b|/(a + b)` = 0.13. Interpretation: differences arise from CIF versus FOB, partner attribution (origin versus last known destination), re-exports, classification differences and timing; so a large rd is not an EPB error. Use only the top partners and top HS-6 codes; report median and interquartile range of rd. Comtrade access may need an API key or premium bulk access (the Harvard datasets note a premium Comtrade package for bulk download); the Harvard Growth Lab files at HS-6 or BACI could be used instead if their licence permits and coverage matches (check).

### 6.7 Additional checks
- Uniqueness of the primary key; no duplicate rows.
- Code validity: every HS-6 code exists in its edition's code list (WCO), flag invalid.
- Hierarchy integrity: every HS-8 has an HS-6 parent present in the same country block.
- Country integrity: all ISO2 codes valid; count of countries per year.
- Coverage: number of countries and codes per fiscal year; compare with the coverage matrix.
- Reproducibility: rebuild twice, compare file hashes.

## Step 7. Summary statistics and figures

Tables: file counts by year and format; rows by year and level; number of countries and HS-8 codes per year; validation pass rates; top destinations and top HS-2 chapters by full-year value (descriptive only; no new-insight claims, since Scientific Data excludes extensive analyses).
Figures: (1) coverage heatmap, fiscal year x cutoff month; (2) pipeline flow diagram; (3) number of HS-6 and HS-8 codes per year with edition boundaries; (4) distribution of parent-child relative gaps (log scale); (5) mirror relative-difference distribution (if run); (6) share of value by HS-2 chapter over years. Use matplotlib or plotnine; colourblind-safe palette.

## Step 8. Packaging, FAIR and code

- README: purpose, source and date accessed, coverage, how files were built, schema, known issues, citation, contact.
- Licence: only the licence EPB permits for data (Step 0). Code under an OSI licence (for example MIT or Apache-2.0).
- Metadata: `datapackage.json` (Frictionless) and a DataCite-style JSON (title, creators, description, dates, rights, related identifiers, version).
- Checksums: SHA-256 for every released file in `CHECKSUMS.txt`; `file_inventory` carries raw file hashes.
- Repository options (check each one's current terms): Zenodo (DOI, versioning, general), Figshare, Harvard Dataverse, Mendeley Data (named by Data in Brief as the generalist option). Scientific Data wants a public, community-recognised repository with data deposited before peer review (private reviewer access allowed until publication, per the search summary); check the journal's list of recommended repositories.
- Code repository: GitHub with a tagged release archived on Zenodo; Makefile targets `inventory`, `parse`, `clean`, `harmonise`, `validate`, `package`; config-driven tolerances; pytest tests; GitHub Actions workflow running unit tests on synthetic fixtures (raw data not in CI); `environment.yml` or `renv.lock`.
- FAIR: Findable (DOI, rich metadata), Accessible (open protocol, stable repository), Interoperable (open formats, ISO and HS standards, data dictionary), Reusable (licence, provenance, versioning).
- Tools: pandas, xlrd, openpyxl, pyarrow, pandera (schema checks) or great_expectations, frictionless (data package validation), pytest; R alternatives: readxl, arrow, validate, frictionless R package.

## Step 9. Data-paper writing checklist

General: abstract within the journal limit (170 words for Scientific Data per search summary); sections in the order of research_plan section 10; every number in the paper produced by code; limitations stated; no claims of new economic findings.
Scientific Data specific (confirm each on the current guide): repository link and DOI present before submission; private reviewer link prepared; Code Availability statement; Data Availability statement; licence statement and EPB permission described; Technical Validation contains quantitative checks; Usage Notes explain pitfalls; figures and tables referenced; title length per guideline (about 110 characters recommended per search summary); APC and waiver check; competing interests; author contributions (CRediT).
Data in Brief fallback: use the official template; title must contain data or dataset; avoid the words study, results, conclusions; ethics and CRediT statements; specialised repository preferred, else Mendeley Data.
Pre-submission: ask a colleague to rebuild from the code; run a reference check; verify every DOI in the reference list.

## Step 10. Risks and decision tree

```
EPB licence reply?
 |- Full redistribution allowed -> release full panel (CC BY or EPB-specified) -> Scientific Data
 |- Derived or aggregated only -> release HS-6 annual (or the allowed subset) + code -> Scientific Data if repository and licence rules are met, else Data in Brief
 |- Attribution/non-commercial only -> check whether target repository and journal accept the restriction -> else fall back
 |- Refused or no reply by week 8 -> release code + schema + download-and-parse pipeline (Data Science Journal or a software/method paper) ; ask editors about restricted-data route
Repository public with raw EPB files?
 |- yes and no permission -> make private / remove files; log the decision
```
Other risks: .xls layout surprises (profile early); cumulative revisions (flag); HS ambiguity (HS-6 only); time overrun (parse FY2015-16 last, it has 72 files); journal scope (keep descriptive).

## Step 11. Deliverables checklist and effort estimate

| Deliverable | Done when | Effort (person-days, estimate) |
|---|---|---|
| Licence request and repo check | Written EPB reply or documented no-reply; repo visibility recorded | 2 plus waiting |
| Environment | Conda or Colab running; versions pinned | 1 |
| Inventory and coverage | Three CSV files and heatmap | 3 |
| Parsers (xlsx and xls) with tests | All files parse or are logged | 10 |
| Cleaning and harmonisation | Mapping tables reviewed; concordance built | 8 |
| Tidy tables and dictionary | Schema validated by pandera | 4 |
| Validation suite and report | All checks run; results table | 6 |
| Mirror comparison (optional) | Comtrade data pulled; metrics | 4 |
| Figures and statistics | Six figures, tables | 3 |
| Packaging and deposit | README, metadata, checksums, DOI draft | 3 |
| Paper draft and checklist | Full manuscript, journal checklist done | 10 |
| Total | | about 54 person-days plus waiting (planning estimate, not measured) |
