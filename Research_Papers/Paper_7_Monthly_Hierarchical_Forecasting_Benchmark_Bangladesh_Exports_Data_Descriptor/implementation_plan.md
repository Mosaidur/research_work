# Implementation Plan: Monthly Hierarchical Forecasting Benchmark for Bangladesh's Exports

Companion to research_plan.md and Literature_Review.docx in this folder. Written 6 December 2026.

## Conventions and status of knowledge

- **Verified by inspection (file names only):** 230 files in C:\Resreach\data\raw (131 .xls, 98 .xlsx, 1 .jpg), about 421 MB. Name pattern: fiscal year, long fiscal year, Bengali period in brackets, r-number (report id), two-digit part number, `Country_Wise_Export_Goods`. Files per fiscal year (names only): FY2010-11: 1; FY2011-12: 12; FY2012-13: 12; FY2013-14: 1; FY2014-15: 12; FY2015-16: 72 (12 periods x 6 parts); FY2016-17: 12; FY2017-18: 12; FY2018-19: 13; FY2019-20: 12; FY2020-21: 12; FY2021-22: 12; FY2022-23: 5; FY2023-24: 12; FY2024-25: 12; FY2025-26: 13; FY2026-27: 4 (partial).
- **Verified in one .xlsx:** sheets Country Details, Country Summary, 2 Digit, 4 Digit, 6 Digit, 8 Digit; country rows (ISO2 plus name) followed by HS 2/4/6/8-digit rows with US$ values.
- **NOT verified (all marked ASSUMPTION below until checked):** older .xls layout; meaning of r-numbers; meaning of parts _01 to _06 (splits of one workbook or revisions); whether multiple files for one period are revisions; existence of quantity or monthly fields; value unit consistency; HS editions (HS2012, HS2017, HS2022 assumed); the real number of recoverable months.
- Python is not installed on the author's machine and pip is reportedly blocked. Plan for conda (Miniforge installer), Google Colab, or R.
- All numbers in worked examples are **hypothetical**. Thresholds and parameter values named as proposals are proposals, not results.

## Step 0: Permissions gate and environment

**0.1 Licence and permission gate (do first; go/no-go).**
1. Open the EPB export data pages (example period page: epb.gov.bd, "epb_export_data" path) and look for a copyright, disclaimer or terms-of-use link. A search on 6 December 2026 found the period pages and file lists but no terms: record "Not accessed / not stated" until read.
2. Email or write to EPB (and, if needed, the Ministry of Commerce) asking: may derived monthly series and the hierarchy be redistributed under an open licence, with attribution; is the raw file redistribution allowed; is there a preferred citation. Keep the reply in the project record.
3. Check the visibility of the author's GitHub repository that contains the 421 MB of raw data. If it is public and the licence is unclear, switch it to private until the gate is cleared (or remove raw files from the public history using proper tooling after taking a backup). This step needs the author's account; it is not done here.
4. Record the decision in a file `DECISIONS.md` with date and evidence.

**Decision tree.**
- A. Redistribution allowed, open licence: proceed to full release.
- B. Allowed only for aggregated or derived data: release monthly series at levels permitted (for example country and HS-2 and HS-4), withhold raw files and fine HS-8 values if prohibited.
- C. Not allowed or no reply within 4 weeks: release code, schema, checksums and a script that rebuilds from user-downloaded EPB files; re-scope to a forecasting paper with a protocol (International Journal of Forecasting) instead of a Scientific Data Data Descriptor, because Scientific Data requires public availability on acceptance (search extract of nature.com pages).

**0.2 Environment.**
- Option 1 (local): install Miniforge (conda-forge) for Windows; create `env-epb-bench` with Python 3.11 (proposal); install packages from conda-forge where possible: pandas, numpy, scipy, xlrd (for .xls), openpyxl (for .xlsx), pyarrow, statsmodels, statsforecast, sktime, hierarchicalforecast, lightgbm, scikit-learn, pytest, matplotlib. Optional: neuralforecast, torch, chronos-forecasting, timesfm (check availability and licence of each).
- Option 2: Google Colab for compute-heavy steps (LightGBM grid, neural models, foundation models); store data on Google Drive; pin versions with `pip freeze`.
- Option 3 (R): packages forecast, fable, fabletools, tsibble, hts, thief, tsintermittent or forecast::croston; readxl for .xlsx and .xls; arrow for parquet. R reproduces ETS/ARIMA/MinT (hts and fabletools) and can be a cross-check of the Python results.
- Pin everything in `environment.yml`; record Python and package versions in the manifest.
- Repository layout: `data/raw` (read-only, never edited), `data/interim`, `data/processed`, `src/epbbench/`, `configs/`, `tests/`, `notebooks/`, `docs/`.

## Step 1: Inventory and which fiscal years qualify for a monthly series

**1.1 Build the inventory table** (one row per file) from file names only first: `file_name, extension, size_bytes, fiscal_year, fy_long, period_label_raw, period_label_normalised, cutoff_month_index (1=Jul ... 12=Jun), report_id (r number), part_no, sha256`. Normalise Bengali month names (variants such as জানুয়ারী and জানুয়ারি, ফ্রেবুয়ারি and ফেব্রুয়ারি, stray joiner characters). Map to cut-off month index: period "July" = 1, "July-August" = 2, ..., "July-June" = 12. Some labels are English (ASSUMPTION from earlier notes). Flag unparsed names for manual review. Treat the .jpg as non-data (record and exclude).

**1.2 Coverage matrix.** A fiscal-year by cut-off matrix (rows FY2010-11 to FY2026-27, columns 1 to 12) with entries: number of files, number of distinct report ids, parts present. Compute from names, then update after content parsing (the period in the file may differ from the label; ASSUMPTION).

**1.3 Qualification rules for a fiscal year to enter the monthly series.**
- R1: all 12 cumulative cut-offs present (so that each of the 12 months is a difference of two successive releases, with July as the first cumulative value).
- R2: for each cut-off, a complete release (all parts needed to cover all countries and HS sheets, after the split/revision test in Step 4).
- R3: cumulative values are non-decreasing at the total level except within a stated tolerance (revision check, Step 3.4).
- R4: parse validation passes (Step 8 tests).
- A fiscal year failing R1 may still contribute **partial** months: if cut-offs k-1 and k are both present, month k is recoverable; if cut-off k is missing, months k and k+1 cannot be separated, only their sum m_k + m_{k+1} = C_{k+1} - C_{k-1}. Release such sums as flagged "two-month aggregate" records, not as monthly values.

**1.4 Treatment of specific years (by file counts; confirm after parsing).**
- FY2010-11 (1 file): cannot yield months unless that single file is a full-year cumulative; then it gives one annual value (useful for Paper 6, not for the monthly series). Exclude from monthly series.
- FY2013-14 (1 file): same; exclude from monthly series. A missing fiscal year breaks continuity: the benchmark must handle a gap (flag, do not interpolate in the core data).
- FY2015-16 (72 files = 12 periods x 6 parts): likely a full year; the 6 parts need the split/revision test (Step 4). If parts are splits, concatenate; if revisions, treat as vintages.
- FY2018-19 (13 files) and FY2025-26 (13 files): one extra file; find out whether it is a duplicate, a different report type or a vintage.
- FY2022-23 (5 files): files for July, July-September, July-May and others were seen in the portal search (period pages exist), but only 5 are in the folder: months can be recovered only between adjacent present cut-offs; probably exclude from the monthly series, or include only as aggregates. Option: download the missing cut-offs from the EPB portal if they exist online (needs permission check and a download decision by the author).
- FY2026-27 (4 files, partial): can give months 1 to 4 at most (if cut-offs 1 to 4 are present). Include only completed months, flagged "provisional". Because it is the latest data, it can be used as an out-of-time hold-out later (do not tune on it).
- Likely qualifying (by names only): FY2011-12, 2012-13, 2014-15, 2016-17 to 2021-22, 2023-24, 2024-25 and possibly 2025-26, i.e. about 11 to 12 fiscal years and about 130 to 140 months. **Unverified**, to be replaced by the coverage matrix.

**1.5 Deliverable.** `reports/coverage_matrix.csv` and `reports/coverage_matrix.png`; a short table in the paper.

## Step 2: Parsing (shared with the Paper 6 pipeline)

Use one parser for both papers; develop in a shared package `epbparse` (or the shared repository). Assumptions to confirm are listed after the steps.

**2.1 Read.** `.xlsx` via openpyxl (read-only mode, values only); `.xls` via xlrd (version 1.2 or a conversion with LibreOffice if xlrd cannot read; check). Parse sheet by sheet; keep sheet names.

**2.2 Row grammar** (from the one inspected workbook): detect codes by regex such as `^([A-Z]{2}|\d{2,8}):` as in the earlier plan; two-letter code = country row; digit codes of length 2, 4, 6, 8 = HS level. Store `level` from code length. Descriptions are kept as text.

**2.3 Output long table** `parsed_rows`: `file_id, sheet, row_no, country_iso2, country_name, hs_code, hs_level, description, value_usd, source_cutoff, fiscal_year`. Values read as numbers; strings with commas converted; blanks kept as null (not zero).

**2.4 Check against the summary and level sheets.** For each file compare: country totals in Country Details with Country Summary; sum of HS-2 rows with country total; sheets 2 Digit, 4 Digit, 6 Digit, 8 Digit versus the HS rows inside Country Details (these may be the same data at one level each, or may be global aggregates; ASSUMPTION: they are per-level listings).

**2.5 Assumptions to confirm (write answers in `docs/data_notes.md`):**
1. Older .xls layout equals the .xlsx layout (sheets, row grammar).
2. Meaning of r-number (a report id that increases with time? one id per period?).
3. Meaning of parts _01 to _06 (splits by sheet or by country set, or different report versions).
4. Whether multiple files with the same fiscal year and cut-off are revisions.
5. Units: US$ in all years (the sheets state US$ in the one workbook); are values in whole US$ or thousands or millions in older files?
6. Presence of quantity fields (none seen in the inspected workbook).
7. Treatment of country codes over time (new or renamed countries; Not stated).
8. HS edition per fiscal year (HS2012, HS2017, HS2022 assumed) and how EPB moved between editions.
9. Whether the cumulative file is "exports to date" computed from the same underlying data each time (so revisions arise) or an independently compiled report.

**2.6 Performance.** 421 MB of spreadsheets: parse once, write parquet partitioned by fiscal year and cut-off; use multiprocessing across files; log parse time and failures; no manual editing of files.

## Step 3: De-cumulation (explicit formulas)

**3.1 Notation.** For a series s (any hierarchy node), fiscal year Y, cut-off index k = 1..12 (1 = July) and release v: C_{s,Y,k}^{(v)} = cumulative value from 1 July of Y up to the end of month k as published in release v. Monthly value for month k:

- m_{s,Y,1} = C_{s,Y,1}  (July is the first cumulative value)
- m_{s,Y,k} = C_{s,Y,k} - C_{s,Y,k-1}  for k = 2..12

Calendar month mapping: k = 1..6 are July to December of the first calendar year of the fiscal year, k = 7..12 are January to June of the next. The monthly index t is the calendar month.

**3.2 Which releases to difference.** Two documented variants:
- **Final-vintage series (analysis reference):** use the latest available release for each cut-off: m^{final}_{k} = C_k^{(latest)} - C_{k-1}^{(latest)}.
- **First-release series (real-time):** the value that would have been seen when cut-off k was first published: m^{first}_{k} = C_k^{(first)} - C_{k-1}^{(latest available at the time C_k was first published)}. Any revision of earlier months then shows up inside the new month. Implementation depends on release dates; if no publication dates exist in files (ASSUMPTION: they do not), use the release order given by r-number or file metadata, after confirming it is meaningful (Step 4).

**3.3 Re-accumulation identity (used for validation).** For every Y and k: sum_{j<=k} m_{s,Y,j} = C_{s,Y,k} by construction. A failed identity means a code error.

**3.4 Worked numeric example (hypothetical).** Series: exports of one HS-2 chapter to one country, US$ thousand.

| Cut-off k | Period label | Cumulative C_k |
|---|---|---|
| 1 | Jul | 100 |
| 2 | Jul-Aug | 210 |
| 3 | Jul-Sep | 300 |
| 4 | Jul-Oct | 295 |
| 5 | Jul-Nov | 295 |
| 6 | Jul-Dec | 410 |

Monthly values: m_1 = 100; m_2 = 210 - 100 = 110; m_3 = 300 - 210 = 90; m_4 = 295 - 300 = -5; m_5 = 295 - 295 = 0; m_6 = 410 - 295 = 115.
- m_4 = -5 is negative: exports cannot be negative, so the cumulative figure fell between releases; the likely cause is that earlier months were revised downward (ASSUMPTION). The October value is therefore not a true monthly figure.
- Treatment (default rule): keep the raw difference in `value_raw` (-5), set a flag `neg_revision`, and create `value_clean` by redistributing: replace m_4 with 0 and charge the deficit backwards to the earlier months of the same cumulative window pro rata (m_3 becomes 90 - 5 x 90/(100+110+90) = 88.5, etc.), or use the simpler rule "clip to zero and carry the negative forward to the next positive month" (m_5 = 0, m_6 = 115 - 5 = 110). Which rule is the default is a design decision to decide on a sample and to document; both are released as separate columns, and the evaluation reports sensitivity (RQ1). Never overwrite the raw difference.
- Rounding: values are stored as in source (integer or decimal US$). Compute with exact decimals or integers in US$; avoid float accumulation; if source values are rounded to thousands, the maximum rounding error of a difference is the sum of two rounding half-units, so flag differences smaller than that bound as "below rounding precision".
- Missing cut-off: if C_3 is missing, only m_2 + m_3 = C_4 - C_2 is known. The record is stored as a two-month aggregate with `months_covered = 2`; no splitting by rule in the core dataset (an optional proportional split may be offered in a separate column, labelled imputed).
- Zeros: if a series has no export in the window, C_k = C_{k-1} and m_k = 0: a real zero. If a series is absent from a later release but present earlier, treat as **missing** at the later cut-off (not zero), flag `absent_later` (the release may drop rows with zero value; ASSUMPTION to test: whether rows with zero are listed).
- Impact on series with zeros: a series with a single non-zero month and cumulative revisions yields alternating negative and positive differences; the rule above guarantees a non-negative `value_clean` series; HS-8 series are most affected and the sparse stratum should be reported with both `value_raw` and `value_clean` results.

**3.5 Unrecoverable-month rules (flag column `month_status`).**
- `ok`: both C_k and C_{k-1} present and m_k >= 0 or negative within rounding tolerance.
- `neg_revision`: m_k < -tolerance.
- `agg2` / `aggN`: missing cut-offs give a multi-month aggregate.
- `no_release`: cut-off and neighbours missing.
- `provisional`: latest, incomplete fiscal year.
- `absent_later`: series disappears in a later cumulative release.
Tolerance proposal: 0.5 units of the smallest reported precision (confirm after units are known).

**3.6 Aggregate-level check.** De-cumulate at all levels independently (country, HS-2, etc.) and compare with sums of bottom values; differences measure incoherence caused by revisions or parse errors (Step 5.4).

## Step 4: Vintage construction

**4.1 First determine what files represent (test on FY2015-16 with its 72 files, and on FY2018-19 with 13).**
1. For a fixed period, compare total value across parts _01 to _06: if each part holds different countries or different sheets and the sum of parts equals a plausible total, parts are **splits** (concatenate).
2. If parts contain the same countries with different values, they are **revisions** or duplicates.
3. Compare r-numbers: if r increases with period within a year, r is a sequence of periods; if several r exist for the same period, they may be re-issues.
4. Look at file creation or modification dates and any "as of" or date text inside sheets; if present, they date the vintage; if not present, release order is **not known** and vintage ordering must rest on r-number order (an assumption to state).

**4.2 Definition of a revision.** For a given period (fiscal year Y, cut-off k) and series s with releases v = 1..V in order: revision_{s,Y,k,v} = C^{(v)}_{s,Y,k} - C^{(1)}_{s,Y,k}. A monthly-value revision is r_{t,v} = m_t^{(v)} - m_t^{(1)}. Also a cross-cut-off consistency measure: C^{(latest)}_{s,Y,k} vs the value implied by later cumulative releases (the cumulative of Jul-Oct in a later file should not be smaller than Jul-Sep unless revised). If only one release exists per period, the "vintage" table degenerates to the cross-cut-off revision view; in that case, state in the paper that vintages are **cut-off vintages**: each later cumulative release implicitly restates earlier months, and what is released is that implied revision, not official re-releases. Be explicit about this in the title and abstract.

**4.3 Vintage table schema (long format).**

| Column | Type | Meaning |
|---|---|---|
| series_id | string | node identifier (Step 5) |
| fiscal_year | string | e.g. 2015-16 |
| cutoff_k | int8 | 1 to 12 |
| release_id | string | unique per source file or release (hash of file name) |
| release_order | int | order of release for the same period (1 = first) |
| release_date | date, nullable | only if present in the data; else null |
| source_file | string | file name |
| cum_value_usd | decimal | cumulative value in this release |
| implied_month_value | decimal | m under this release |
| is_first_release | bool | |
| is_latest_release | bool | |
| revision_vs_first | decimal | C(v) - C(1) |

**4.4 Cross-vintage consistency.** Count how many (series, period) pairs differ across releases; report distribution of revision size relative to the first release, per level; this is a key Technical Validation table and the basis of RQ2.

## Step 5: Hierarchy construction

**5.1 Tree structure.** Total -> country (ISO2) -> HS-2 -> HS-4 -> HS-6 -> HS-8, with the node identifier `COUNTRY|HS_CODE` (and `TOTAL`). Grouped structure: the two dimensions country and product can be aggregated in two orders; use the grouped formulation (Hyndman and Athanasopoulos; used by hts and hierarchicalforecast through `tags` and a summing matrix): levels Total; Country; Product (HS-2, HS-4, ...); Country x Product at each depth.

**5.2 Summing matrix S.** Let n be the number of series in all levels and m the number of bottom series. y = S b, with b the m-vector of bottom series and S an n x m 0/1 matrix: S = [A; I_m], where A has one row per aggregate node and a 1 in each column whose bottom series belongs to that node, I_m is the identity for the bottom level. Small example: bottom series (A1, A2, B1); aggregates: Total, A, B; S rows in order Total, A, B, A1, A2, B1 give
Total = [1 1 1]; A = [1 1 0]; B = [0 0 1]; A1 = [1 0 0]; A2 = [0 1 0]; B1 = [0 0 1].
Build S programmatically from node paths (sparse CSR; hierarchicalforecast `aggregate` function builds it from a dataframe with category columns, check the version's API). Store S as a sparse matrix file with an index file.

**5.3 Benchmark subsets (scope control).** The full country x HS-8 hierarchy is too large and mostly sparse. Define:
- **Core subset:** top-N countries by cumulative value over the training period and top-M HS-2 chapters; bottom level = country x HS-2. Proposal N = 20 and M = 20, to be adjusted so that most series are non-trivial; ranking uses the training period only (leakage rule).
- **Deep subset:** for the largest chapters (for example the apparel chapters 61 and 62, a proposal to confirm from the data) go down to HS-4 and HS-6 within the top countries.
- **Sparse stratum:** a stratified random sample (seeded) of country x HS-8 series with at least a minimum number of non-zero months (proposal 12) to test intermittent methods; the full HS-8 data remain in the dataset without being part of the evaluation.
- Every subset is a self-consistent hierarchy with its own S; the "other" series (all countries and HS codes outside the top N and M) are aggregated into residual nodes so that the totals match the full total (this keeps coherence with the official total).

**5.4 Aggregation consistency checks.** (a) Sum of children equals parent at each date within tolerance, for final-vintage monthly values; (b) country totals versus Country Summary sheet; (c) HS-2 sum versus HS-4 sum versus HS-6 versus HS-8 within a country; (d) report mismatch counts and sizes by level and year. The monthly series of different levels are obtained by de-cumulating each level separately and also by summing bottom series, and the two should agree; disagreement measures revision noise (Step 3.6).

**5.5 Sparsity classification (ADI and CV^2).** For each series over the training window, with T periods, n_nz non-zero periods and non-zero values z_1..z_{n_nz}:
- ADI = T / n_nz (average interval between non-zero values).
- CV^2 = (std(z) / mean(z))^2, with the population standard deviation of non-zero sizes.
- Classes (cut-offs in common use in the intermittent-demand literature, ADI 1.32 and CV^2 0.49; confirm the source when citing): smooth (ADI < 1.32, CV^2 < 0.49); erratic (ADI < 1.32, CV^2 >= 0.49); intermittent (ADI >= 1.32, CV^2 < 0.49); lumpy (ADI >= 1.32, CV^2 >= 0.49). Report the distribution by hierarchy level and the results by class.

## Step 6: Benchmark protocol

All choices below are **proposals** to be frozen and committed to the repository before any model is run (pre-registration by commit hash).

**6.1 Horizons.** h = 1, 3, 6 and 12 months. The 12-month horizon needs at least two years of test; with about 130 points this is a stress test, reported separately.

**6.2 Splits (rolling origin).** Depends on the coverage matrix. Template: training: from the first recoverable month to the end of month T_train; validation: 12 months used for tuning (selection of hyperparameters and base-model families); test: the last 24 months of contiguous data before the provisional year. Evaluate at monthly origins within the test period (rolling origin, expanding window as default and a fixed window variant as a sensitivity run). A blocked, time-ordered design follows Bergmeir and Benitez. With a gap year inside the sample (for example FY2013-14), each contiguous block is a "segment"; models are trained on all earlier segments and test origins lie only in contiguous time with at least L months of history (proposal L = 24). The exact cut dates are set after Step 1 and written in `configs/protocol.yaml`.
- Out-of-time hold-out (not used for any decision): the latest complete fiscal year(s) after protocol freeze; the partial FY2026-27 provisional months are kept aside as a "live" extension.

**6.3 Evaluation tracks.**
- **Track A, final-vintage:** train and test on m^{final}.
- **Track B, real-time:** at forecast origin t use only m^{first} (first-release) values for the most recent months and latest values for older months (only values that were known at t: for months older than a set lag (proposal 12 months) use latest, for newer use the first available), and score against the **first-release** value of the target month (and, as a second score, against the final value). Differences between B and A answer RQ2. This track exists only if the vintage test (Step 4) shows genuine releases; otherwise the paper states that only Track A is offered.

**6.4 Leakage rules.** (1) Top-N and top-M selection, scaling statistics, ADI/CV^2 classes and sparsity filters use only training data. (2) No future cumulative release is used for the training window: in Track B the value of month s at origin t must come from a release with cut-off <= t. (3) Hyperparameters tuned on validation only; test origins are scored once. (4) Foundation models: record the model version and release date; since pretraining data are not fully described in our records, report a caveat on possible overlap, and run a held-out FY2026-27 check if the model release predates it. (5) Reconciliation covariance (MinT) uses training residuals only. (6) HS-edition changes are applied to training and test alike.

**6.5 Metrics (formulas).** Notation: y_t actual, f_t forecast, e_t = y_t - f_t, n training length, h horizon, m season length (12), test set size H.
- **MASE** = mean_{t in test}|e_t| / [ (1/(n-m)) sum_{t=m+1}^{n}|y_t - y_{t-m}| ] (seasonal naive in-sample scale; use lag 1 if the scale is zero for a series; series with zero scale are excluded or handled by an epsilon rule and counted).
- **RMSSE** = sqrt( mean_{t in test} e_t^2 / [ (1/(n-1)) sum_{t=2}^{n}(y_t - y_{t-1})^2 ] ) (as in M5-style scaling).
- **WAPE** = sum_t |e_t| / sum_t |y_t| (aggregated over a set of series; stable when sums are positive; not defined for all-zero windows).
- **sMAPE** = (100/H) sum |e_t| / ((|y_t| + |f_t|)/2); caveat: undefined at y=0 and f=0, asymmetric and unstable for intermittent series; report only on non-sparse strata or not at all, and say so. MAPE is not used because of zeros.
- **Pinball (quantile) loss** at level tau: L_tau(y, q) = max(tau (y - q), (tau - 1)(y - q)); average over tau in {0.05, 0.1, ..., 0.95} (proposal) gives a CRPS approximation (CRPS equals twice the integral of pinball loss over tau; Gneiting and Raftery on proper scoring rules); report scaled by the in-sample naive scale as in GIFT-Eval-style scaled CRPS (check the exact definition before citing).
- **Interval coverage** for 80 and 95 percent intervals.
- **Hierarchy-level reporting:** compute each metric per series, then average within level (Total, country, HS-2, country x HS-2, HS-4, HS-6, HS-8 sparse stratum), within sparsity class and per horizon. Use the geometric mean for scaled errors across series (as in recent benchmark practice) and also report the arithmetic mean. Do not pool levels into a single number without weights; report a weighted average with explicit weights as an optional summary.
- **Coherence metric:** fraction of forecast vectors with |y_hat_parent - sum children| above tolerance before and after reconciliation.

**6.6 Significance testing.** Diebold-Mariano test for pairs of methods on a series set with the Harvey-Leybourne-Newbold small-sample correction for multi-step horizons; the loss differential is computed on the scaled absolute or squared error; for many series, aggregate loss differentials per origin first, then test; adjust for multiple comparisons (Holm) and also provide critical-difference style rank summaries (Friedman and Nemenyi, from the forecasting-competition tradition). State dependence between series as a limitation.

## Step 7: Baseline models, why each is included, and why not others

| Model | Why included | Settings / search | Notes |
|---|---|---|---|
| Naive and seasonal naive | Required floor; scale for MASE | none | seasonal period 12 |
| ETS (auto) | Standard statistical baseline (Hyndman et al. 2008; Hyndman and Khandakar 2008); used on Bangladesh RMG in Ali et al. 2025 | AICc selection over error, trend, season; damped trend allowed; additive only for series with zeros or negatives | statsforecast AutoETS or R forecast::ets |
| ARIMA (auto) | Standard baseline | seasonal ARIMA with AICc stepwise; max p,q 5, P,Q 2 (proposal); log1p variant for positive series | with 130 points, seasonal ARIMA is fragile; keep |
| Croston, SBA, TSB | Intermittent series (Turkmen et al. 2021 use SBA and TSB as comparators) | smoothing parameters alpha in {0.05, 0.1, 0.2, 0.3} and TSB beta grid on validation | applied to sparse stratum and optionally all |
| LightGBM global model | Used at the bottom level in M5 methods (Anderer and Li; Sprangers et al.); handles many short series | one global model per level or per subset; features: lags 1,2,3,6,12, rolling means and zero-share, month dummies, level and series identifiers, covid indicator (proposal); objective L2 or Tweedie for non-negative zero-inflated data; num_leaves {15, 31, 63}, learning rate {0.03, 0.1}, n_estimators early-stopped, min_data_in_leaf {5, 20, 50}, feature fraction {0.7, 1.0} | recursive and direct (one model per horizon) variants; direct as default |
| N-BEATS (optional) | Strong on M4, tourism benchmarks (Oreshkin et al., ICLR 2020, full-text notes in the repository); used for upper levels in Anderer and Li | input window 24 to 36, hidden width {128, 256}, stacks 3 to 5, ensemble of a few seeds | neuralforecast; skip if series are too short; report as optional |
| TFT (optional) | Multi-horizon with covariates (Lim et al.) | small hidden size, 1 to 2 attention heads | only if covariates are added; likely to overfit; optional |
| Chronos / TimesFM zero-shot | Foundation models evaluated on large archives; no tuning, only context length and quantiles | context = all available history up to 120 months; quantile outputs for pinball loss; model sizes small and base (proposal) | caveat on overlap; compute on GPU in Colab; record model id and date |
| Reconciliation: bottom-up, top-down (average historical proportions and forecast proportions), MinT | Core of hierarchical forecasting (Wickramasuriya et al. 2019; Athanasopoulos et al. 2024) | MinT with shrinkage covariance (mint_shrink), diagonal variance scaling (wls_var), structural scaling (wls_struct), OLS; non-negativity by projection or post-clipping and reporting how often it is applied | Eckert et al. show non-negativity matters for exports; compare with and without |

**Why not others (decisions to explain in the paper).**
- Informer, PatchTST, Autoformer, FEDformer: built for long horizons and high-frequency series; horizons here are at most 12 monthly steps and histories are about 130 points; including them would add compute without a clear question. They can be added later by users of the benchmark.
- Prophet: popular but typically weak on short irregular series, and the benchmark already has ETS and ARIMA; skip or include only as a courtesy baseline if reviewers ask (the Heliyon study in the collection compared Prophet and LSTM on annual data).
- Plain LSTM or GRU per series: unstable with 130 points; global neural models (N-BEATS) cover this role.
- Gravity-type econometric models and ARDL/NARDL: need covariates and annual or quarterly data; they belong to explanatory studies, not this benchmark.
- Deep renewal processes (Turkmen et al.): attractive for intermittent series but heavier to implement; list as future baseline.
- Hierarchical end-to-end losses (Sprangers et al.): left for users; keep the benchmark model-agnostic.

**Hyperparameter and tuning protocol.** Tune only on the validation window with the same metric (RMSSE or scaled pinball); fixed budget per model; record all trials; seeds 5 for stochastic models; no tuning on the test.

**Compute budget (estimate).** Core subset (about 400 bottom series plus aggregates) with statistical models: minutes to an hour on a laptop CPU per model with statsforecast (multi-core); LightGBM grid: a few CPU hours; N-BEATS and foundation models: a few GPU hours on a Colab T4-class GPU (free tier limits apply; not verified). Sparse stratum: sample of 2,000 series (proposal) is tractable.

## Step 8: Technical validation

1. **De-cumulation recovery test.** For every (series, fiscal year, cut-off) re-accumulate the monthly values from the first month and compare with the cumulative value in the source release: max absolute difference must be 0 (exact decimal) for `value_raw`. For `value_clean`, re-accumulate and report the total adjustment applied (sum of added and removed value) per level and year, and the share of values changed.
2. **Parent-child coherence.** Verify sum of children equals parent at each node and date (raw and clean), report violation counts and magnitude, per level.
3. **Country totals vs summary sheet.** Country row total in Country Details vs value in Country Summary; and national total vs sum of countries. Report mismatches.
4. **Cross-cut-off monotonicity.** Check C_k >= C_{k-1} at total, country and HS-2 level; list violations (these give the negatives).
5. **Vintage statistics.** Number of releases per period; revision size distributions (Step 4.4).
6. **Parse regression tests.** Compare parsed counts of rows per file with a count from an independent method (for example reading sheets with a second library or R readxl) on a sample of 20 files across years and formats.
7. **Distribution checks.** Share of zeros per level, ADI/CV^2 class counts, seasonality strength (STL-based), COVID-19 window effects, outlier listing (for example the mid-2024 disruption period, ASSUMPTION from earlier notes; confirm in data).
8. **Optional mirror check.** Compare Bangladesh's annual export totals with partners' reported imports from Bangladesh (UN Comtrade or BACI at HS-6; check access and licence). Differences are expected (valuation, timing, fiscal vs calendar year, transit); report as plausibility, not as error.
9. **Baseline sanity.** Naive-vs-seasonal-naive ordering, forecast coherence before and after reconciliation, results stable over seeds.

## Step 9: Data records, schema and data dictionary

**9.1 Files (proposed).**
- `series_monthly.parquet` (long): the monthly values.
- `vintages.parquet`: the vintage table (Step 4.3).
- `hierarchy_nodes.csv` and `summing_matrix_<subset>.npz` plus index: hierarchy definition.
- `series_catalogue.csv`: sparsity class, ADI, CV^2, first and last month, share of zeros, subset membership, status flags.
- `coverage_matrix.csv`, `release_inventory.csv`.
- `splits.yaml` (protocol), `baseline_forecasts.parquet`, `baseline_metrics.csv`.
- `checksums.sha256`, `README.md`, `LICENSE`, `CITATION.cff`, `DATA_DICTIONARY.csv`.
Formats: Parquet as the main format; CSV copies of small tables; documented column types.

**9.2 Data dictionary: `series_monthly`.**

| Column | Type | Description |
|---|---|---|
| series_id | string | node id, e.g. TOTAL, C:AE, P:61, C:AE|P:61 |
| level | string | total, country, hs2, hs4, hs6, hs8, country_hs2, ... |
| country_iso2 | string, nullable | ISO 3166 alpha-2 as in source (check source codes) |
| hs_code | string, nullable | HS code, length 2, 4, 6 or 8 |
| hs_edition | string | assumed edition (HS2012, HS2017, HS2022), see notes |
| month | date | first day of the calendar month |
| fiscal_year | string | e.g. 2019-20 |
| cutoff_k | int8 | cut-off index of the cumulative release the value came from |
| value_raw_usd | decimal | raw difference of cumulative values |
| value_clean_usd | decimal | non-negative cleaned value (rule in documentation) |
| month_status | string | ok, neg_revision, agg2, aggN, no_release, provisional, absent_later |
| months_covered | int8 | 1 unless an aggregate record |
| release_basis | string | final or first (series version) |
| is_zero | bool | value exactly zero |
| source_file | string | file(s) used |

**9.3 FAIR and packaging.** Findable: persistent DOI on a general repository (Zenodo, figshare or Harvard Dataverse; check the target journal's list of recommended repositories, Not accessed / not stated), rich metadata (title, creators, ORCID, keywords, spatial and temporal coverage, related identifiers to Paper 6 and the code). Accessible: open download without login; direct file links. Interoperable: standard formats (Parquet, CSV), ISO codes, HS codes, ISO dates, a dictionary. Reusable: licence per the permission gate (CC BY 4.0 or CC0 if permitted; record EPB attribution); provenance in README; versioning with semantic versions (v1.0.0 at publication; changes recorded in CHANGELOG); checksums (SHA-256) for every file; a manifest linking each data file to source files and code commit. Optional: a Croissant metadata file (required by NeurIPS 2026 guidance per search; optional for others).

**9.4 What not to deposit.** Raw EPB files if the gate forbids it; instead, deposit the inventory (names, sizes, checksums) and a download script.

## Step 10: Code and reproducibility

- **Configuration:** one YAML file per stage (`configs/parse.yaml`, `decumulate.yaml`, `hierarchy.yaml`, `protocol.yaml`, `models/*.yaml`); every run writes a copy of its config and a manifest (git commit, package versions, timestamps) beside outputs.
- **Seeds:** global seed in config; per-model seeds list; deterministic LightGBM setting; record GPU model for neural runs.
- **Tests (pytest):** month-name normalisation; filename parser; row grammar parser on sample sheets; de-cumulation on the worked example in Step 3.4 (expected values 100, 110, 90, -5, 0, 115); re-accumulation identity; S matrix construction (small example in Step 5.2); ADI and CV^2 on toy series; metric functions against hand-computed values; leakage test (training data never includes dates after the origin).
- **CI:** GitHub Actions running tests and linting on every push using small synthetic fixtures (no real data in CI if redistribution is unclear).
- **Run order:** `make parse`, `make decumulate`, `make hierarchy`, `make benchmark`, `make validate`, `make package` (or equivalent scripts); a single `run_all.sh`.
- **Environment:** `environment.yml` or `requirements.txt` with pinned versions; Dockerfile optional; Colab notebook for GPU steps.
- **Code archive:** tag a release and deposit it with a DOI (Zenodo-GitHub integration) so the Code Availability statement points to a stable identifier.
- **Cross-check in R:** reproduce ETS, ARIMA and MinT on the Core subset with forecast/fable/hts for at least a sample of series; report agreement.

## Step 11: Paper-writing checklist (Scientific Data style)

- [ ] Title names the dataset and the content; confirm length rules in the current template.
- [ ] Abstract states what the dataset is, size, period, hierarchy, vintages (precisely: cut-off vintages versus official re-releases), access.
- [ ] Background and Summary: EPB source, why monthly hierarchical vintages, related datasets with the comparison table, relation to Paper 6.
- [ ] Methods: inventory and coverage rules, parsing summary, de-cumulation formulas, rule for negatives, vintage construction, hierarchy and S, series selection, protocol, baselines with settings.
- [ ] Data Records: repository, DOI, files, schema table, versions, licence, checksums.
- [ ] Technical Validation: Step 8 results with tables (re-accumulation, coherence, totals, revisions) and baseline results by level, horizon, stratum, with DM tests; no more than the allowed number of figures (typically three; confirm).
- [ ] Usage Notes: how to load, evaluation scripts, pitfalls, limitations, citation.
- [ ] Code Availability: repository, DOI, environment, how to run.
- [ ] Statement of permission to redistribute the data (copy of EPB reply or portal statement) for the cover letter; Data Availability statement consistent with the repository.
- [ ] Reference check: every DOI verified (Crossref), every claim about other benchmarks re-checked in the month of submission.
- [ ] Novelty statement re-verified by a fresh search.
- [ ] Competing interests, funding, author contributions, acknowledgements (EPB as source).
- [ ] Final consistency: all numbers in text generated from output files (no manual copying).
- [ ] Paper 6 cross-citation and no duplicated text.

## Step 12: Risks and decision tree

1. **Licence gate (Step 0).** A / B / C as above. Owner: author. Deadline: end of week 1 for the enquiry, week 5 for a decision.
2. **Coverage gate (end of Step 1).** If fewer than about 8 fiscal years qualify (fewer than about 96 months, a proposal), the benchmark is too short for 12-month horizons: reduce horizons to 1, 3 and 6 and use a single test year, or reposition as a quarterly or annual-plus-monthly benchmark; if fewer than 5 years, abandon the monthly benchmark and fold the monthly work into a short paper or into Paper 6 as an appendix.
3. **Vintage gate (Step 4).** If no genuine multiple releases exist for the same period, rename the contribution "cut-off vintages" and drop Track B or reduce it to implied revisions; title "Release Vintages" must then be changed to avoid over-claiming.
4. **Negative values frequency.** If negatives are frequent (for example above 5 percent of non-zero bottom values; threshold a proposal), shift emphasis to upper levels in the core benchmark and treat HS-8 as an experimental stratum.
5. **Venue decision.** After Steps 1 to 4: if data redistributable and the descriptor is strong, submit to Scientific Data; if data not redistributable, submit a forecasting-methods paper to the International Journal of Forecasting; if a related accepted article exists, a Data in Brief article is possible but is not Q1 (quartile claimed; verify).
6. **Compute or tooling failures.** Fall back to R or Colab.
7. **Parser errors in .xls.** Convert with LibreOffice headless to .xlsx and keep the conversion log, or use R readxl.
8. **Foundation-model licence or availability issues.** Report as excluded; keep the other baselines.

## Step 13: Deliverables and effort estimate

**Deliverables.** Coverage matrix and inventory; parser package; monthly series and vintage tables; hierarchy files; protocol file; baseline forecasts and metrics; validation report; data repository with DOI; code repository with DOI; manuscript in Data Descriptor format; cover letter with permission evidence.

**Effort estimate (person-days; one researcher, part-time, includes debugging; large uncertainty).**

| Step | Days |
|---|---|
| 0 Gate and environment | 3 to 5 (plus waiting time for EPB reply) |
| 1 Inventory and coverage | 3 |
| 2 Parsing (shared with Paper 6; share the cost) | 8 to 12 |
| 3 De-cumulation and rules | 4 |
| 4 Vintages | 4 |
| 5 Hierarchy and strata | 5 |
| 6 Protocol and metrics code | 4 |
| 7 Baselines and reconciliation | 12 to 15 |
| 8 Technical validation | 5 |
| 9 Packaging and repository | 4 |
| 10 Code, tests, CI | 4 |
| 11 Manuscript | 12 to 15 |
| Buffer (20 percent) | 14 |
| **Total** | about 80 to 95 person-days, roughly 17 to 20 calendar weeks part-time |

**Concrete tools summary.** Python: pandas, numpy, xlrd, openpyxl, pyarrow, statsmodels, statsforecast (AutoETS, AutoARIMA, Croston family), sktime, hierarchicalforecast (reconciliation; confirmed in a search as a library with BottomUp, TopDown, MiddleOut, MinTrace and ERM), lightgbm, scikit-learn, neuralforecast (optional), chronos-forecasting and timesfm (optional; check current package names and licences), pytest, matplotlib. R alternatives: forecast, fable, fabletools, tsibble, hts, thief, readxl, arrow. Other: Git with LFS only if allowed by the licence; Zenodo or other repository for DOI; GitHub Actions for CI.
