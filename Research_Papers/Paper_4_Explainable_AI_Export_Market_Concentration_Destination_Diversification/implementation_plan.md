# Implementation Plan

Paper: Explainable AI-Based Assessment of Export Market Concentration and Destination Diversification in Bangladesh (IEEE Track 5).

References [n] point to the numbered list in Literature_Review.docx in this folder. Most were read at abstract level; "as claimed; verify".

## Ground rules and data facts

**Verified about the data** (C:\Resreach\data\raw):
- 230 EPB country-wise export files (xls and xlsx), FY2010-11 to FY2026-27, cumulative July-start releases split into parts _01 to _06.
- In the one .xlsx inspected: sheets `Country Details`, `Country Summary`, `2 Digit`, `4 Digit`, `6 Digit`, `8 Digit`. `Country Details` lists country rows (ISO2 code + name), each followed by HS 2/4/6/8-digit rows with US$ value.
- Verified fields: country, HS code, description, value in US$.

**Not verified** (check in Step 1 before relying on them): quantity, monthly series, the older .xls layout, whether every fiscal year has a full July-June release, whether parts overlap.

**External (not in the data, must be sourced and labelled external/unverified):** partner GDP, population, distance, tariffs, trade agreements, LDC-graduation or EU GSP status, exchange rates, and world export totals for country-level RCA. Candidate sources: World Bank WDI, CEPII gravity database, WTO tariff data, IMF. Whether each is accessible and its licence must be checked.

**Constraint:** Python is not installed on the author's machine (Step 0).

**Honesty rules for this project:** no result is assumed in advance; every external number is labelled with its source and download date; no causal claims.

---

## Step 0. Environment

1. Install Python 3.11 or 3.12 (python.org installer or `winget install Python.Python.3.11`), tick "Add to PATH". Verify: `python --version`.
2. Create the repo structure (Step 12) and a virtual environment:
   ```
   python -m venv .venv
   .venv\Scripts\activate
   pip install pandas numpy openpyxl xlrd pyarrow scikit-learn scipy statsmodels shap matplotlib seaborn pycountry rapidfuzz joblib tqdm pytest jupyterlab
   pip install pyfixest        # optional: PPML with high-dimensional fixed effects
   pip install xgboost lightgbm   # optional comparators
   pip freeze > requirements.txt
   ```
   Note: `xlrd` (version 2 or later) reads only legacy .xls; `openpyxl` reads .xlsx. If pip is blocked on the machine, use a different network or a cloud notebook (Colab or Kaggle) for the heavy steps.
3. Fix random seed constants (for example `SEED = 42`) in `config.py`. Record Python and package versions in the run log.
4. Put raw files outside git or use Git LFS; commit only processed Parquet and code (the raw folder is about 421 MB per the project notes).

Output: working environment, `requirements.txt`, `config.py`.

## Step 1. Inventory and parsing

1. **File inventory.** List all 230 files with `pathlib`. Parse each filename into: fiscal year, cutoff period (July-X), report id (`_rNN_`), part number (`_01.._06`), extension. Month names are in Bengali with spelling variants (the project notes mention ফ্রেবুয়ারি / ফেব্রুয়ারি, জানুয়ারী / জানুয়ারি, stray `্`). Build a month-name mapping table; normalise Unicode with `unicodedata.normalize("NFC", s)` and strip stray signs before lookup. Log any unmapped name instead of guessing.
2. Exclude non-data files (one .jpg screenshot per the project notes). Log exclusions.
3. **Layout probe.** For one file per fiscal year and per extension, open it and print sheet names, first 30 rows of `Country Details`, and the last 10 rows. Record whether sheets, headers and code patterns match the verified .xlsx. Record unknown layouts in a table `layout_report.csv`. This is the first time the older .xls layout is checked.
4. **Parser.** For each workbook, iterate rows of `Country Details`:
   - A country row matches `^([A-Z]{2}):\s*(.+)$` (ISO2 + name; confirm with the probe).
   - An HS row matches `^(\d{2}|\d{4}|\d{6}|\d{8}):\s*(.+)$`; level = number of digits.
   - Value: the US$ column (identify by header text; do not assume the column index).
   - Output a long table with columns: `fiscal_year, cutoff_month, report_id, part, country_iso2, country_name, hs_code, hs_level, description, value_usd, source_file, source_sheet, source_row`.
   Use `openpyxl` in read-only mode for .xlsx, and `xlrd` for .xls. Process files in a loop with `tqdm`; write one Parquet per file to `data/interim/parsed/` so a failure does not lose work.
5. **Parsing validation.**
   - Sum of HS2 values per country should equal the country total (or the `Country Summary` sheet value). Report mismatch counts and size. Do not force equality; log tolerance (for example 1 US$ rounding).
   - Sum of HS4 under each HS2, HS6 under HS4, HS8 under HS6.
   - Row counts per file and per country; confirm that every country row got at least one HS row or is flagged.
6. Output: `data/interim/inventory.csv`, `layout_report.csv`, parsed Parquet files, `parse_log.txt`.

## Step 2. Cleaning

1. **Combine parts.** For each fiscal year and cutoff, check whether parts `_01` to `_06` contain different countries (a split) or overlapping rows (duplicates). Rule: if the same (fiscal_year, cutoff, country, hs_code) appears in more than one part, compare values; keep one if equal, flag if different. Do not sum parts unless the probe shows they are disjoint slices of one report.
2. **De-cumulation.** Releases are cumulative from July. For year Y and cutoff months m1 < m2 < ..., period value = cum(m_k) - cum(m_{k-1}). Check availability of every cutoff first; if some cutoffs are missing, only the cumulative values are valid. For the destination-level annual analysis (the main design) use the latest full-year cumulative release (July-June) per fiscal year if present; de-cumulation is needed only for monthly or in-year work, which is optional here.
3. **Revisions.** The same period can appear in different report ids (`_rNN_`). Rule: for each (fiscal_year, cutoff) keep the highest report id (assumed latest; verify it is a revision sequence and not a different report type), and store the revision difference in a column to quantify revision size. Negative values from differencing are flagged as revision artefacts and not silently clipped.
4. **Month names.** Use the mapping from Step 1; unresolved labels stop the pipeline with a clear error.
5. **Duplicates.** Drop exact duplicate rows; flag near-duplicates (same key, different value).
6. **Country harmonisation.**
   - Key on ISO2 code from the file, not on the name. Build `country_map.csv` with `iso2, iso3, canonical_name, region, income_group (external), notes`.
   - Check that one ISO2 code does not carry several names across years, and that one name does not carry several codes. Use `pycountry` for ISO3 and `rapidfuzz` only to propose matches for manual review.
   - Handle changes over time (for example successor states, name changes) by an explicit mapping table with dates; document each decision.
7. **Aggregate and regional rows.** Exclude non-country rows (regions, "others", unspecified, totals, bunkers or ship stores, if present). Detect them by code pattern (non-ISO2 codes), keywords, and by manual review of the full country list. Keep them in a separate table so totals can be reconciled. Whether and how such rows exist in the EPB files is not verified; inspect.
8. **Missing versus zero.** A destination absent in a year means no recorded exports (structural zero) or a data gap; the files cannot tell them apart by themselves. Rule: within a fully parsed fiscal year, absence is coded as zero; for fiscal years with parse failures or partial coverage, absence is coded NA and excluded. Record the rule and the list of NA years.
9. **Partial years.** FY2026-27 and possibly the latest year are partial (cumulative to some month). Exclude partial years from annual indices, or show them separately labelled "year-to-date". Do not compare year-to-date with full years.
10. **Outliers.** Flag, do not delete: destination-year values whose year-on-year log change is beyond 3 median absolute deviations, and known shocks (COVID-19 in FY2019-20, other disruptions the project notes mention, such as Jul-Aug 2024). Use shock dummies and sensitivity runs (with and without flagged points).
11. **HS version changes.** Aggregations at HS2 are mostly stable across revisions; for HS6 and HS8, use a concordance (external, for example UN HS conversion tables) only if product-level comparisons across HS2012, HS2017 and HS2022 are needed; otherwise restrict product-level analysis to HS2 and HS4 chapters. State this limit.
12. **Currency and prices.** Values are nominal US$. Optional: deflate with a US price index (external) for a robustness run. Quantity is not verified, so unit-value analysis is out of scope.

Output: `data/processed/export_long.parquet` (clean long table) plus `data_dictionary.md`, `cleaning_log.csv`, `country_map.csv`.

## Step 3. Organising the data

1. **Cube.** Build `X[c, p, t]` = export value (US$) to destination c of product p (HS2 and HS4; HS6 or HS8 optional) in fiscal year t. Store as a long Parquet with a complete grid for analysis countries (explicit zeros per Step 2.8).
2. **Totals.** Destination totals `V[c, t] = sum_p X[c,p,t]`; product totals `P[p, t]`; grand total `T[t]`.
3. **Shares.** `s[c,t] = V[c,t] / T[t]`; product-destination shares `s[c|p,t] = X[c,p,t] / P[p,t]`.
4. **Top-N markets.** Rank destinations per year; define the "major market set" as the top N (N = 5, 10, 20) in a reference year or the union across years; store as a config parameter.
5. **Reconciliation check.** `T[t]` computed from the cube must equal the sum of parsed country totals; report the difference. If a national total is available externally (EPB total export figure), compare and label the source.
6. **Time split (defined here, used in Steps 7 to 9).** Train: earliest years up to a cutoff; validation: next block; test: the latest complete fiscal year(s). Example (to be fixed after the available full years are known): train FY2010-11 to FY2020-21, validation FY2021-22 to FY2022-23, test the latest full year. No random shuffling. Hold the test period out until the final run.
7. **External merge tables.** Create empty templates for external covariates keyed by `iso3, year` (Step 5), with columns `value, source, retrieved_on, licence_note`.

Output: `data/processed/cube_destination_product_year.parquet`, `destination_year.parquet`, `splits.json`.

## Step 4. Concentration and diversification metrics

All computed per fiscal year t on destination totals `V[c,t]`, unless stated. Write each as a tested function in `src/metrics.py`.

**Formulas** (with N = number of destinations with V > 0):
- Market share: `s_c = V_c / sum_j V_j`.
- Herfindahl-Hirschman Index: `HHI = sum_c s_c^2` (range 1/N to 1; some authors multiply by 10,000, state the scale used).
- Normalised HHI: `HHI* = (HHI - 1/N) / (1 - 1/N)` (0 = even, 1 = single market). Note that N changes over time, so also report the un-normalised HHI.
- Effective number of markets: `N_eff = 1 / HHI`.
- Top-1 share `s_(1)` and top-5 share `sum_{k=1..5} s_(k)` (shares sorted in descending order).
- Shannon entropy: `H = - sum_c s_c ln s_c` (take `0 ln 0 = 0`); evenness `J = H / ln N`; also `exp(H)` as a diversity count.
- Theil index (Theil T): `T = ln N - H` = `(1/N) sum_c (V_c/mu) ln(V_c/mu)` where `mu = mean V`. It decomposes into between-group and within-group parts when destinations are grouped (for example by region), as used on products in [3].
- Per-product destination HHI: for product p, `HHI_p = sum_c (X_cp / P_p)^2`; summarise by value-weighted mean and by the share of export value in products with `HHI_p > threshold` (the threshold is a parameter and a convention, not a standard).
- Destination growth: `g_c,t = V_c,t / V_c,t-1 - 1` (undefined if V_c,t-1 = 0; use log-difference on log1p values or mark entries), and CAGR over a window: `CAGR = (V_end / V_start)^(1/n) - 1`.
- Contribution to growth: `(V_c,t - V_c,t-1) / T_{t-1}`.
- Market entry: destination with `V_c,t-1 = 0` and `V_c,t > 0` (also a minimum-value version with a threshold to avoid noise). Exit: `V_c,t-1 > 0` and `V_c,t = 0`. Report counts per year and the value share of entrants.
- RCA (Balassa [1]) at destination-product level needs world totals: `RCA_cp = (X_cp / X_c.) / (X_.p / X_..)`. Here the numerator uses Bangladesh's exports to destination c and the denominator needs total exports of all exporters to c, which are external. The EPB data alone supports only Bangladesh-side shares. Use RCA only if an external partner-import dataset (for example UN Comtrade mirror data) is added, and say so. Alternatively report Bangladesh's own product share in destination c's imports where available.
- Extensive and intensive margins (after [3, 4]): number of destinations with V above a threshold versus average value per destination.

**Worked example** (hypothetical numbers for illustration only; not Bangladesh data). Year 1 exports in US$ million to five destinations: A 400, B 300, C 150, D 100, E 50. Total 1,000.
- Shares: 0.40, 0.30, 0.15, 0.10, 0.05.
- HHI = 0.16 + 0.09 + 0.0225 + 0.01 + 0.0025 = 0.285.
- N = 5, so 1/N = 0.20; HHI* = (0.285 - 0.20) / 0.80 = 0.106 (rounded).
- N_eff = 1 / 0.285 = 3.51.
- Top-1 share = 0.40; top-5 share = 1.00 (only five markets here).
- Entropy: terms -s ln s = 0.3665, 0.3612, 0.2846, 0.2303, 0.1498; H = 1.3923; ln 5 = 1.6094; evenness J = 0.865; exp(H) = 4.02.
- Theil T = ln 5 - H = 1.6094 - 1.3923 = 0.217.
- Year 2 exports: A 480, B 330, C 120, D 110, E 60 (total 1,100). Growth: A +20 percent, B +10, C -20, D +10, E +20; total +10 percent. Year 2 shares: 0.436, 0.300, 0.109, 0.100, 0.055; HHI = 0.1904 + 0.09 + 0.0119 + 0.01 + 0.0030 = 0.3053. HHI rose from 0.285 to 0.305 even though total grew, because A grew fastest among the larger markets. Entries: none; exits: none.
- Per-product example: product P sold to three destinations with 60, 30, 10: shares 0.6, 0.3, 0.1; HHI_P = 0.36 + 0.09 + 0.01 = 0.46.
These numbers must be reproduced as unit tests (`tests/test_metrics.py`) before running on real data.

**Procedure**
1. Compute the indices per year for all destinations, and for the top-N set; plot the time series with the sample size N per year.
2. Compute the same indices separately for HS2 chapter groups (for example garments chapters 61 and 62 versus others) to answer RQ2. The grouping must be defined from the HS codes and stated.
3. Per-product destination HHI table and the list of products with high single-market dependence, with their value shares.
4. Bootstrap the indices over products (resample products with replacement within the cube) to give uncertainty bands; state that this treats product lines as independent draws, which is a simplification.
5. Statistical analysis: trend tests (for example Mann-Kendall via `scipy` or `pymannkendall`, optional) and a comparison of means between periods (for example before and after FY2019-20) with Welch t-test or Mann-Whitney U; report effect sizes and caveats about autocorrelation.

Output: `results/tables/concentration_by_year.csv`, `product_destination_hhi.csv`, `entry_exit_counts.csv`, figures. These answer RQ1 and RQ2.

## Step 5. Feature engineering for destination-level performance

Unit of analysis (decide in a pilot; default is destination x year, n about number of destinations x years, which is small, and an extended version destination x HS2 chapter x year):
- Target (Step 7) uses the next year, so features at year t use only information up to t.

**Internal features (from EPB data):**
- `log_V_t`, lags `log_V_{t-1}`, `log_V_{t-2}` (use log1p).
- Growth `g_t`, 3-year CAGR, volatility (std of growth over trailing 3 or 5 years), years since first export (if observed).
- Destination share `s_c,t` and its change; rank.
- Product-mix diversity of exports to c: number of HS2 chapters above a threshold, HHI of the product mix, entropy of the product mix, share of garment chapters (chapters 61, 62) in exports to c.
- Concentration contribution of c (share squared).
- Number of active HS4 or HS6 lines to c.
- Shock dummies (COVID year).

**External features (NOT in the data; mark external/unverified; each needs a source, retrieval date and licence note):**
- Partner GDP and GDP per capita, population (World Bank WDI).
- Distance, contiguity, common language, colonial links (CEPII gravity data).
- Applied tariffs facing Bangladesh (WTO or equivalent) and preferential status.
- Trade agreements in force (WTO RTA database or equivalent).
- LDC-graduation or EU GSP/EBA status dummies (to be constructed from official EU and UN sources; dates to verify).
- Bilateral exchange rate or real exchange rate (IMF or central bank).
- Partner import demand, if mirror data are added.
- Partner policy uncertainty indices (compare [16]), optional.

**Rules:** all lags built per destination without using future rows; rolling features use only past data; scaling fitted on the training period only; categorical variables (region) one-hot encoded for K-Means and as ordinal or one-hot for trees. Missing external values: impute with training-period median only if missingness is below a threshold (for example 10 percent), otherwise drop the feature or the destination; record counts. Feature groups are defined now for grouped SHAP (Step 10): `own_history`, `size_share`, `product_mix`, `partner_economy`, `distance_geography`, `policy_access`, `shocks`.

Output: `data/processed/features_destination_year.parquet`, `feature_dictionary.md` (with an "external" flag and source column).

## Step 6. Model selection (why chosen, why not others)

| Model | Role | Why chosen | Why not (or only secondary) |
|---|---|---|---|
| K-Means | Cluster destinations by profile (RQ3) | Simple, fast, standard; works with a few standardised features; centroids are interpretable | Assumes roughly spherical clusters and needs k fixed; sensitive to scaling and outliers; so it is paired with hierarchical clustering and stability checks. Clustering of trade matrices has precedent [6] |
| Hierarchical (Ward, average linkage) | Cross-check clusters; dendrogram for market groups | Deterministic; dendrogram shows nested groups; suits small n; no need to fix k beforehand | Cost grows with n squared (not a problem here); chaining with single linkage, so Ward or average linkage preferred |
| Random Forest [25] | Main supervised model for destination performance (RQ4) | Handles non-linearity and interactions in small tabular data; few hyperparameters; out-of-bag error and permutation importance built in; exact TreeSHAP available [28]; tree ensembles are reported as strong for trade data [17-19, 22] and are the model class studied in explainable trade work [20] | Cannot extrapolate beyond the training range of the target (relevant for trending exports); importance is biased toward high-cardinality features, so it is cross-checked with permutation importance and SHAP |
| Gradient boosting (XGBoost or LightGBM), optional | Comparator | Often more accurate on tabular data; TreeSHAP works; used with SHAP for exports in [22] | More hyperparameters and overfitting risk with small n; adds complexity; keep optional and report as a sensitivity |
| PPML gravity [11, 13] | Econometric benchmark | Standard for bilateral flows with zeros; the comparison follows the argument in [13] that gravity is strong for counterfactuals and ML for flow prediction; transparent coefficients | Needs external covariates; theory suggests fixed effects for multilateral resistance [10]; with Bangladesh as the only exporter, exporter fixed effects are absorbed, so identification rests on partner variation and time effects |
| Hurdle or two-part model, optional | Extensive vs intensive margin | Follows [12] logic: whether a market is served and how much | Needs enough zeros at the chosen unit (more relevant at destination x product level) |
| LSTM, Transformer, GNN | Not used as main models | Reported useful for trade forecasting [17, 22, 23] | Series per destination are short (annual); deep models need more data; explanation is harder; the paper's contribution is explainability, not maximal accuracy. A GNN is flagged as future scope |
| Interpretable models (regularised regression, shallow trees) | Transparent baselines | Follow [31]: show when a transparent model does about as well | May miss non-linearity |
| LIME [29] | Local explanation comparator only | Widely known | Local linear surrogates may be unfaithful and unstable [29, 34]; SHAP is main |

Selection principle: choose the simplest model that meets accuracy needs on the validation years; report all comparators regardless of outcome.

## Step 7. Training

**7.1 Clustering (RQ3 groundwork)**
1. Features per destination (reference window, for example the latest three full years averaged): log value, share, 3-year CAGR, volatility, product-mix HHI, garment share, and optionally external GDP per capita and distance (flagged external).
2. Standardise (z-score) using `StandardScaler`; consider `PowerTransformer` or log for skewed variables.
3. K-Means (`sklearn.cluster.KMeans`, `n_init=50`, fixed seed), k = 2 to 10. Choose k by: elbow of inertia, silhouette score, Davies-Bouldin (lower is better), Calinski-Harabasz, and stability (adjusted Rand index across bootstrap resamples and across different reference windows). Do not select by a single metric.
4. Hierarchical (`AgglomerativeClustering` or `scipy.cluster.hierarchy`, Ward linkage on standardised features): cut the tree at the same k values; compute the cophenetic correlation; compare partitions with K-Means by adjusted Rand index.
5. Small clusters of one or two destinations are reported as outliers; do not hide them.

**7.2 Supervised target definitions** (state the chosen one before looking at test results)
- T1 (regression): `y = log1p(V_{c,t+1})`, next-year export value to destination c. Features at year t.
- T2 (regression on change): `y = log1p(V_{c,t+1}) - log1p(V_{c,t})`. Useful because T1 is dominated by persistence.
- T3 (classification, "market-growth class"): class from next-year growth; thresholds defined on the training years only (for example terciles: low, medium, high; or a binary "high growth" if growth is above the training median), and only for destinations with `V_{c,t}` above a minimum-value threshold to avoid growth from tiny bases.
- Report T2 and T3 as primary for the explanation (persistence makes T1 trivially accurate), and T1 as an accuracy reference.

**7.3 Splits and tuning**
- Time-based expanding window: for fold k, train on years up to t_k, validate on t_k + 1 (blocked CV as recommended in [26]). Tuning uses only the training and validation years.
- With destinations as repeated units, also run a destination-held-out check (all rows of a group of destinations left out), inspired by [19], to see whether the model generalises to new destinations.
- Random Forest hyperparameters (`RandomForestRegressor` or `RandomForestClassifier`): `n_estimators` 300 to 1000, `max_depth` None or 6 to 20, `min_samples_leaf` 1 to 10, `max_features` sqrt or 0.3 to 0.7, `bootstrap=True`, `random_state=SEED`. Use randomised search with the time-series folds (`TimeSeriesSplit` or a custom splitter), and keep the grid small given small n.
- Gradient boosting (optional): learning rate 0.01 to 0.1, depth 2 to 6, subsampling, early stopping on the validation fold.
- PPML (`statsmodels` GLM Poisson with robust standard errors, or `pyfixest.fepois`): `V_{c,t+1} = exp(b0 + b1 log GDP_c + b2 log dist_c + ... + year effects) x error`; estimate in levels, not logs [11]. Report cluster-robust standard errors by destination.
- Class imbalance for T3: `class_weight="balanced"` and report per-class metrics.
- All preprocessing (imputation, scaling) inside a `Pipeline` fitted on training folds only.

Output: `models/` (joblib files), `results/cv_results.csv`, tuned-parameter record.

## Step 8. Testing

1. Freeze the model, features and thresholds from the training and validation stage.
2. Retrain on train + validation (document that this is done), predict the held-out latest full year(s). Do this once; do not tune after seeing test results.
3. Walk-forward test (optional): repeat forecasting origin by origin and report the distribution of errors.
4. Baselines on the same test rows: naive (`V_{t+1} = V_t`), last-year growth carried forward, linear regression with lags, PPML, and the transparent baseline (HHI and share-based rule).
5. Shock robustness: report test errors with and without flagged outlier years or destinations.
6. Check calibration for classification (reliability table) and look at the largest errors by destination.

## Step 9. Evaluation

**Clustering validity:** silhouette, Davies-Bouldin, Calinski-Harabasz, cophenetic correlation, adjusted Rand index (K-Means versus hierarchical, and across resamples). Describe clusters with the mean of original (unscaled) features and the member lists. External validity is limited because there is no ground truth; say so.

**Regression metrics:** RMSE and MAE on log1p scale and on level scale; MAPE or sMAPE with care for small bases (use weighted APE, `sum |error| / sum actual`); R squared for T1; rank correlation (Spearman) of predicted versus actual growth for T2.

**Classification metrics (T3):** macro F1, per-class precision and recall, balanced accuracy, confusion matrix; use a baseline of predicting the majority class.

**Comparison with PPML gravity:** same test rows and same target; report the metric difference and a Diebold-Mariano style test on loss differences (the test is in the project collection; with very few test points, state that power is low), or a paired bootstrap of the loss difference. Report cases in which gravity wins; this is consistent with [13].

**Uncertainty:** bootstrap confidence intervals for metrics (resample destinations), and for RF use quantile spread across trees or quantile regression forests (optional).

**Statistical analysis for the descriptive part:** confidence intervals for index values (Step 4.4), trend tests, and comparisons across periods.

## Step 10. Explainability (SHAP) and the Trustworthy AI checklist

**SHAP procedure** (`shap.TreeExplainer` on the Random Forest or boosted model [27, 28]):
1. Compute SHAP values on the held-out evaluation rows (and, for comparison, on training rows). Use `shap_values = explainer.shap_values(X)`; with RF classifiers choose the class explained and state it.
2. **Global:** mean absolute SHAP per feature (bar plot) and beeswarm summary plot; compare the ranking with permutation importance (`sklearn.inspection.permutation_importance` on validation data) and the RF impurity importance. Report rank correlations between them.
3. **Dependence:** `shap.dependence_plot` for the top features (for example lagged value, share, partner GDP) with the strongest interaction feature; inspect non-monotonic patterns.
4. **Local:** force or waterfall plots for selected destinations (a large market, a fast-growing small market, a declining one) to explain individual predictions. Local plots are illustrative cases, not proof.
5. **Grouped features:** sum SHAP values within the feature groups from Step 5 to give group-level importance (for example `policy_access` versus `own_history`). Check additivity (`base value + sum of SHAP = prediction`).
6. **Interactions:** `explainer.shap_interaction_values` for the top few features if compute allows.
7. **Correlated-feature caveats:** compute the correlation matrix and variance inflation factors; where features are strongly correlated (GDP, population, GDP per capita, lagged value, share), credit can be split or shifted between them [28, 34]. Mitigate with grouped SHAP, dropping redundant features, and comparing the interventional and path-dependent variants (`feature_perturbation="interventional"` with a background sample versus `"tree_path_dependent"`). Report differences.
8. **Stability:** repeat for each time-based fold and for 20 or more random seeds and bootstrap resamples; report the distribution of the global ranking (mean rank and interval), the Kendall tau between folds, and the top-k overlap. Features whose rank varies widely are reported as unstable.
9. **Interpretation limits:** SHAP describes the fitted model's behaviour, not causal effects; say "associated with higher predicted export growth" and never "causes". Do not interpret external-covariate effects as policy effects.
10. **Comparison with a transparent baseline [31]:** show the same top drivers from the PPML coefficients and discuss agreement or disagreement.
11. **Optional LIME comparison [29]:** run on a handful of cases to examine agreement with SHAP, and report instability if found.

**Trustworthy AI checklist** (fill in and publish in the paper's appendix)
| Item | Evidence to provide |
|---|---|
| Data provenance | File list, hash (for example SHA-256) of each raw file, parser version, date of processing |
| Data quality transparency | Validation report (parent-child sums), counts of excluded rows, revision handling, missing versus zero rule |
| External data | Source, retrieval date, licence, and an "external/unverified" label for each variable |
| Fairness and coverage | Weighted and unweighted results; small destinations not dropped without notice; list of destinations with too little data |
| Explainability | Global, local, dependence, grouped SHAP; comparison with permutation importance and PPML |
| Robustness | Stability across folds and seeds; sensitivity to thresholds, outliers and COVID years |
| Uncertainty | Bootstrap intervals for indices and metrics |
| Limitations | Stated list (Section Threats to validity in research_plan.md) |
| Reproducibility | Fixed seeds, requirements.txt, one-command pipeline, version-controlled code, data dictionary |
| No overclaiming | No causal language; no policy counterfactuals from ML [13]; clear separation of description, prediction and explanation |
| Security and privacy | Data are aggregate national statistics, not personal; confirm there is no restricted data in the repository |

## Step 11. Alternative-market scoring (RQ3)

Purpose: a transparent screening score, not a forecast of success.

Candidate set: destinations other than the top-N incumbents (N from config), with a minimum data requirement (for example at least a set number of years with non-zero exports; threshold is a parameter).

Components, each rescaled to [0, 1] (use percentile rank among candidates to limit outlier effects):
- **Growth G_c:** 3-year CAGR of exports to c, or the model-predicted growth from T2 (state which); require a minimum base to avoid tiny-base spikes.
- **Size S_c:** log of Bangladesh's recent exports to c (current foothold), or, if external data are added, log of partner's total imports or GDP (market size; external).
- **Accessibility A_c:** a composite of external variables: applied tariff (lower is better), preferential or agreement status, distance (shorter is better), LDC-graduation exposure (external). If external data are not available, set A to a neutral value and say the score is then growth and size only.

Formula: `Score_c = w_G G_c + w_S S_c + w_A A_c`, with `w_G + w_S + w_A = 1` (default equal thirds; run a sensitivity analysis over a grid of weights and report rank stability, for example Spearman correlation of ranks and the share of weight combinations in which a market stays in the top 10).

Worked example (hypothetical): market X has percentile ranks G = 0.90, S = 0.40, A = 0.70. With equal weights: Score = (0.90 + 0.40 + 0.70) / 3 = 0.667. Market Y has G = 0.50, S = 0.80, A = 0.60: Score = 0.633. With weights (0.5, 0.25, 0.25): X = 0.45 + 0.10 + 0.175 = 0.725; Y = 0.25 + 0.20 + 0.15 = 0.600. X ranks first under both, but the gap changes.

Also report cluster membership (Step 7.1), SHAP-based reasons for high predicted growth, and a caution that high growth from a small base may be noise. The list is "markets to examine", not a recommendation to invest.

## Step 12. Reproducibility, repository layout and pseudo-code

```
paper4/
  README.md
  requirements.txt
  config.py                  # paths, SEED, top-N, thresholds, splits
  data/
    raw/                     # not in git (hash list in data/raw_hashes.txt)
    external/                # external covariates with source notes
    interim/                 # parsed per-file Parquet
    processed/               # export_long, cube, features
  src/
    inventory.py             # filename parsing, month map
    parse_epb.py             # workbook parsers (xlsx, xls)
    validate.py              # parent-child sums, duplicates
    clean.py                 # de-cumulation, harmonisation, zeros
    metrics.py               # HHI, entropy, Theil, entry/exit
    features.py
    cluster.py
    models.py                # RF, optional boosting, PPML
    explain.py               # SHAP, stability
    score_markets.py
  tests/
    test_metrics.py          # worked-example numbers from Step 4
    test_parser.py
  notebooks/
  results/
    tables/  figures/  logs/
  Makefile or run_all.ps1
```

Pseudo-code:
```
config = load_config()
files = inventory(config.raw_dir)                 # Step 1
layout = probe_layouts(files)
for f in files:
    df = parse_workbook(f, layout[f])             # country rows, HS rows
    validate(df); write_parquet(df)
long = combine_and_clean(all_parsed)              # Step 2
cube = build_cube(long); shares = compute_shares(cube)   # Step 3
idx = concentration_metrics(shares)               # Step 4
feats = build_features(cube, external)            # Step 5
clusters = run_clustering(feats_ref_window)       # Step 7.1
cv = time_split_cv(feats, target=T2, models=[rf, gb, ppml, baselines])
final = fit_on_train_val(best_model); test = evaluate(final, test_rows)   # Steps 8, 9
sv = shap_analysis(final, X_eval); stab = shap_stability(folds, seeds)    # Step 10
scores = alt_market_score(cube, feats, clusters, weights)                 # Step 11
export_tables_and_figures(); write_run_log(versions, seeds, hashes)
```

Reproducibility rules: one command regenerates every table and figure; log package versions and file hashes; keep all thresholds in `config.py`; do not hard-code paths; commit processed data only if size allows (otherwise a download or build script); set `PYTHONHASHSEED` and the random seeds; keep a CHANGELOG of data-cleaning decisions.

## Step 13. Deliverables and checklist

- [ ] Python environment and `requirements.txt` (Step 0)
- [ ] Inventory and layout report, including older .xls files (Step 1)
- [ ] Parsed long table and validation report (Steps 1, 2)
- [ ] Cleaned long table, country map, data dictionary, cleaning log (Step 2)
- [ ] Destination x product x year cube and splits (Step 3)
- [ ] Concentration tables and figures; unit tests for worked example (Step 4)
- [ ] External covariates table with sources and "external" flags (Step 5)
- [ ] Clustering results with validity and stability (Step 7.1, 9)
- [ ] RF (and optional boosting) with time-based CV; PPML benchmark (Steps 6 to 9)
- [ ] SHAP global, local, dependence, grouped, stability (Step 10)
- [ ] Trustworthy AI checklist completed (Step 10)
- [ ] Alternative-market score and sensitivity analysis (Step 11)
- [ ] Repository, README, one-command run (Step 12)
- [ ] Repeat Google Scholar searches (the five queries in the literature review) and update the review and novelty claims
- [ ] Manuscript draft following the IEEE-style organisation in research_plan.md
