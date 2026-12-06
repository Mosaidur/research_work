# Implementation Plan: ML-Based Intelligent Decision Support Framework for Bangladesh's Export Performance

Companion to research_plan.md and Literature_Review.docx. References in square brackets, such as [8], are the numbered references of Literature_Review.docx (40 papers).

## Ground rules and assumptions (read first)
- **Verified facts about the data:** C:\Resreach\data\raw holds 230 EPB country-wise export files (xls and xlsx), FY2010-11 to FY2026-27, cumulative July-start releases split into parts _01 to _06. In the one .xlsx inspected, the sheets are Country Details, Country Summary, 2 Digit, 4 Digit, 6 Digit and 8 Digit; Country Details lists country rows followed by HS 2, 4, 6 and 8-digit rows with a US$ value. Verified fields: country, HS code, description, value in US$.
- **NOT verified:** quantity fields, any monthly series (cumulative cut-offs may give months by differencing, but this depends on which cut-offs exist), and the layout of older .xls files. Every step below that depends on these is marked "(depends on inventory)".
- **Python is not installed on the author's machine.** Step 0 installs it.
- All numbers in worked examples are **illustrative, made up to show the arithmetic**. They are not results and not EPB data.
- Model choices are justified from the reviewed literature, which was mostly read at abstract level. Where a justification is general ML knowledge rather than a claim from a reviewed paper, it is marked "(general knowledge)".

---

## Step 0: Environment
1. Install Python 3.11 (64-bit) from python.org or via winget, then create a virtual environment in the project repo.
2. Pin versions in `requirements.txt` (record exact versions after the first successful install; the list below gives libraries, not versions):
   - Data: pandas, numpy, pyarrow, duckdb, openpyxl (xlsx), xlrd (old .xls, version 2.x reads .xls only), python-calamine (optional, faster Excel reading), pandera (schema checks).
   - Statistics and baselines: statsmodels, statsforecast (AutoETS, AutoARIMA, SeasonalNaive, Croston/TSB for intermittent series), scipy.
   - ML: scikit-learn, lightgbm, xgboost, shap, mapie (conformal intervals).
   - Hierarchy: hierarchicalforecast (MinT and other reconcilers).
   - Deep and foundation (optional): torch, neuralforecast (N-BEATS, TFT), chronos-forecasting or timesfm (optional zero-shot).
   - Clustering: scikit-learn (KMeans, AgglomerativeClustering, silhouette), scipy.cluster.hierarchy.
   - Dashboard: streamlit (primary) or dash, plotly, pydeck optional for maps.
   - Engineering: pytest, ruff, pre-commit, pyyaml or omegaconf, dvc (optional), joblib.
3. Verify installation: a smoke test that imports every library and reads one .xlsx and one .xls from data/raw.
4. Reproducibility basics: fixed random seeds in config, record `pip freeze` output with each run, store the git commit hash in run metadata.
5. Hardware note: tree models and statistical models run on a laptop CPU. Deep models are optional and need a GPU or long CPU runs; [21] reports about 6 GPU-hours per electricity model in its setting (the file's limitation note), so plan accordingly.

---

## Step 1: System architecture

### 1.1 Layers
1. **Ingestion layer:** inventory of raw files, parsing of each workbook to a long table, source-file lineage.
2. **Cleaning layer:** validation, de-cumulation, revision handling, month-name normalisation, de-duplication across parts, missing-versus-zero rules, HS concordance, outlier flags.
3. **Feature store:** panel tables at each aggregation level, calendar features, lags, rolling statistics, cumulative-progress features for nowcasting, segment labels.
4. **Model layer:** baselines, ML models, optional deep and foundation models, reconciliation, nowcasting, per-series selection.
5. **Evaluation layer:** rolling-origin backtests, metrics, interval coverage, significance tests, leaderboard tables.
6. **Explanation layer:** SHAP values for tree models, partial dependence, plain-language driver summaries.
7. **Dashboard layer:** read-only app that loads precomputed artefacts (forecasts, metrics, explanations, data-quality tables).

### 1.2 ASCII architecture diagram
```
 data/raw (230 EPB xls/xlsx)                           Users
        |                                          (analysts, exporters,
        v                                            researchers)
+------------------+     +-------------------+            ^
| 1 INGESTION      | --> | 2 CLEANING        |            |
| inventory, parse |     | de-cumulate,      |            |
| lineage          |     | validate, harmonise|           |
+------------------+     +-------------------+            |
                                  |                       |
                                  v                       |
                        +-------------------+             |
                        | 3 FEATURE STORE   |             |
                        | panel HS2/4/6/8 x |             |
                        | country, lags,    |             |
                        | segments          |             |
                        +-------------------+             |
                                  |                       |
              +-------------------+-------------------+   |
              v                   v                   v   |
      +--------------+   +-----------------+  +-------------+
      | 4a Baselines |   | 4b ML / DL      |  | 4c Nowcast  |
      | SNaive, ETS, |   | LightGBM, XGB,  |  | cumulative  |
      | ARIMA        |   | opt. N-BEATS/TFT|  | in-year     |
      +--------------+   +-----------------+  +-------------+
              \                   |                   /
               v                  v                  v
            +--------------------------------------------+
            | 4d Selection / ensembling + reconciliation |
            |    (MinT) + prediction intervals           |
            +--------------------------------------------+
                  |                          |
                  v                          v
        +------------------+        +---------------------+
        | 5 EVALUATION     |        | 6 EXPLANATION       |
        | rolling origin,  |        | SHAP, PDP, segment  |
        | metrics, DM test |        | profiles            |
        +------------------+        +---------------------+
                  \                          /
                   v                        v
              +-------------------------------+
              | 7 DASHBOARD (Streamlit/Plotly)|-----> Users
              | reads parquet/duckdb artefacts|
              +-------------------------------+
```
Design decision: the dashboard never trains models. A batch job writes versioned artefacts (parquet files and a DuckDB database), which the app only reads. This keeps the app fast, makes results reproducible, and lets the data-quality page show exactly which data version produced a number.

---

## Step 2: Data inventory and parsing of raw EPB files

### 2.1 File inventory (script `01_inventory.py`)
1. List all files under data/raw; exclude non-spreadsheet files (one .jpg screenshot is known).
2. Parse each filename into: fiscal year, cut-off month, report id (`_rNN_`), part number (`_01` to `_06`), extension. Filenames look like `2015-16_..._(July-March)_r136_03_...`, with Bengali month names in some names (from the earlier profiling in IMPLEMENTATION_PLAN.md).
3. Write `inventory.parquet` with columns: file_path, size_bytes, fiscal_year, cutoff_month_raw, cutoff_month_norm, report_id, part, ext, parse_status.
4. Produce a cross-tab fiscal_year x cutoff_month showing which cut-offs exist. **This table decides whether a monthly series can be obtained by differencing, and at which frequency the models run (depends on inventory).**
5. Open every workbook read-only and record sheet names, row counts and the header row. Compare the older .xls layout with the inspected .xlsx; list any differences. Save as `layout_report.csv`.

### 2.2 Month-name normalisation
- Keep a mapping table (`config/months.yml`) from every observed spelling to a canonical month number. Observed variants noted earlier include Bengali forms such as ফ্রেবুয়ারি and ফেব্রুয়ারি, and জানুয়ারী and জানুয়ারি, plus a stray "্" character; English names also occur. Canonical fiscal order: July=1, August=2, ... June=12.
- Normalise Unicode (NFC), strip zero-width characters and extra spaces before lookup. Any unmapped label raises an error that lists the label and file, so nothing is silently dropped.

### 2.3 Parsing a workbook (script `02_parse.py`)
Per workbook, read the sheet Country Details with no header inference, then iterate rows:
1. Detect a code with a regular expression (this pattern comes from the earlier profiling of the .xlsx and **must be re-tested on the .xls files**): `^([A-Z]{2}|\d{2,8}):\s*(.*)$` in the first text column.
2. If the code is two letters, start a new country block: country_iso2, country_name; capture the US$ value on that row as the country total.
3. If the code is digits, set hs_level by length (2, 4, 6, 8), capture the description and US$ value, and attach to the current country.
4. Output a long table: `fiscal_year, cutoff_month, report_id, part, country_iso2, country_name, hs_code, hs_level, description, value_usd, source_file, source_row`.
5. Also read the sheet Country Summary and store country totals for reconciliation checks.
6. Parse in a loop with per-file try/except that records failures in `parse_log.csv`; never abort the whole run on one bad file.
7. Write one parquet file per source workbook (`data/interim/parsed/<file>.parquet`) so reruns are incremental; use DuckDB to query across them.

### 2.4 Parse-time validation checks
- Sum of HS2 values within a country equals the country total (tolerance for rounding); record the discrepancy per country and file.
- Sum of HS4 children equals the HS2 parent, and so on down; record the share of parents with mismatching children (missing lines may be suppressed or merged in the source).
- Country total equals the value in Country Summary.
- Value columns are numeric; record non-numeric cells and their text.
- Row-order assumption (country row precedes its HS rows) holds: first data row must be a country row.

---

## Step 3: Cleaning

### 3.1 Combining split parts (_01 to _06)
- Parts of one report period are concatenated, then checked for duplicates on (fiscal_year, cutoff_month, country, hs_code). Whether parts split by country or by HS level is unknown until inspected (depends on inventory). If identical keys appear in more than one part with equal values, keep one; with different values, keep the part with the later report id and log the conflict.

### 3.2 De-cumulation (cumulative to period values)
- Within a fiscal year and key (country, hs_code), the cumulative value C(m) at cut-off m gives the monthly value `v(m) = C(m) - C(m-1)`, with `C(0) = 0`.
- **Illustrative example:** C(Aug)=100, C(Sep)=160, C(Oct)=150 gives v(Sep)=60 and v(Oct)=-10. The negative value is flagged `revision_negative` and kept in a separate column, not silently clipped.
- Only differences between consecutive available cut-offs are valid. If a cut-off is missing (for example no July-September file), the difference spans two months; store it as a multi-month block with `span_months=2` and do not split it without a rule.
- Keep both versions: `value_cum` (as released) and `value_period` (derived). Models can be trained on either, depending on the frequency decision in Step 4.

### 3.3 Revisions and release vintages
- Cumulative releases for the same period may be revised in later files. Retain `report_id` as a vintage identifier. For backtests, use the vintage available at the forecast origin when vintage information exists (real-time evaluation); otherwise use the latest vintage and state this as a limitation.
- Compare overlapping releases: for each (fiscal_year, cutoff) pair present in more than one report id, compute the revision size. Report the distribution on the data-quality page.

### 3.4 Missing versus zero
- A code absent from a release can mean zero exports, suppressed, or not yet reported. Rule: a (country, hs_code) pair that has ever appeared in the same hierarchy branch is treated as zero when absent in a period where its parent is present and parent totals are consistent; otherwise mark `missing`. Keep the flag `is_imputed_zero`.
- Never impute silently: counts of imputed zeros are reported per level.

### 3.5 Duplicates and hierarchy consistency
- Remove exact duplicate rows; flag key duplicates with different values.
- Enforce parent-child consistency after cleaning; where children do not sum to the parent, add an explicit residual child "OTHER" so that roll-ups remain exact (needed for hierarchical reconciliation in Step 5).

### 3.6 HS concordance
- The period spans HS revisions (the earlier profiling mentions HS2012, HS2017 and HS2022). Build a concordance table at HS6 using the official correspondence tables (source to be downloaded and cited; not in the collection). Map older codes to the current version where mapping is one-to-one; for splits and merges, aggregate to a stable parent (HS4 or HS6 group) and mark the series `concordance_ambiguous`.
- HS8 national tariff lines are Bangladesh-specific and may change independently of the international HS; do not assume stable HS8 histories. Primary modelling levels are HS2, HS4 and HS6; HS8 is shown in the explorer as current-year detail unless inventory shows stable histories.

### 3.7 Country harmonisation
- Standardise country names to ISO 3166 alpha-2; keep the original name. Handle renamed, merged or dissolved entities with a lookup table. Add region and income-group labels from a reference table (source to be cited).

### 3.8 Outliers and structural breaks
- Mark, do not delete: the COVID-19 period (2020), the July-August 2024 disruption mentioned in the earlier plan, and any value more than a robust threshold from the series' rolling median (for example median absolute deviation based, threshold set in config).
- Provide a dashboard toggle to view series with outliers masked. Models are trained on unmasked data with event dummies by default; a sensitivity run masks them.

### 3.9 Currency and price effects
- Values are nominal US$. Optional deflation or exchange-rate adjustment is a robustness run, not the default, because sources are not part of the verified data.

---

## Step 4: Organising the data

### 4.1 Panel structure
- Tidy long panel: `unique_id` (for example `HS4=6109|ISO=US`), `ds` (period), `y` (value), static columns (hs2, hs4, country, region), flags.
- Aggregation tables built from the cleaned bottom level: country total, HS2, HS4, HS6, HS8 totals, and cross-cuts country x HS2, country x HS4, country x HS6 (HS8 only for the explorer). Each table stores both `value_cum` and `value_period`.
- Hierarchy matrix S for reconciliation: two views, (a) total to HS chapter to HS4 to HS6, (b) total to region to country, and the grouped structure combining both (country x HS). Build S with `hierarchicalforecast`'s aggregation helper.

### 4.2 Frequency decision (depends on inventory)
- Option M (monthly): if the cut-off cross-tab shows complete month-by-month cut-offs for most fiscal years, model the monthly series from de-cumulated values.
- Option A (annual and checkpoint): if cut-offs are sparse, model fiscal-year totals (about 16 values per series at best) and treat partial-year cumulative values as checkpoints for nowcasting.
- Record the decision and its evidence in the paper. Both options share the code; only the config differs.

### 4.3 Time splits and rolling origin
- Evaluation protocol: expanding-window rolling origin (time-ordered evaluation; random k-fold is not used because of leakage, per [28]).
- Monthly: initial training window of at least 5 fiscal years (config), then advance the origin by 1 month (or 3 for speed), forecast horizons 1 to 12.
- Annual: initial window of at least 6 fiscal years, forecast horizon 1 (next fiscal year), optionally 2; origins advance one fiscal year. With about 16 fiscal years this gives few origins; state the limitation and prefer pooled evaluation across series.
- Hold-out for the final report: the last complete fiscal year(s) are never used for tuning.
- Hyperparameter tuning uses an inner rolling split inside the training window (nested), never the outer test periods.

### 4.4 Series eligibility and segmentation
- Minimum history rule (config, for example at least 24 months or 5 fiscal years of observations, and at most a set share of zeros). Eligible series get full model competition; ineligible ones get the fallback (seasonal naive, Croston/TSB, or the hierarchy-based allocation) and are flagged as low-confidence.
- Classify demand pattern with ADI and CV2 (average inter-demand interval and squared coefficient of variation; general knowledge, a standard scheme; the file for [24] lists it as an application note) into smooth, erratic, intermittent and lumpy. Report the share of series in each class.

### 4.5 Feature engineering (for ML models)
- Target: log1p of value (or ratio to the series' trailing mean) to stabilise scale across series (general knowledge).
- Lags 1 to 12 (monthly) or 1 to 3 (annual); rolling means and standard deviations; fiscal-month and calendar-month dummies; year-over-year change; share of the series in its parent.
- Static: HS2 chapter, country, region; segment label from Step 5.5 (fit within training windows only, to avoid leakage).
- Known-future events: COVID-period dummy, graduation-period flag (Nov 2026 per [39]; scenario use only, not a forecasted effect).
- Cumulative-progress features for nowcasting (Step 5.7).
- All features are computed with data available at the origin only. A unit test shuffles the future and asserts features do not change.

---

## Step 5: Modelling components (WHY chosen, WHY NOT others)

### 5.1 Baselines: seasonal naive, ETS, ARIMA
- **What:** SeasonalNaive (same period last year), AutoETS and AutoARIMA from statsforecast; Croston, SBA or TSB for intermittent series.
- **Why chosen:** classical models are strong on short series: in the Bangladeshi RMG annual study ETS reached MAPE 8.47% against 19.74% for ARIMA [8] (abstract-level claim); a large RNN study found no clear RNN advantage over ETS and ARIMA on several datasets and ARIMA beating all RNNs on M4 [23] (file notes; table partly misaligned); intermittent-demand baselines SBA and TSB stayed competitive against deep renewal models [24]. Automatic ETS and ARIMA selection is established practice [30]. Every ML or DL claim must beat these to count.
- **Caution:** [30] notes multiplicative-error ETS is unstable with zeros or negatives, which our sparse and possibly negative de-cumulated series can contain; restrict ETS to additive error or positive-only series.
- **Why not only these:** they model each series separately, cannot share information across series, and do not use covariates.

### 5.2 Machine learning: Random Forest, XGBoost, LightGBM
- **Design:** one global model per level (HS2, HS4, HS6 by country) trained across series with the Step 4.5 features, direct multi-horizon strategy (one model per horizon, or horizon as a feature).
- **LightGBM (primary):** fast on many series [26] (reported up to about 20x faster than the baseline GBDT with near-equal accuracy); a retail benchmark found localised tree-based models best against N-BEATS and TFT [27] (abstract); hierarchical-loss LightGBM scaled to a large hierarchy [18] (abstract level).
- **XGBoost (secondary):** regularised boosting [25]; used as a comparison and in the stacked ensemble; its reported benchmarks are not trade data. Aloudah et al. use XGBoost and Random Forest on Saudi exports [1]; Islam et al. report XGBoost and Random Forest good under stable garment demand [10].
- **Random Forest (comparison and importance):** used in export forecasting and product-activation studies [1], [36] and as a base learner in a super learner for shrimp export prices [4]. Kept as a baseline learner and for permutation importance, not as the primary model.
- **Why not only linear models:** nonlinearity and interactions between lags, seasonality and segment (general knowledge; [4] reports lasso as the best single model but far behind the ensemble, per the file).
- **Known limitation (general knowledge):** tree models cannot extrapolate beyond the training range of the target; mitigate with ratio or differenced targets and by keeping ETS in the competition.
- **Tuning:** random search with the nested rolling split; early stopping on an inner validation window; limit tree depth and use strong regularisation because histories are short.
- **Stacking option:** a super learner with a simple meta-learner as in [4], or blending as in [1]; used only if it beats the simple average of top models in the inner backtest (see 5.8).

### 5.3 Deep learning: LSTM and GRU (optional N-BEATS and TFT)
- **LSTM or GRU (optional, gated):** LSTM beat Prophet on Bangladesh total exports [3] and is used in several trade studies [1], [2]; in nowcasting, LSTM beat a dynamic factor model in 10 of 15 combinations in one study but was slow to follow the sharp Q2 2020 fall [13].
- **Why only optional:** [23] cautions that RNNs help mainly on related series and did not clearly beat ETS and ARIMA on common benchmarks; our history is about 16 fiscal years, which is short; deep models need tuning and compute. Rule: train deep models only for the top-N value series, and report them only if they win in the inner backtest.
- **N-BEATS:** strong on M4 per its paper (sMAPE 11.135 against 11.374 for the M4 winner) but headline results use large ensembles [22]; candidate for aggregate and chapter-level series with long histories.
- **TFT:** supports static and known-future covariates, variable selection and quantile outputs [21]; evaluated in the file on datasets of roughly 100k to 500k samples, much larger than ours; used on raw-material trade in [6] and in [1] (where the TFT with GDP did worse than the best models). Candidate only if monthly data are available (depends on inventory).
- **Why not GNN [5]:** it needs a bilateral graph of many exporters (global Comtrade) while our data cover one exporter; out of scope.
- **Why not Prophet as a model line:** it is a weaker comparator in [3]; may be included as one extra baseline if time allows (not reviewed in the 40).
- **Why not more transformer variants:** beyond scope; evidence in the files is abstract-level and not on short trade series.

### 5.4 Foundation models (optional zero-shot baselines)
- TimesFM [19] and Chronos [20] are described as giving competitive zero-shot forecasts. Use them as cheap baselines for short or newly active series where no model can be trained.
- **Why not primary:** evidence in the files is abstract or proceedings-page level on non-trade benchmarks; installation and compute add risk; interpretability is limited.

### 5.5 Clustering for product and market segments
- **Goal (RQ4):** group HS4 or HS6 products and destination markets by behaviour so that users can see strategic groups (for example large stable, fast-growing, volatile, sparse).
- **Features:** log level, growth rate (CAGR over the window), volatility (coefficient of variation of period growth), seasonality strength, share of top destination, number of active destinations, intermittency (ADI, CV2). Standardise features; fit on training windows only when segments are used as model features.
- **Algorithms:** K-Means (k chosen by silhouette and stability across bootstrap resamples, with k in a small range) and agglomerative hierarchical clustering (Ward linkage; dendrogram displayed in the dashboard). Compare solutions with silhouette and a manual review for interpretability.
- **Why chosen:** simple, fast, explainable centroids; hierarchical clustering gives a dendrogram that users can cut at different levels. An export-analytics precedent for interpretable product-level grouping is [36] (explainer networks); similarity-based recommendations are used in [37].
- **Why not density methods or deep clustering (general knowledge):** density-based methods need a density parameter that is hard to tune on mixed-scale features, and deep clustering adds opacity that cuts against the decision-support goal [34].
- **Validation:** silhouette, Davies-Bouldin, bootstrap stability (adjusted Rand index), and a qualitative check that known products (for example the RMG chapters HS61 and HS62) land in sensible segments.

### 5.6 Hierarchical reconciliation (MinT) for coherent roll-ups
- **Problem:** independent forecasts of a country total, HS chapters and country x HS cells will not add up.
- **Method:** compute base forecasts at all levels, then reconcile with MinT: `y_tilde = S (S' W^-1 S)^-1 S' W^-1 y_hat`, where S is the summing matrix and W an estimate of the base-forecast error covariance [16]. Use shrinkage or diagonal (WLS-style) W because the full covariance is hard to estimate [16 file note]. Check non-negativity afterwards; if violated, use a non-negative variant or clip and re-aggregate [15 handles non-negativity explicitly in a Bayesian setting].
- **Illustrative example (OLS, W = identity):** base forecasts total=100, A=60, B=50 (sum 110). With S = [[1,1],[1,0],[0,1]], S'S = [[2,1],[1,2]], S' y_hat = [160, 150]; bottom-level reconciled values = (1/3)[[2,-1],[-1,2]] x [160,150] = [56.67, 46.67]; reconciled total = 103.33. Forecasts are now coherent (56.67 + 46.67 = 103.33).
- **Why chosen:** direct precedent on 13,118 Swiss export series by destination and product [15] (coherence and accuracy gains claimed in the abstract); reviewed in [17]; gives planners numbers that add up.
- **Why not only bottom-up or top-down:** bottom-up inherits noise from sparse series and top-down loses detail; [17] reviews why reconciliation can beat both (abstract level). A single hierarchical-loss model [18] is an alternative when the number of series is very large; it is listed as a future option because the series count here is moderate.
- **Evaluation:** report accuracy at each level before and after reconciliation.

### 5.7 In-year nowcasting from cumulative releases
- **Why this is natural here:** the EPB files are cumulative July-start releases, so at cut-off month m we already know C_m, the fiscal-year-to-date value.
- **Method A, progress-share model:** `y_hat_FY = C_m / s_m`, where s_m is the historical share of annual value accumulated by month m for that series or segment (median over past fiscal years, with seasonality-aware smoothing at group level for sparse series).
  - **Illustrative example:** C_Mar = 300; past shares by March 0.72, 0.74, 0.73 (median 0.73); nowcast = 300 / 0.73 = 410.96 (about 411).
- **Method B, ML nowcast:** LightGBM using C_m, cut-off month, last year's value and month-m share, prior-year growth, and segment, trained on historical (fiscal year, cut-off) pairs, so each fiscal year contributes one example per available cut-off (depends on inventory).
- **Method C, remaining-year forecast:** forecast the remaining months from Step 5.1 to 5.3 and add to C_m; compare with A and B.
- **Intervals:** quantile LightGBM or conformal residuals from past nowcast errors at the same cut-off month.
- **Evidence base:** nowcasting with ML is established for macro and world-trade aggregates [12], [13], [14] (all abstract level except Hopp's later PDF notes); none of them uses partial-year cumulative releases of one exporter at product level, so this is a design assumption to be tested, not a claim.
- **Why not LSTM nowcasting here:** only about 16 fiscal years of history; the extra complexity is not justified until simple methods A and B are beaten [23].
- **Note:** the sample of past nowcast origins is small, which limits conclusions; present the nowcast error by cut-off month, not a single average.

### 5.8 Model selection and ensembling policy per series
1. For each eligible series (or small group of similar series, to reduce noise), compute the inner rolling-origin MASE for each candidate (SeasonalNaive, AutoETS, AutoARIMA, LightGBM, XGBoost, optional deep and foundation).
2. **Selection rule:** choose the candidate with the lowest mean inner-origin MASE, provided it beats seasonal naive by at least a margin set in config (for example a small percentage); otherwise use seasonal naive. Differences smaller than the noise level (assessed with the Diebold-Mariano test on the inner errors, remembering that DM compares forecasts, not models [29]) are treated as ties, and ties go to the simpler model.
3. **Ensembling rule:** forecast = equal-weight mean of the top-k models (k = 2 or 3) when the inner backtest shows the ensemble does better than the best single model; otherwise the single best. Stacked blending as in [1] and [4] is tried only at aggregate levels with enough history.
4. **Fallbacks:** short, sparse or concordance-ambiguous series use the hierarchy-based allocation or intermittent-demand baselines [24]; they carry a "low confidence" flag in the dashboard.
5. Persist the choice and its inner-backtest scores in `model_selection.parquet` so the dashboard's explanation view can show why a model was picked.
6. After selection, reconcile (5.6), then compute intervals (6.3).

### 5.9 Explanation (SHAP)
- Use TreeSHAP for LightGBM and XGBoost models [31], [32]: global bar and beeswarm summaries, dependence plots for lags and seasonality, and per-forecast waterfall values.
- SHAP showed lags as the key predictors in the Saudi study [1] (abstract) and competitor prices in the shrimp study [4]; our expectation (not a finding) is lags and seasonality.
- Provide a plain-language template (for example "this forecast is mainly driven by recent months and by the usual seasonal peak") generated from the top SHAP contributors.
- **Limits stated in the UI:** SHAP explains the model, not causation; for interpretability-first views, the dashboard also shows the baseline ETS decomposition (trend and seasonality), which reflects the argument for interpretable models in high-stakes uses [34]. A workflow comparing models, Shapley importance and inference on Shapley values is described in [33] and can be adapted. Reviews of XAI for economic time series list method limits such as LIME instability over time [35].

---

## Step 6: Training

1. **Train/validate/test windows:** follow Step 4.3. All fitting uses data up to the origin only.
2. **Order of runs:** (i) baselines for all eligible series; (ii) LightGBM and XGBoost global models per level; (iii) optional deep models for top-N series; (iv) selection and ensembling; (v) reconciliation; (vi) nowcast models; (vii) clustering and SHAP.
3. **Per-origin refits:** statistical models refit at each origin (cheap). Global ML models refit at each origin or at every k-th origin (config) with hyperparameters tuned once on the first inner split and then fixed, to bound compute.
4. **Hyperparameter search (LightGBM):** number of leaves, learning rate, number of trees with early stopping, minimum data in leaf, feature and bagging fractions, L1 and L2 regularisation; random search (for example 30 to 50 trials, config) with the inner rolling split.
5. **Determinism:** fixed seeds; record library versions; save fitted models with joblib and a manifest (data version hash, config hash, git commit).
6. **Compute log:** record wall-clock time per model and level so the paper can report cost.
7. **Artefacts written:** forecasts (point and quantiles), inner and outer backtest errors, selection table, SHAP values for sampled series, segments.

---

## Step 7: Testing

### 7.1 Software tests (pytest)
- Parser: golden-file tests on one small .xlsx and one small .xls (trimmed copies kept in `tests/fixtures`, no confidential data).
- Month mapping: every observed spelling maps; unknown label raises.
- De-cumulation: the illustrative example above (100, 160, 150) yields (100, 60, -10) with the negative flagged.
- Hierarchy: S matrix rows sum correctly; reconciled forecasts add up exactly (tolerance 1e-6).
- Leakage test: features at origin t are unchanged if data after t are altered.
- Metrics: each metric function reproduces the worked example in Step 8.
- Data schema: pandera checks (types, ranges, non-null keys).

### 7.2 Model testing (outer test)
- Evaluate the frozen pipeline on the outer rolling origins and the last hold-out fiscal year(s), reporting per level (total, HS2, HS4, HS6, country) and per segment, never only one pooled number.
- Stress tests: results with COVID and 2024 disruption windows included and masked; results by demand class; results by cut-off month for nowcasts.
- Ablations: without cumulative-progress features; without segment features; with and without reconciliation; with and without exogenous event dummies.

---

## Step 8: Evaluation

### 8.1 Point-forecast metrics
Let y_t be actual, f_t the forecast, e_t = y_t - f_t, n the number of test points.
- **MAE** = (1/n) Σ |e_t|
- **RMSE** = sqrt( (1/n) Σ e_t^2 )
- **sMAPE** = (100/n) Σ |e_t| / ((|y_t| + |f_t|)/2). Unstable near zero [23 notes SMAPE instability near zero], so it is reported only for series without zeros, alongside others.
- **MASE** = MAE / ( (1/(T-m)) Σ_{t=m+1..T} |y_t - y_{t-m}| ), the denominator being the in-sample mean absolute error of the (seasonal) naive forecast with period m on the training data (m=1 for non-seasonal or annual data, m=12 for monthly seasonal). Scale-free and defined when zeros occur unless the denominator is zero.
- **WAPE** = Σ |e_t| / Σ |y_t|; value-weighted, so large exports dominate, which matches how planners think about money.
- **Skill vs baseline** = 1 - MASE_model / MASE_seasonal_naive (positive means better than seasonal naive).
- Aggregation across series: report the mean and the median of per-series MASE, and WAPE over the pooled total; a few huge or tiny series can dominate otherwise.

### 8.2 Worked numeric example (illustrative numbers only)
Training series (annual-type, m = 1): 90, 100, 95, 105, 98, 108. Test actuals y = [100, 120, 90, 110]; forecasts f = [110, 115, 100, 100].
- Errors e = y - f = [-10, 5, -10, 10]; |e| = [10, 5, 10, 10].
- **MAE** = (10 + 5 + 10 + 10)/4 = **8.75**.
- **RMSE** = sqrt((100 + 25 + 100 + 100)/4) = sqrt(81.25) = **9.01**.
- **sMAPE:** terms |e|/((y+f)/2) = 10/105 = 0.0952; 5/117.5 = 0.0426; 10/95 = 0.1053; 10/105 = 0.0952; mean 0.08457, so **sMAPE = 8.46%**.
- **WAPE** = 35 / 420 = **8.33%** (sum |y| = 100 + 120 + 90 + 110 = 420).
- **MASE:** naive in-sample absolute differences = |100-90|, |95-100|, |105-95|, |98-105|, |108-98| = 10, 5, 10, 7, 10; sum 42; mean 8.4. MASE = 8.75 / 8.4 = **1.04** (slightly worse than naive on this tiny sample).
- **Prediction-interval coverage** (nominal 80%): intervals [100, 120], [105, 125], [95, 110], [105, 115]; the actuals 100, 120, 90, 110 are inside in cases 1, 2 and 4 and outside in case 3, so empirical coverage = 3/4 = **75%** (with n = 4 this says nothing statistically; real evaluation pools thousands of forecasts and reports coverage by horizon and level). Also report average interval width and the pinball (quantile) loss for each quantile: `L_tau = (1/n) Σ max(tau (y - q), (tau - 1)(y - q))`; proper scoring rules motivate such losses [Gneiting and Raftery 2007, in papers_new, not among the 40].
- **Diebold-Mariano test (illustrative):** two models with errors A = [-10, 5, -10, 10] and B = [-12, 8, -6, 12], squared-error loss. Loss differences d = e_A^2 - e_B^2 = [100-144, 25-64, 100-36, 100-144] = [-44, -39, 64, -44]; mean d = -15.75; sample variance = 2832.25; standard error of the mean = sqrt(2832.25/4) = 26.61; **DM statistic = -15.75 / 26.61 = -0.59** (horizon 1, no autocorrelation correction). With the small-sample (Harvey-Leybourne-Newbold type) factor sqrt((n + 1 - 2h + h(h-1)/n)/n) = sqrt(0.75) = 0.866, the statistic becomes about -0.51, compared with a t distribution with n - 1 = 3 degrees of freedom; far from significant, as expected with n = 4. Real tests use many origins; for horizons h > 1 use a long-run variance estimate. Remember the test compares forecasts, not models [29].
- **MinT example** is in Step 5.6; **nowcast example** in Step 5.7; **de-cumulation example** in Step 3.2.

### 8.3 Evaluation protocol details
- Report per level, per horizon (monthly: 1, 3, 6, 12; annual: 1), per segment and per demand class.
- Compare with seasonal naive and ETS first; only then discuss ML or DL gains.
- Use DM tests on pooled per-series loss differences with multiple-comparison caution (Holm correction for a family of model pairs).
- Interval methods: quantile LightGBM and conformal residual intervals (mapie or manual split-conformal on rolling residuals); report coverage and width.
- Nowcast evaluation: error by cut-off month (July to May) for each fiscal year, comparing methods A, B and C.

### 8.4 Decision-quality and usability metrics for the dashboard
- **SUS (System Usability Scale):** 10 items on a 5-point scale. Score: for odd items subtract 1 from the response; for even items subtract the response from 5; sum all contributions and multiply by 2.5. **Illustrative example:** responses [4, 2, 4, 1, 5, 2, 4, 2, 4, 2] give odd-item contributions 3, 3, 4, 3, 3 = 16 and even-item contributions 3, 4, 3, 3, 3 = 16, total 32, times 2.5 = **80** (illustrative only). SUS is a standard instrument and is not in the reviewed collection; cite its original source when writing.
- **Task completion time and success:** time from task display to a submitted answer; success is a correct answer against a key; count errors and help requests.
- **Comparison condition:** raw spreadsheet or pivot workflow (within-subject, counterbalanced).
- **Uncertainty comprehension:** one question per forecast task, such as "what is the lowest value you would plan for with 80% confidence?", scored against the displayed interval.
- **Decision-quality proxy:** in scenario tasks (for example choose which three products to prioritise), compare the user's choice with a retrospective criterion computed from held-out data (for example realised growth rank). This is exploratory because the number of users is small.
- Interpretability evaluation follows the idea of application-grounded evaluation with domain users (Doshi-Velez and Kim 2017, in papers_new, not among the 40).
- Report means, medians and confidence intervals; no significance claims beyond what the sample allows.

---

## Step 9: Dashboard design

### 9.1 Tools
- **Streamlit (primary):** fast to build, Python-only, easy deployment; **Plotly Dash (alternative)** if multi-page callbacks and finer layout control are needed. Charts with Plotly (line, bar, treemap, sunburst, heatmap, choropleth); SHAP plots exported as Plotly figures or static images; DuckDB or parquet as the data backend; `st.cache_data` for loading artefacts.

### 9.2 Pages
1. **Overview KPIs:** fiscal-year-to-date total (latest release), year-over-year change, nowcast of fiscal-year total with interval, top chapters and destinations, concentration indicator (share of top chapter and top destination), date and version of the data.
2. **Product explorer:** search by HS code or description at HS2, HS4, HS6 (HS8 current year); history chart, seasonality, top destinations, segment label, data-quality flags.
3. **Forecast viewer:** history plus forecast with 50% and 80% intervals, model used and why (selection scores), accuracy of this series in past backtests (MASE, coverage), horizon selector, toggle between reconciled and base forecasts, download CSV.
4. **Market and destination view:** destinations for a product or total, growth, share, concentration over time, heat map of product x destination values.
5. **Segment view:** clustering results; scatter of growth versus volatility coloured by segment; dendrogram; list of members.
6. **Model-explanation view:** SHAP summary for the model class, per-forecast waterfall for the selected series, plain-language driver text, baseline ETS decomposition, warning that SHAP is not causal.
7. **Data-quality view:** files parsed, failures, share of imputed zeros, negative de-cumulated values, revision sizes, hierarchy mismatches, HS concordance ambiguity, data version and last update.

### 9.3 Wireframe (ASCII, forecast viewer page)
```
+----------------------------------------------------------------------------+
| BD Export Intelligence      [Overview][Product][Forecast][Market][Segments]|
|                             [Explain][Data quality]      data v2026.12 ?   |
+----------------------+-----------------------------------------------------+
| FILTERS              |  HS4 6109  T-shirts, knitted  | segment: Large-stable|
| Level: [HS4 v]       +-----------------------------------------------------+
| Product: [6109    ]  |  value (US$)                                        |
| Destination:[All v]  |   ^                         ....  80% band          |
| Horizon: [12 mo v]   |   |                 ____---'''  \ 50% band          |
| Intervals: [x]50 [x]80|  |        ___---'''        ---- forecast           |
| Reconciled: [x]      |   |___---''  history                                |
| Mask outliers: [ ]   |   +----------------------------------------> time  |
|                      +-----------------------------------------------------+
| [Download CSV]       | Model: LightGBM (ensemble top-2)  Why: lowest inner |
|                      | MASE 0.82 vs seasonal naive 1.00   [see details]    |
|                      | Past backtest: MASE x.xx  80% coverage xx%  low-conf: no|
+----------------------+-----------------------------------------------------+
| Driver summary: "Mainly recent months and the usual seasonal peak." [Explain]|
| Caution: forecasts are estimates; intervals widen with horizon.              |
+----------------------------------------------------------------------------+
```
(The numbers in the wireframe are placeholders.)

### 9.4 Design principles
- Always show intervals with point forecasts and say what the interval means in one sentence.
- Show the model and its past accuracy next to every forecast; flag low-confidence series.
- Show data version and provenance on every page.
- Use plain language, colour-blind-safe palettes, and no more than a few colours per chart.
- Keep interactions to filter, select, hover and download; avoid features not needed by the tasks in the usability study.

---

## Step 10: Deployment and reproducibility

### 10.1 Repository layout
```
export-dss/
  README.md
  pyproject.toml / requirements.txt
  config/
    config.yml            # paths, frequency, windows, thresholds, seeds
    months.yml            # month-name mapping
  data/
    raw/                  # not in git (421 MB); DVC or manual copy
    interim/parsed/       # per-file parquet
    processed/            # panel, hierarchy, features
  src/
    ingest/   inventory.py parse_epb.py
    clean/    decumulate.py harmonise.py concordance.py flags.py
    features/ panel.py hierarchy.py features.py segments.py
    models/   baselines.py ml.py deep.py foundation.py reconcile.py nowcast.py select.py
    evaluate/ metrics.py backtest.py dm_test.py intervals.py
    explain/  shap_tools.py narrative.py
    app/      Home.py pages/ (Streamlit)
  tests/      fixtures/ test_parse.py test_decumulate.py test_hierarchy.py test_metrics.py test_leakage.py
  notebooks/  exploration only
  artifacts/  forecasts.parquet metrics.parquet selection.parquet shap/ run_manifest.json
  docs/       data_dictionary.md, usability_protocol.md
```

### 10.2 Configuration, caching and versioned data
- One `config.yml` controls frequency, window sizes, thresholds and seeds; every run writes `run_manifest.json` with config hash, git commit, library versions and data hash.
- The 421 MB raw folder is kept out of git. Track processed parquet with DVC or release it with checksums after checking that EPB terms allow redistribution (not verified).
- Cache parsed files per workbook; reruns skip unchanged files (hash-based).
- The dashboard caches loaded artefacts (`st.cache_data`) and never trains.

### 10.3 Quality gates
- `pytest` and `ruff` in pre-commit; GitHub Actions workflow running the tests on the small fixtures (no raw data in CI).
- A `make reproduce` target (or `python -m src.run_all --config config/config.yml`) that goes from raw files to artefacts.
- A data dictionary documenting every column and flag.

### 10.4 Docker (optional)
- A Dockerfile based on a slim Python 3.11 image that installs pinned requirements and launches `streamlit run src/app/Home.py`. Mount artefacts read-only. Deployment target (university server, cloud service, or local demo) is not decided; a local demo is enough for the paper.

---

## Step 11: Pseudo-code of the pipeline
```
# ---------- INGEST ----------
inventory = build_inventory(raw_dir)                       # filename parsing, month normalisation
for f in inventory.files:
    try:
        long_f = parse_workbook(f)                         # country rows -> HS rows, US$ values
        validate_parse(long_f)                             # parent/child sums, country totals
        write_parquet(long_f, interim_dir / f.stem)
    except Exception as err:
        log_failure(f, err)                                # never stop the run

raw_long = read_all(interim_dir)

# ---------- CLEAN ----------
raw_long = combine_parts_and_dedupe(raw_long)
period   = decumulate(raw_long)                            # v(m) = C(m) - C(m-1); flag negatives, spans
period   = fill_missing_vs_zero(period)                    # rules in Step 3.4, flags kept
period   = harmonise_hs_and_country(period, concordance, country_map)
period   = add_outlier_flags(period, events=[covid, disruption_2024])

# ---------- ORGANISE ----------
panel    = build_panel(period, levels=[HS2, HS4, HS6], by=[total, country])
S, tags  = build_hierarchy(panel)
eligible, fallback = split_series_by_history(panel, min_history, max_zero_share)
feats    = build_features(panel)                           # lags, calendar, segment (train-only)
segments = fit_clusters(feats_train_only)                  # KMeans + hierarchical

# ---------- BACKTEST ----------
results = []
for origin in rolling_origins(panel, initial_window, step):
    train = panel[panel.ds <= origin]
    test  = panel[(panel.ds > origin) & (panel.ds <= origin + horizon)]

    base  = fit_predict_baselines(train, horizon)          # SNaive, AutoETS, AutoARIMA, TSB
    ml    = fit_predict_global_gbm(train, feats, horizon)  # LightGBM, XGBoost; tuned in inner split
    deep  = fit_predict_optional(train, horizon) if use_deep else None
    cand  = merge(base, ml, deep)

    chosen = select_per_series(cand, inner_backtest(train))    # Step 5.8
    coh    = reconcile_mint(chosen, S, W="shrink")             # Step 5.6
    coh    = enforce_nonnegative(coh, S)
    bands  = intervals(coh, residuals_from(train), method="conformal")

    results.append(score(test, coh, bands, train))         # MAE, RMSE, sMAPE, MASE, WAPE, coverage

summary = aggregate(results, by=[level, horizon, segment, demand_class])
dm      = diebold_mariano_pooled(results, pairs=model_pairs, correction="holm")

# ---------- NOWCAST ----------
for fy, cutoff in observed_cutoffs(panel):
    now_A = progress_share_nowcast(panel, fy, cutoff)          # C_m / s_m
    now_B = gbm_nowcast(panel, fy, cutoff)
    now_C = cumulative_plus_forecast(panel, fy, cutoff)
nowcast_scores = score_nowcasts(...)

# ---------- EXPLAIN ----------
explainer = shap.TreeExplainer(final_lgbm)
shap_vals = explainer.shap_values(sample_rows)
narratives = make_driver_text(shap_vals)

# ---------- PUBLISH ----------
write_artifacts(forecasts, summary, dm, nowcast_scores, selection, shap_vals, narratives, quality_report)
write_manifest(config_hash, git_commit, data_hash, lib_versions)

# ---------- DASHBOARD ----------
launch_streamlit(artifacts_dir)                            # read-only app; pages in Step 9
```

---

## Step 12: Risks, ethics and deliverables checklist

### 12.1 Technical risks (summary; fuller table in research_plan.md)
Older .xls layout unknown; negatives after de-cumulation; unverified monthly frequency; HS revision breaks; short histories; sparse series; no Python yet; nowcast sample small; Streamlit performance with large artefacts (use parquet, pre-aggregation, DuckDB).

### 12.2 Ethics and responsible use
- **Data provenance:** state that the data are EPB releases, record file names and release ids, and check EPB terms of use before redistributing data. The dashboard shows data version and last update.
- **Uncertainty communication:** forecasts are never shown without intervals; the interface states that intervals are estimates, that shocks (pandemics, policy changes, LDC graduation effects) can break historical patterns, and that the tool is decision support, not an automatic decision maker. The argument that high-stakes decisions need interpretable models [34] is addressed by showing the baseline decomposition next to SHAP.
- **Fairness of attention:** low-confidence flags prevent sparse, small products from being over-interpreted; avoid ranking products by noisy short-term growth without showing uncertainty.
- **Privacy:** the data are aggregated trade statistics (no firm-level information as far as verified); the usability study collects only role and experience, uses informed consent and stores data anonymously; follow institutional ethics guidance.
- **Misuse risk:** forecasts could be quoted as official; the dashboard footer and the paper state it is a research prototype not endorsed by EPB (unless a partnership exists).
- **Honest reporting:** report all model results including failures; no cherry-picked series; state when baselines win.

### 12.3 Deliverables checklist
- [ ] Python and libraries installed; smoke test passes
- [ ] `inventory.parquet`, `layout_report.csv`, `parse_log.csv`
- [ ] Parsed long table with validation report
- [ ] Cleaned panel with flags (de-cumulation, imputed zeros, outliers, concordance)
- [ ] Hierarchy matrix and series eligibility table
- [ ] Baseline, ML and (optional) DL backtests; selection table
- [ ] Reconciled forecasts and interval coverage report
- [ ] Nowcast evaluation by cut-off month
- [ ] Segments (K-Means and hierarchical) with validation
- [ ] SHAP artefacts and narrative templates
- [ ] Metric tables with worked-example unit tests
- [ ] Dashboard (7 pages) running locally; screenshots for the paper
- [ ] Usability protocol, consent text, SUS and timing data, analysis
- [ ] Reproducibility package: config, manifest, tests, README, optional Dockerfile
- [ ] Extra literature search done (five Google Scholar queries); related work updated
- [ ] Paper draft in IEEE format; references checked against publisher pages
- [ ] Data redistribution terms checked before releasing any dataset
