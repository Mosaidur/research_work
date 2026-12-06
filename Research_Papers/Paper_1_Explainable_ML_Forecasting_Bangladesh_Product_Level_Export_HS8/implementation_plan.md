# Implementation Plan: Explainable ML Forecasting of Bangladesh Product-Level Exports (HS-8)

Status: planning document, prepared 2026-12-06. Companion files in this folder: `Literature_Review.docx` (reference tags [R1]-[R40] refer to its reference list) and `research_plan.md`.

## 0. How to read this plan

- **Verified** means checked in the project files: C:\Resreach\IMPLEMENTATION_PLAN.md and the one .xlsx workbook that was inspected. **Assumption** means a design choice or an unverified expectation that the first profiling run must confirm. **External / unverified** means data that are not in the EPB files and have not been obtained or checked.
- Verified facts about the raw data (C:\Resreach\data\raw):
  - 230 EPB country-wise export files (131 .xls, 98 .xlsx, 1 .jpg screenshot), about 421 MB, fiscal years FY2010-11 to FY2026-27 (partial recent years).
  - Releases are cumulative and July-start (Jul, Jul-Aug, ..., Jul-Jun) and are split into parts `_01` to `_06`. File names carry a report id `_rNN_`. Period names are in Bengali with a few English ones and spelling variants.
  - In the one .xlsx inspected, sheets are 'Country Details', 'Country Summary', '2 Digit', '4 Digit', '6 Digit', '8 Digit'. 'Country Details' lists country rows (for example `AE: UNITED ARAB EMIRATES`) followed by HS 2/4/6/8-digit rows with a US$ value.
  - Verified fields: country, HS code (2 to 8 digits), description, value in US$.
- **Not verified:** quantity; exact monthly series; the layout of the older .xls files; any external economic variable. The plan never assumes these exist.
- Numbers in worked examples are made-up illustrations, not results.

## Step 0. Environment and tooling

### 0.1 Python installation (Python is not installed on the author's machine)

| Item | Plan |
|---|---|
| Interpreter | Python 3.11 or 3.12 (assumption: both are supported by the libraries below at install time; check each library's release notes) |
| Installer options | (a) python.org Windows installer with "Add to PATH"; (b) Miniforge (conda-forge) if pip is blocked or wheels fail. The project notes say pip was blocked on this machine in an earlier session, so test `pip install` in week 1 and fall back to Miniforge, a different machine, or a hosted notebook if it fails |
| Environment | `py -3.11 -m venv .venv` then `.venv\Scripts\activate` (PowerShell) or a conda env named `hs8-forecast` |
| Editor | VS Code with the Python extension, or JupyterLab for exploration; production code in `src/` as plain .py modules |
| Hardware | CPU is expected to be sufficient (assumption); a GPU is only optional for LSTM/N-BEATS/TFT |
| Storage | Raw data (421 MB) stays outside git or under Git LFS; commit code, configs and small processed tables only |

### 0.2 Libraries

| Purpose | Library |
|---|---|
| Data handling | pandas, numpy, pyarrow (parquet), duckdb (optional, for fast queries on the long table) |
| Reading Excel | xlrd (for .xls; recent xlrd supports .xls only), openpyxl (for .xlsx, use `read_only=True`), python-calamine (optional faster reader) |
| Statistics and classical models | statsmodels (ARIMA/SARIMAX, ETS via ExponentialSmoothing and ETSModel, ADF/KPSS tests), scipy (tests, distributions), pmdarima (optional auto-ARIMA), statsforecast (optional fast ETS/ARIMA/Croston/SBA/TSB across many series) |
| Prophet (optional) | prophet |
| ML | scikit-learn (RandomForestRegressor, permutation_importance, PartialDependenceDisplay), xgboost, lightgbm |
| Deep learning | torch (PyTorch) for LSTM/GRU; optional pytorch-forecasting (N-BEATS, TFT) or neuralforecast |
| Hyperparameter search | optuna |
| Explainability | shap (TreeExplainer, summary and dependence plots), scikit-learn inspection (PDP/ICE) |
| Plots | matplotlib, seaborn (optional) |
| Reproducibility | pyyaml (configs), joblib, pytest, a lock file (pip freeze or conda env export) |

Pin exact versions after the first successful install (`pip freeze > requirements.lock`), and record the Python version in the paper's reproducibility statement.

### 0.3 Acceptance test for Step 0

- `python -c "import pandas, xlrd, openpyxl, statsmodels, sklearn, xgboost, lightgbm, shap, torch"` runs without error.
- A 3-line script reads one .xlsx and one .xls from `data/raw` and prints sheet names.

## Step 1. Data inventory and parsing of the raw EPB files

### 1.1 File inventory

1. List all files in `data/raw` with size, extension, modified time; drop the .jpg from parsing (log it as excluded).
2. Parse each filename into: fiscal year, cutoff period (last month of the cumulative window), report id (`rNN`), part number (`_01` to `_06`), extension.
   - Example pattern seen in the project notes: `2015-16_..._(July-March)_r136_03_...`. The full pattern is not verified; develop the regex from a listing of all 230 names and unit-test it (assumption).
   - Period windows are July-start, so the cutoff month defines the window; store `cutoff_fm` (fiscal month 1 = July, 12 = June).
3. Month-name harmonisation table (Bengali and English to fiscal month number). Include known spelling variants noted in the project (ফ্রেবুয়ারি and ফেব্রুয়ারি; জানুয়ারী and জানুয়ারি; stray joiner `্`). Normalise Unicode (NFC), strip zero-width characters, then map. Unmapped names are written to a log and block the run until resolved.
4. Output `data/interim/file_inventory.csv` with one row per file and a column `parse_ok`. Expect (to be checked) that the number of distinct (fiscal year, cutoff) windows times parts roughly matches 229 data files; list gaps (a window with a missing part or a missing month).

### 1.2 Workbook parsing rules

Goal: a long table with columns `fiscal_year, cutoff_fm, report_id, part, country_iso2, country_name, hs_code, hs_level, description, value_usd, source_file, source_sheet, source_row`.

1. Open each workbook, check that sheet 'Country Details' exists; for older .xls, print the sheet list and the first 30 rows of each file group and decide the layout by evidence (the older layout is not verified).
2. Iterate rows of 'Country Details' sequentially (read-only mode; the files are large):
   - A row whose code cell matches `^([A-Z]{2}):` starts a new country block (verified example `AE: UNITED ARAB EMIRATES`); store `country_iso2` and `country_name` and keep them as state.
   - A row whose code cell matches `^(\d{2}|\d{4}|\d{6}|\d{8}):` is an HS row; `hs_level = len(code)` (2, 4, 6, 8). The code may include a description after the colon; split on the first colon.
   - Where the code and the description are in separate cells, adapt the rule; the exact cell layout is to be confirmed from the first inspection of a file of each format (assumption).
   - Preserve HS codes as strings (leading zeros matter). Never let pandas convert them to integers.
3. Find the US$ value column by header text rather than by a fixed index; if there is more than one numeric column (for example a BDT column), keep the column names and decide by header (assumption: US$ is identifiable; verified only for the .xlsx inspected).
4. Parse numbers: strip thousands separators and spaces; convert Bengali digits to ASCII digits if present (assumption: may occur); empty cell is stored as NaN and counted.
5. Write one parquet file per source file in `data/interim/parsed/` plus a row-count and value-sum log. This keeps the pipeline restartable and makes failures local.
6. Optionally parse 'Country Summary' to get country totals for validation, and the '2 Digit' to '8 Digit' sheets as cross-checks. Their exact content is not verified; inspect before relying on them.

### 1.3 Hierarchy by code length

| Level | Code length | Role in this study |
|---|---|---|
| Chapter | 2 | Categorical feature; aggregate analysis |
| Heading | 4 | Optional grouping; aggregate analysis |
| Subheading | 6 | HS revision concordance level (international standard level) |
| Tariff line | 8 | Forecasting unit (primary) |

Check for each country block and release: sum of HS-2 rows equals the country total (or the Country Summary value); sum of HS-8 rows under a HS-6 parent equals the HS-6 value. Differences within a rounding tolerance are acceptable; larger ones are logged and examined. Validation outcomes are reported as a table (percentage of blocks passing), not assumed.

### 1.4 Step 1 deliverables

- `file_inventory.csv`, parse logs, `parsed/*.parquet`, validation report (`reports/parse_validation.md`).
- Unit tests: filename regex on all names; month mapping; code-length level detection; one golden file with hand-checked values.

## Step 2. Data cleaning

### 2.1 De-cumulation (cumulative July-start releases to period values)

For each (fiscal_year, country, hs_code):

1. Order the releases by cutoff_fm (1 to 12).
2. Cumulative value C(m) is the value in the release with cutoff m. Period value V(m) = C(m) - C(m-1), with C(0) = 0, so V(1) = C(1).
3. If a code is absent from release m but present in m-1 or m+1, decide the rule explicitly: in the absence of evidence, absence in a release where the country block is present is treated as C(m) = 0 only for the first release of the year; for later releases it is treated as missing and the code is flagged (a cumulative value cannot fall to zero except by revision).
4. If a whole release is missing (no file for cutoff m), V(m) and V(m+1) cannot be separated: store the combined value as a two-month block, flagged `merged_months`, and either (a) model at a coarser grain for that year or (b) allocate by a documented rule (for example proportional to the same months of adjacent years) and report sensitivity. Prefer (a) for the main results.
5. After de-cumulation, check that sum of V(1..12) equals C(12) for each series (identity by construction); check separately that C(12) is consistent across parts and versions.

### 2.2 Negatives and revisions

- A negative V(m) means a later cumulative release is smaller than the earlier one (revision or classification change).
- Count and size the negatives per level (HS-2, HS-4, HS-6, HS-8). Report the share of series and of total value affected.
- Options, to be compared in a sensitivity analysis: (1) keep as is (honest but unnatural for log transforms); (2) set to zero and carry the deficit forward (so that the cumulative total is preserved); (3) exclude the series from the main analysis if negatives exceed a threshold (threshold is an assumption to set after seeing the distribution). Primary rule: option 2 with flags kept as a feature-quality column.
- Do not silently overwrite; keep `value_raw` and `value_clean`.

### 2.3 Month-name harmonisation

Covered in Step 1.1(3). In cleaning, add a check that each fiscal year has cutoff_fm values forming a sequence without duplicates, and that the latest partial year (FY2026-27) is flagged `partial_year=True` and excluded from model training and testing windows unless used for a clearly labelled nowcast.

### 2.4 Duplicates across parts and across reports

- Parts `_01` to `_06` of the same period are expected to partition the content (assumption: for example by country range or by sheet). Verify by checking whether the same (country, hs_code, period) appears in more than one part.
- If the same key appears in two parts with equal values, drop the duplicate; if values differ, log and keep the one from the highest report id or latest modification (rule to be justified after inspection).
- Also check for repeated reports with different `rNN` ids for the same period (possible revised versions). Keep a `report_id` column and decide whether the latest report is authoritative.

### 2.5 Missing versus zero

- Absent row = no recorded export in that window (zero) only when the country block exists and the release is complete; otherwise it is missing.
- Distinguish: structural zero (product not yet exported or discontinued), intermittent zero (no shipment in a month) and data gap (release missing). Store `zero_type`.
- For forecasting, structural zeros before first export are not part of the series (the series starts at the first non-zero period); intermittent zeros stay as zeros.

### 2.6 HS revision concordance

- Bangladesh HS tariff codes follow HS editions (the project notes mention HS2012, 2017 and 2022). Codes at 8 digits can be national extensions that change between editions (assumption).
- Steps: (1) detect code births and deaths by year (a code present only in some years); (2) match through a published HS concordance at 6 digits (external; to be obtained and checked) and treat the 8-digit national extension as a child of the 6-digit parent; (3) build `series_id` as the HS-8 code where it is stable across the study window, else mark as `unstable_code` and (a) aggregate to the stable HS-6 parent for those lines or (b) exclude.
- Report coverage: share of export value and of lines retained at HS-8 stable, after concordance, and lost.
- Concordance tables are external and unverified; keep them versioned under `data/external/`.

### 2.7 Outliers and shocks

- Mark known shocks as calendar features, not as errors: COVID-19 (2020; the project notes list this), the Jul-Aug 2024 disruption (listed in the project notes), and festival timing effects.
- Detect data errors separately: values with implausible jumps (for example a ratio to the series median above a high threshold) are flagged for manual review against the raw file; threshold is an assumption.
- No winsorising of the target in the primary analysis; use log1p transforms and robust losses instead. Report a robustness run with winsorised targets.

### 2.8 Value basis

- Values are nominal US$. Inflation or exchange-rate adjustment would need external data (BDT/USD, price indices); these are external and unverified. Primary analysis uses nominal US$; an adjusted variant is an optional robustness run.
- Quantity was not verified in the files; without quantity, price and volume cannot be separated, and this limits interpretation of drivers.

### 2.9 Step 2 deliverables

- `data/processed/export_long.parquet` (country x HS x month, cleaned) and `export_hs8_month.parquet` (HS-8 x month, summed over countries), a data dictionary (`docs/data_dictionary.md`) and cleaning report with counts at every rule.

## Step 3. Data organising

### 3.1 Panel structure

| Panel | Key | Purpose |
|---|---|---|
| P1 | hs8 x fiscal month | Primary forecasting panel (monthly values summed over destinations) |
| P2 | hs8 x fiscal year | Annual targets (sum of months; only complete fiscal years) and growth analysis |
| P3 | country x hs8 x fiscal month | Optional later work (destination-level), used here only for features such as the number of active destinations and destination concentration |

Product value is the sum over countries in the Country Details sheet. Check that summing countries reproduces the national totals in the '8 Digit' sheet if its content matches (unverified).

### 3.2 Forecasting tasks

- **Task A (primary):** monthly HS-8 export value, forecast horizons h = 1 to 12 months ahead from an origin at the end of a fiscal year (and, as secondary, at quarterly origins). Report aggregated fiscal-year forecasts by summing the 12 monthly forecasts.
- **Task B (secondary):** next-fiscal-year HS-8 value from annual features (few points per series, at most about 15 complete fiscal years; this is why deep models are not the main route; see Step 6).
- **Task C (RQ2):** classification of consistent-growth products from historical data and comparison with forecasts.

### 3.3 Aggregation levels

HS-8 (primary), HS-6, HS-4, HS-2 and total. Aggregates are used for sanity checks, for hierarchy-aware error reporting (future reconciliation [R19]) and for coherent reporting of accuracy by level.

### 3.4 Minimum-history and activity filter (assumption; thresholds to be tuned after EDA)

| Class | Rule (illustrative) | Handling |
|---|---|---|
| Core | At least N months of history before the first test origin, and at most Z% zero months in the last 36 months | Main benchmark for all models |
| Intermittent | Many zero months | Separate analysis; intermittent baselines (Croston, SBA, TSB [R20]) and tree models; report separately |
| Short | Less than the minimum history | Excluded from the model-comparison tables; counted and described |
| Unstable code | See Step 2.6 | Aggregated to HS-6 or excluded |

Report how many lines and what share of export value fall into each class. Choose N and Z as design parameters in a config file and show a sensitivity table (for example two values of each).

### 3.5 Train, validation and test design

- **Locked test set:** the latest complete fiscal year is held out and not looked at until all models and hyperparameters are frozen (assumption: the last complete fiscal year is identified at inventory time; the partial FY2026-27 is not used for testing).
- **Rolling origin (expanding window):** origins at the end of each fiscal year, for example from an early origin that leaves enough history up to the year before the locked test; each origin forecasts the next 12 months. Concrete origin years are set after the data inventory.
- **Inner validation for tuning:** inside each outer training window, use blocked time-series splits (several later months held out), never random folds [R40].
- **Gap:** if features use rolling windows up to 12 months, leave no leakage: features are computed using data up to the origin only.
- **Reporting:** results per origin, per horizon, per product class, with a COVID-era and a non-COVID split (the origin that includes 2020 is reported separately).
- **Why not random k-fold:** serial dependence and drift make random folds optimistic [R40]; several reviewed studies use a single split [R2][R18], and the plan's multi-origin design is meant to remove this weakness.

### 3.6 Step 3 deliverables

- Panel files, `reports/panel_summary.md` (counts of series by class, history length distribution, share of value), `configs/splits.yaml` with origins and test year.

## Step 4. Feature engineering

All features use only information available at the forecast origin t (or earlier). Targets are log1p(value) unless stated, or value divided by the series' trailing 12-month mean (scaled target) for global models.

### 4.1 Verified-field features (from the EPB files)

| Group | Features |
|---|---|
| Own history | Lags 1, 2, 3, 6, 12 (and 24 if history allows) of the log value; same month last year; rolling mean, std, min, max over 3, 6, 12 months; months since last non-zero; run length of zeros; count of non-zero months in the last 12 |
| Growth | Month-on-month change; year-on-year change at the same fiscal month; rolling 12-month growth; 12-month cumulative sum versus the previous 12 months |
| Seasonality | Fiscal month (July = 1); calendar month; sine and cosine of the month; seasonal index (series month mean over a trailing window divided by the series mean, computed only on the training window) |
| Product structure | HS chapter (2-digit, categorical), HS section (derived grouping; the mapping is external knowledge to be loaded from a table), share of the product in its chapter's trailing 12-month value, product age (months since first export) |
| Destination structure (from country field) | Number of active destinations in the trailing 12 months, destination concentration (Herfindahl index of destination shares), share of the largest destination, share going to a small set of major markets (the set is defined from the training window only) |
| Aggregate context | Total exports and chapter-level totals (lagged), to capture common shocks without using the future |
| Calendar events | COVID-19 indicator (2020 onward periods as a dummy; the exact months set from documented chronology), Jul-Aug 2024 disruption dummy, an Eid-related month indicator (calendar knowledge; needs an external table of dates) |

### 4.2 External variables (external / unverified; optional ablation)

| Variable | Source idea | Status |
|---|---|---|
| BDT/USD exchange rate (monthly) | Central bank publications | External, unverified |
| Partner GDP or partner demand proxies, weighted by destination shares | World Bank or IMF series | External, unverified |
| Partner economic policy uncertainty | Published EPU indices [R5] | External, unverified |
| Oil price | Public commodity price series [R1] | External, unverified |
| Domestic inflation | Official statistics [R1] | External, unverified |
| Trade-preference status (EU GSP/EBA, LDC graduation timeline) | Policy documents | External, unverified; coarse dummy only |
| Global trade nowcast indicators | World trade series [R10] | External, unverified |

Rules: record source, date of download and licence; align publication lags (use only values published before the origin); run every model with and without external variables (ablation) so that the main results do not depend on unverified data. The literature gives mixed evidence about the usefulness of such variables [R5][R6][R7].

### 4.3 Categorical handling

- HS chapter and HS section as categorical: native categorical support in LightGBM, ordinal or target encoding (fitted on training windows only) for XGBoost and Random Forest; avoid one-hot encoding of 8-digit codes (too many levels).
- Series id as a feature only in global tree models with care (it can memorise series; compare with and without).
- For SHAP of categorical variables, see Step 10 (Shapley values for categorical features need care [R27]).

### 4.4 Feature leakage tests

Unit tests: shift the target forward by one period and verify that every feature at origin t is unchanged when future rows are deleted; compute all rolling features with `closed='left'` or shift by one; fit scalers and encoders on the training window only.

## Step 5. Exploratory data analysis (EDA)

1. **Coverage:** number of HS-8 lines per fiscal year; births and deaths of codes; share of value by chapter; concentration of value in the top lines (cumulative share curve); the RMG share of total (the project notes cite RMG dominance; Roy et al. [R4] discuss its weight).
2. **Series shape:** plots of total exports and selected lines; seasonal profile by fiscal month; autocorrelation (ACF/PACF) of the total and sample lines; stationarity checks (ADF and KPSS from statsmodels) on aggregates only, since mass-testing thousands of series needs multiple-testing care.
3. **Sparsity:** distribution of zero share, history length, and mean inter-demand interval; ADI and CV2 classification (average demand interval and squared coefficient of variation) to label smooth, erratic, intermittent and lumpy lines (a standard intermittent-demand scheme; thresholds are conventions to cite from the literature when written up).
4. **Shocks:** effect of COVID-19 and 2024 disruption on aggregates and on selected chapters.
5. **Growth screen (RQ2):** compute for each line with enough history, per fiscal year, year-on-year growth; define "consistent growth" as an explicit rule (design choice, to be fixed before looking at forecasts): for example (a) active in at least k of the last m complete fiscal years, (b) positive growth in at least j of the last m years, (c) compound annual growth above a threshold, (d) a monotonic-trend test (Mann-Kendall via the pymannkendall library) significant at a chosen level. Report how the list changes with each threshold. These thresholds are assumptions.
6. **Data-quality EDA:** negatives count, flagged revisions, duplicates, validation pass rates (from Step 1 and 2).
7. **Outputs:** `reports/eda.md` and figures under `reports/figures/eda/`; no model choices should be changed by looking at the locked test year.

## Step 6. Model selection (what, why, why not)

Principle: build a benchmark with simple strong baselines, tree ensembles as the main candidates and a recurrent network as the deep-learning representative; keep complex deep models optional. Reasons come from the reviewed papers and from the data situation: at most about 15 complete fiscal years (up to about 190 months) per product, many short or sparse lines, and thousands of lines (the number is not known until Step 3).

| Model | Library | Why chosen | Why not (or limits) | Evidence |
|---|---|---|---|---|
| Naive and seasonal naive | numpy or statsforecast | Mandatory reference; MASE is scaled by the naive error; surprisingly hard to beat on sparse lines | Ignores trend and external drivers | Scaling logic of MASE (Step 9); in-sample-only reporting in [R37] shows why out-of-sample baselines matter |
| ETS | statsmodels ETSModel / statsforecast | Strong automatic baseline; ETS beat ARIMA on aggregate Bangladeshi RMG [R2]; automatic selection by AIC [R37] | Multiplicative error forms are unstable with zeros or negatives [R37]; local model per series, no cross-series learning | [R2][R37] |
| ARIMA / SARIMA | statsmodels, pmdarima | Standard in Bangladeshi export studies [R2][R4]; handles seasonality with SARIMA; stepwise search [R37] | Needs enough points per series; unit-root pretests with thousands of series; poor with intermittent data | [R2][R3][R4][R37] |
| Intermittent baselines (Croston, SBA, TSB) | statsforecast | Designed for sparse series; competitive with RNNs in a large study [R20] | Point forecasts of demand-type data; assumes stationary intermittent demand | [R20] |
| Prophet (optional) | prophet | Used as a baseline for Bangladeshi exports in [R1]; handles trend and seasonality with little tuning | Local model; designed for longer business series [R38]; can be inferior to ETS or boosting (to be tested); optional so it does not dominate runtime | [R1][R38] |
| Random Forest | scikit-learn | Robust to hyperparameters; handles nonlinearity; permutation and impurity importance [R35]; tree models led in several product-level or small-sample studies [R11][R15][R21] | Cannot extrapolate beyond the training range (important for trending exports; mitigate by modelling growth ratios or detrended targets); large memory for many trees | [R35][R15][R21] |
| XGBoost | xgboost | Regularised boosting with sparsity-aware splits [R33], suited to many zeros; strong results in tabular and aggregate export forecasting [R7][R14] | Needs tuning; extrapolation limits as for all trees | [R33][R7][R21] |
| LightGBM | lightgbm | Fast histogram boosting with native categorical features [R34]; best RMSE in a sparse retail benchmark among reported models [R21] | Leaf-wise growth can overfit small data without constraints (set min_data_in_leaf); speed advantage matters less at this data size (our reading) | [R34][R21][R14] |
| LSTM / GRU | torch | Sequence baseline used in several export studies [R1][R6][R7][R12]; can learn shared patterns across related series as a global model | Evidence that RNNs often fail to beat ETS and ARIMA on small benchmark data [R22]; weak in a Canadian exchange-rate study [R31]; needs many points; unstable across seeds; only the abstract of [R1] is available, so its LSTM advantage on 30 annual points cannot be judged | [R22][R31][R1] |
| N-BEATS (optional) | pytorch-forecasting or neuralforecast | Interpretable decomposition variant [R23]; reported strong on benchmark sets | Headline results used large ensembles [R23]; trained on thousands of series, not tens of points; a trained trend-seasonality decomposition adds little if monthly seasonality is short | [R23] |
| TFT (optional) | pytorch-forecasting | Variable selection and attention give built-in interpretability [R24]; used for trade flows [R8] and Saudi exports [R7] | Datasets in [R24] have 100k to 500k samples; GPU hours; in [R7] the TFT with GDP was the weakest of the reported models; harder to explain than SHAP on trees | [R24][R8][R7] |
| Graph neural networks | not used | Predict product-level bilateral flows at scale [R9] | Requires a country-product graph and node features not in the EPB files; out of scope for this paper | [R9] |
| Hybrid ARIMA plus ML residual models | statsmodels + any ML | Idea used in several Asian export studies (not in the reviewed 40 beyond abstracts) | Adds complexity; consider only if the main benchmark leaves room | (not in reviewed set) |
| Hierarchical reconciliation | statsforecast or custom | Coherent forecasts across HS levels and destinations [R19] | Not required by the research questions; planned as future scope | [R19] |

### 6.1 Why not only deep nets

- Series are short: with at most about 15 complete fiscal years there are at most about 180 monthly points (and about 15 annual points) per product; many lines have far fewer.
- The reviewed evidence suggests deep recurrent models are not reliably better than ETS or ARIMA on small or moderate benchmarks [R22], and tree models led on sparse product-level retail data [R21] and in small-sample macro nowcasting [R11].
- Explainability needs a stable, well-supported explainer; TreeSHAP is exact for trees [R26], whereas deep-model attributions need approximations and extra checks [R32].
- A single deep global model could still help; therefore LSTM/GRU stays in the benchmark as a global model, with the claim that it is tested rather than expected to win.

### 6.2 Local versus global modelling choices

- **Local** (ETS, ARIMA, Croston-type, Prophet): one model per series. Strength: tailored; weakness: little data per series.
- **Global** (RF, XGBoost, LightGBM, LSTM/GRU): one model across many series with normalised targets, series descriptors (chapter, age) and lag features. Strength: shares information across products; weakness: needs normalisation and may be dominated by large series. Evaluate with scale-free metrics and with value-weighted metrics.

## Step 7. Training process

### 7.1 General rules

- Targets: log1p(value) (primary), or value scaled by trailing 12-month mean; invert transforms before computing metrics and report any bias correction used (the back-transform of the mean of logs underestimates the mean; document this).
- Loss: squared error on log scale for trees (alternatives: Huber, Poisson/Tweedie objectives for zero-heavy lines; compare in a small experiment).
- Sample weights: optional weighting by series scale to align with WAPE; report with and without.
- Seeds: fix a global seed (for example 42) for data splits and Python/numpy/torch; for stochastic models repeat with 5 seeds (for example 42, 43, 44, 45, 46) and report mean and spread.
- Training scope: at every outer origin, refit all models using only data up to the origin (expanding window). Inner blocked splits are used only for hyperparameters and early stopping.

### 7.2 Hyperparameter search (starting ranges are assumptions, not recommendations from the reviewed papers)

Search tool: optuna with TPE sampler, a fixed budget (for example 50 to 100 trials per model family at the first origin; reuse best parameters across origins and re-tune at a few origins to check sensitivity), objective: mean MASE (or RMSE on the log scale) on inner blocked validation.

| Model | Parameter | Range |
|---|---|---|
| XGBoost | n_estimators | up to 2000 with early stopping (patience 50) |
| XGBoost | learning_rate | 0.01 to 0.1 (log scale) |
| XGBoost | max_depth | 3 to 8 |
| XGBoost | min_child_weight | 1 to 20 |
| XGBoost | subsample, colsample_bytree | 0.6 to 1.0, 0.5 to 1.0 |
| XGBoost | reg_lambda, reg_alpha | 0.1 to 10 (log), 0 to 5 |
| LightGBM | num_leaves | 15 to 127 |
| LightGBM | min_data_in_leaf | 20 to 200 |
| LightGBM | learning_rate, n_estimators | 0.01 to 0.1 (log); up to 2000 with early stopping |
| LightGBM | feature_fraction, bagging_fraction, bagging_freq | 0.5 to 1.0; 0.6 to 1.0; 1 to 5 |
| LightGBM | lambda_l1, lambda_l2 | 0 to 5; 0 to 10 |
| Random Forest | n_estimators | 300 to 1000 |
| Random Forest | max_depth | 8 to 30 or unlimited |
| Random Forest | min_samples_leaf | 1 to 20 |
| Random Forest | max_features | 0.3 to 1.0 (fraction) |
| LSTM / GRU | window length | 12 to 24 months |
| LSTM / GRU | hidden size, layers | 16 to 128; 1 to 2 |
| LSTM / GRU | dropout, weight decay | 0 to 0.3; 1e-6 to 1e-3 |
| LSTM / GRU | learning rate, batch size | 1e-4 to 1e-2 (log); 64 to 512 |
| LSTM / GRU | epochs | up to 200 with early stopping (patience 10 to 20) |
| ETS / ARIMA | structure | AIC-based automatic selection; SARIMA seasonal period 12; maximum orders limited to keep small series stable |

### 7.3 Early stopping and regularisation

- Boosting: stop when inner-validation error has not improved for the patience number of rounds; refit on the full training window with the selected number of trees (a standard practice; record the choice).
- LSTM/GRU: early stopping on a time-ordered validation tail; gradient clipping; learning-rate reduction on plateau; inputs standardised on the training window only; fixed seeds with 5 repeats; report the median forecast across seeds.
- Random Forest: out-of-bag error can be reported but is not used for time-ordered model selection [R35 notes OOB is a bagging-based estimate].

### 7.4 Compute and logging

- Log parameters, seeds, library versions, training time and the data hash per run in `runs/<id>/`; store forecasts as parquet with columns `series_id, origin, horizon, target_date, model, seed, y_hat`.

### 7.5 Step 7 deliverables

- Tuned configuration files in `configs/models/*.yaml`; the training logs; forecasts for all origins.

## Step 8. Testing process

1. **Freeze** model code, features, hyperparameter ranges and metric code before touching the locked test year; commit and tag the repository (`git tag pre-test-freeze`; note the user will run git, this plan does not).
2. For every outer origin and for the locked test year: fit on data up to the origin, forecast h = 1 to 12, store forecasts.
3. **Strategy:** direct multi-horizon (one model per horizon, or horizon as an input feature) as the default for tree models; recursive for LSTM optional; document the choice. Direct avoids error accumulation from feeding back predictions.
4. **Post-processing:** back-transform to US$; clip negative forecasts to zero; no manual adjustment.
5. **Sanity checks on forecasts:** sum of product forecasts versus a direct forecast of the total (a coherence report, not a reconciliation); no NaNs; forecast ranges versus history.
6. **Report slices:** by horizon, by product class (core, intermittent), by chapter group, by value tier (top lines versus the long tail), and COVID-affected versus other origins.
7. **No peeking rule:** results on the locked test year are produced once; if a bug is found, document it and rerun with a changelog entry rather than silently re-tuning.

## Step 9. Evaluation (metrics, formulas, worked example, statistical comparison)

### 9.1 Definitions (plain text)

Notation: y_t actual, f_t forecast, e_t = y_t - f_t, n number of forecast points, m seasonal period (12 for monthly), training series y_1..y_T.

| Metric | Formula | Notes |
|---|---|---|
| MAE | (1/n) * sum |e_t| | Same unit as the data (US$); dominated by large series when pooled |
| RMSE | sqrt( (1/n) * sum e_t^2 ) | Penalises large errors |
| MAPE | (100/n) * sum |e_t| / |y_t| | Undefined when y_t = 0; unstable near zero; use only on lines without zero actuals |
| sMAPE | (100/n) * sum 2*|e_t| / (|y_t| + |f_t|) | Define the term as 0 when y_t = f_t = 0; still unstable near zero [R22] |
| MASE | MAE / Q, where Q = (1/(T-m)) * sum_{t=m+1..T} |y_t - y_{t-m}| | Scale-free; Q is the in-sample seasonal naive MAE (use m = 1 for non-seasonal naive); MASE < 1 means better than the naive method |
| WAPE | sum |e_t| / sum |y_t| | Value-weighted; robust to zeros in single periods |
| Bias (optional) | sum e_t / sum y_t | Over- or under-forecasting |

Aggregation across series: report (a) median and mean MASE across series (scale-free; do not average MAPE), (b) pooled WAPE (value-weighted), (c) RMSE on the log scale as a diagnostic. Report metrics by product class.

### 9.2 Worked numeric example (made-up numbers, for explanation only)

Test actuals: y = [100, 120, 80, 110]. Forecasts: f = [90, 130, 100, 105].

- Errors e = y - f = [10, -10, -20, 5]; absolute errors = [10, 10, 20, 5], sum = 45.
- MAE = 45 / 4 = 11.25.
- Squared errors = [100, 100, 400, 25], sum = 625; MSE = 156.25; RMSE = 12.5.
- Absolute percentage errors = [10/100, 10/120, 20/80, 5/110] = [0.1000, 0.0833, 0.2500, 0.0455]; sum = 0.4788; MAPE = 100 * 0.4788 / 4 = 11.97 percent.
- sMAPE terms = [2*10/(100+90), 2*10/(120+130), 2*20/(80+100), 2*5/(110+105)] = [0.1053, 0.0800, 0.2222, 0.0465]; sum = 0.4540; sMAPE = 100 * 0.4540 / 4 = 11.35 percent.
- WAPE = 45 / (100+120+80+110) = 45 / 410 = 0.1098, so 10.98 percent.
- MASE with a made-up training series [90, 100, 95, 105, 98, 102] and m = 1: absolute first differences = [10, 5, 10, 7, 4], sum = 36, Q = 36 / 5 = 7.2; MASE = 11.25 / 7.2 = 1.5625. A value above 1 means the forecast is worse than the in-sample naive forecast on average.

### 9.3 Statistical comparison

- **Diebold-Mariano test [R39]** compares the forecast accuracy of two forecast sets. Loss differential d_t = L(e_A,t) - L(e_B,t), with L = squared error or absolute error. DM statistic = mean(d) / sqrt( variance_of_mean(d) ), where for horizon h the variance uses the sum of autocovariances of d up to lag h-1. Use the Harvey-Leybourne-Newbold small-sample correction (multiply DM by sqrt( (n + 1 - 2h + h*(h-1)/n) / n ) and use a t distribution with n-1 degrees of freedom); this correction is an addition of this plan, not from the reviewed files, but it addresses the finite-sample problem noted for the test in [R11].
- **Worked DM example (made-up, h = 1):** model A errors [10, -10, -20, 5] (squared [100, 100, 400, 25]); model B errors [5, -15, -10, 10] (squared [25, 225, 100, 100]). d = A minus B squared errors = [75, -125, 300, -75]; mean(d) = 43.75; deviations = [31.25, -168.75, 256.25, -118.75]; sum of squared deviations = 109,218.75; gamma0 = 109,218.75 / 4 = 27,304.69; variance of the mean = gamma0 / 4 = 6,826.17; DM = 43.75 / 82.62 = 0.5295; with the HLN factor sqrt((4+1-2+0)/4) = 0.8660 the corrected statistic is 0.4586, compared with a t distribution with 3 degrees of freedom. This is far from significant, and n = 4 is far too small for real use; the example only shows the arithmetic.
- **Applying DM at scale:** compute the loss differential per series and origin; options: (a) per-series tests only for large, long series; (b) panel tests that average d across series per period (in the spirit of the panel DM used in [R12]); (c) bootstrap over series. Report the number of comparisons and apply a multiple-comparison correction (for example Holm) across model pairs.
- **Caveats:** DM compares forecasts, not model classes [R39 notes]; few test origins give low power [R11]; report effect sizes (percentage change in MASE) and confidence intervals alongside p-values.
- **Optional:** Model Confidence Set or rank-based tests (Friedman with Nemenyi) as supplementary; they are not covered by the reviewed files, so cite their original sources when used.
- **Extra analysis for RQ1:** compare each model with seasonal naive; accuracy by horizon; accuracy by product value tier; aggregated accuracy at HS-4 and HS-2 levels (do errors cancel on aggregation?).

## Step 10. Explainability

### 10.1 Which models are explained

Primary: LightGBM and XGBoost (and Random Forest for comparison), each at the locked test origin and also at earlier origins to check stability across time. LSTM/GRU: optional gradient-based attributions (for example `shap.GradientExplainer` or Integrated Gradients) only as a secondary exhibit, clearly labelled as less exact [R32]. Statistical baselines are not explained with SHAP.

### 10.2 TreeSHAP computation

1. `explainer = shap.TreeExplainer(model, data=background, feature_perturbation="interventional")` for interventional values (background: a sample of a few hundred training rows) and `feature_perturbation="tree_path_dependent"` as the second variant; compare both because they differ when features are correlated [R26][R27].
2. `shap_values = explainer.shap_values(X_explain)` on rows from the test origin (all or a stratified sample by value tier). Check additivity: base value + sum of SHAP values = model output (log scale) within tolerance.
3. Work on the log1p scale; additionally report effects in US$ for selected products by transforming predictions (explain the model output; interpret signs carefully on the transformed scale).
4. Interaction values (`shap_interaction_values`) only for small samples (cost grows quadratically with features).
5. Reference method: TreeSHAP [R26] built on SHAP [R25]. Method-selection notes for alternatives (KernelSHAP for non-tree models) are outside the reviewed 40; if used, state sample budget and estimator error.

### 10.3 Plots and tables

| Output | Tool | Purpose (RQ) |
|---|---|---|
| Global importance bar (mean absolute SHAP) | `shap.summary_plot(..., plot_type="bar")` | RQ3, RQ4 |
| SHAP summary (beeswarm) plot | `shap.summary_plot(shap_values, X)` | RQ3, RQ4: direction and spread of effects |
| Dependence plots for top features | `shap.dependence_plot(feature, shap_values, X, interaction_index="auto")` | RQ3: non-linearity and interactions |
| Local explanations for selected products (waterfall or force plots) | `shap.plots.waterfall` | RQ4: case studies of high-growth and declining lines |
| Native feature importance (gain, split count) | xgboost, lightgbm | Comparison |
| Random Forest impurity importance and permutation importance | scikit-learn | Comparison [R35] |
| PDP | `sklearn.inspection.PartialDependenceDisplay.from_estimator(kind="average")` | RQ3: marginal effects [R28] |
| ICE curves, centred ICE | same with `kind="both"` | RQ4: heterogeneity across products [R29] |
| Group-level importance | sum of SHAP within feature groups (own history, seasonality, structure, external) | RQ3: which families of variables matter |

### 10.4 Stability checks (RQ4)

1. **Seeds:** retrain 5 times with different seeds; compute Spearman and Kendall rank correlation of mean absolute SHAP across seeds; Jaccard overlap of the top-k features (k = 5, 10).
2. **Time:** compare SHAP rankings across outer origins (do drivers change after COVID?).
3. **Model families:** compare rankings between XGBoost, LightGBM and Random Forest, and against permutation importance [R30 reports sensitivity to seed and CV type, which motivates this].
4. **Sampling:** bootstrap the explained rows and report confidence intervals for mean absolute SHAP of the top features.
5. **Agreement with domain logic:** check whether sign and shape agree with expectations (for example lags positive); disagreements are discussed, not hidden.
6. **Ablations:** remove the top feature group (for example lags) and observe how accuracy and importance of other groups change.

### 10.5 Caveats of correlated features and interpretation

- Lags, rolling means and growth features are strongly correlated; SHAP can split credit arbitrarily among them, and TreeSHAP variants can differ in simulations with correlated inputs [R27][R26]. Mitigations: (a) group correlated features and report group-level SHAP; (b) compute both interventional and path-dependent values; (c) cluster features by correlation and drop near-duplicates; (d) report permutation importance computed on grouped features.
- SHAP is not causal and can mislead if read as an intervention effect [R11]; the paper will phrase findings as "the model relies on" rather than "the variable causes".
- Categorical encodings (HS chapter) require care: Shapley values for categorical variables can be computed incorrectly if levels are handled naively [R27]; prefer native categorical handling and check results against permutation importance.
- Strong autoregressive dominance (recent lags carry most importance, as seen in other export and macro studies [R7][R31]) can hide the contribution of external variables. Therefore also report explanations for a model trained on the residual of a simple baseline, or for a model without the nearest lags, as a secondary analysis (design choice).
- Explanations are model-specific: a different forecasting model can give different explanations with similar accuracy.
- An interpretable-by-design alternative (for example regularised linear models or rule-based models) is a counter-position in the literature (Rudin 2019 is in the collection but not among the 40 reviewed here); compare with the Lasso or elastic net baseline as a transparent reference.

### 10.6 Step 10 deliverables

- Figures under `reports/figures/shap/`, tables of importance and stability metrics, and a short interpretation note for the paper's RQ3 and RQ4.

## Step 11. Reproducibility, repository layout and pseudo-code

### 11.1 Repository layout

```
hs8-export-forecast/
  README.md
  environment.yml or requirements.lock
  configs/
    data.yaml            (paths, month map version, concordance version)
    splits.yaml          (origins, locked test year, class thresholds)
    models/*.yaml        (per-model search ranges and fixed settings)
  data/
    raw/                 (not in git; or Git LFS)
    interim/             (parsed parquet; inventory)
    external/            (optional external series with source notes)
    processed/           (export_long.parquet, export_hs8_month.parquet, features)
  src/
    inventory.py         (filename parsing)
    parse_workbook.py    (xls and xlsx readers, hierarchy rules)
    validate.py          (parent-child sums, country totals)
    decumulate.py
    clean.py
    panel.py
    features.py
    models/              (baselines.py, trees.py, rnn.py)
    evaluate.py          (metrics, Diebold-Mariano)
    explain.py           (SHAP, PDP, ICE, stability)
    plots.py
  notebooks/             (exploration only)
  reports/               (parse_validation.md, eda.md, figures/, tables/)
  runs/                  (logs, forecasts, parameters)
  tests/                 (filename regex, month map, level detection, decumulation, metric formulas, leakage tests)
  Makefile or run_all.ps1
```

### 11.2 Reproducibility rules

- A single entry script runs the pipeline end to end from raw files to figures; each stage writes versioned outputs and logs.
- Fixed seeds, pinned library versions, recorded Python version, hash of input files (SHA-256 of each raw file in the inventory).
- Unit tests for metrics must reproduce the worked example in Step 9.2 (MAE 11.25, RMSE 12.5, MASE 1.5625).
- Large raw data are not committed; processed tables (if licence allows) are committed or archived with a DOI-bearing repository after checking the data terms (not yet checked).

### 11.3 Pseudo-code

```
# Step 1-2
inventory = build_inventory(raw_dir)                      # parse names, map months
for f in inventory.files:
    rows = parse_workbook(f)                              # country blocks, hs rows, level by code length
    rows.to_parquet(interim/f.stem + ".parquet")
long_cum = concat(all_parsed)
validate(long_cum)                                        # parent-child, country totals
long = decumulate(long_cum)                               # V(m) = C(m) - C(m-1) within fiscal year
long = clean(long)                                        # negatives rule, duplicates, zeros, HS concordance
panel = aggregate(long, level="hs8", freq="month")        # sum over countries

# Step 3-4
panel = filter_history(panel, min_history=N, max_zero_share=Z)
features = build_features(panel, external=optional)       # lags, rolling, season, structure
splits = rolling_origins(panel, locked_test_year)

# Step 6-8
results = []
for origin in splits.outer_origins + [splits.locked_test]:
    train, test = split_at(features, origin)
    for model in [seasonal_naive, ets, arima, croston, rf, xgb, lgbm, lstm]:
        params = tune(model, train, inner_blocked_splits)  # optuna; early stopping
        for seed in seeds:
            fit = model.fit(train, params, seed)
            results += forecast(fit, test, horizons=1..12)

# Step 9
metrics = evaluate(results)                               # MAE RMSE sMAPE MASE WAPE by slice
tests = diebold_mariano(results, pairs, correction="HLN") # with Holm across pairs

# Step 10
for model in [lgbm, xgb, rf]:
    explain(model, background, X_test)                    # TreeSHAP, summary, dependence, PDP, ICE
    stability(model, seeds, origins)                      # rank correlations, Jaccard, bootstrap CI
save_all(reports/)
```

## Step 12. Deliverables and checklist

| # | Deliverable | Done when |
|---|---|---|
| 1 | Working Python environment | Import test (Step 0.3) passes |
| 2 | File inventory and parse log | All 229 data files parsed or explicitly rejected with reasons |
| 3 | Validated long table | Parent-child and country-total checks reported |
| 4 | De-cumulated, cleaned panel | Negatives, duplicates, zero-versus-missing, HS concordance rules documented with counts |
| 5 | Data dictionary | Every column defined; external variables marked |
| 6 | EDA report | Coverage, sparsity, shocks, growth screen definition |
| 7 | Split configuration with locked test year | Committed before modelling |
| 8 | Feature set with leakage tests | Tests pass |
| 9 | Baseline and ML/DL forecasts for all origins | Forecast parquet complete |
| 10 | Metrics tables and Diebold-Mariano results | Includes worked-example unit test |
| 11 | Explainability figures and stability tables | SHAP summary, dependence, PDP/ICE, stability metrics |
| 12 | RQ answers | RQ1 accuracy table; RQ2 consistent-growth list and sensitivity; RQ3 driver ranking with groups; RQ4 stability and interpretation |
| 13 | Paper draft (IEEE format) | Sections as in research_plan.md |
| 14 | Re-check of Google Scholar queries and update of the literature review | Six intended queries re-run; novelty statements adjusted |
| 15 | Reproducibility package | Clean-machine run succeeds; README with commands |

### Final caveats

- This plan has not been run; no result, accuracy figure or count of HS-8 lines is known.
- The layout of the older .xls files, the exact meaning of the 8-digit sheet, quantity fields and all external variables remain unverified until Step 1 and Step 4 are done.
- Hyperparameter ranges, thresholds (history, sparsity, growth criteria) and the DM small-sample correction are design assumptions of this plan, not statements from the reviewed papers.
- The literature support is mostly abstract-level and journal quartiles are claimed, not verified.
