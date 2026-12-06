# Implementation Plan: Predictive Analytics Framework for High-Growth Export Products in Bangladesh

Bracketed numbers such as [13] refer to the reference list in Literature_Review.docx in this folder. Python is not installed on the author's machine, and Home_I_do.md records that pip is blocked there, so Step 0 includes alternatives. All numeric examples below are illustrative, not results.

## Verified facts and open items about the data

Verified: C:\Resreach\data\raw holds 230 EPB country-wise export files (xls and xlsx) covering FY2010-11 to FY2026-27, as cumulative July-start releases (July, July-August, and so on), with part suffixes _01 to _06 in the file names. In the one .xlsx inspected, the sheets are Country Details, Country Summary, 2 Digit, 4 Digit, 6 Digit and 8 Digit; Country Details lists country rows followed by HS 2, 4, 6 and 8-digit rows with a US$ value. Verified fields: country, HS code, description, value US$.

Not verified: quantity, monthly series, and the older .xls layout.

Observations from file names only (to be confirmed by opening files):
- FY2010-11 has one file, July-March (partial year).
- FY2022-23 has five files, July to July-November only. No July-June file appears, so a full-year value for FY2022-23 may be unavailable.
- A July-June file appears in the names for FY2011-12 to FY2021-22, FY2023-24, FY2024-25 and FY2025-26. FY2025-26 is treated as incomplete until the file content is checked, per the brief.
- FY2026-27 has only July to July-October files (partial).
- FY2015-16 has 72 files (12 releases x 6 parts); other years have 12 to 13 files, one per release, with different suffixes. The meaning of "r" numbers (probably revision or release order) and of _01 to _06 must be established by inspection.
- At most about 13 complete fiscal years are confirmed by name (FY2011-12 to FY2021-22 plus FY2023-24 and FY2024-25), 14 if FY2025-26 proves complete.

## Step 0. Environment

0.1 Install Python 3.11 or newer. Options in order of preference: (a) Miniforge or Anaconda (conda avoids pip restrictions if pip is blocked), (b) python.org installer or winget, (c) Google Colab or Kaggle notebooks with the data uploaded (check that upload of the data is allowed), (d) R with the forecast package [37] for baselines.
0.2 Create an environment (example): `conda create -n paper3 python=3.11` then `conda activate paper3`, or `python -m venv .venv`.
0.3 Libraries:

| Purpose | Library |
|---|---|
| Data handling | pandas, numpy, pyarrow |
| Excel reading | openpyxl (xlsx), xlrd 2.x (xls only) |
| Models | scikit-learn (RandomForestRegressor, RandomForestClassifier, GradientBoostingRegressor, GradientBoostingClassifier), xgboost, lightgbm |
| Time series | statsmodels (ARIMA, ExponentialSmoothing or ETSModel), optionally pmdarima for auto-ARIMA |
| Statistics | scipy (spearmanr, t distribution) |
| Explanation | shap |
| Tuning | optuna (optional) or scikit-learn RandomizedSearchCV |
| Plots | matplotlib |
| Quality | pytest, pyyaml, jupyter |

0.4 Record exact versions with `pip freeze > requirements.txt` (or `conda env export`). Fix random seeds (for example 42) everywhere.
0.5 Windows notes: file names contain Bangla characters, so use pathlib, read paths as UTF-8, and test one file open before looping. Keep the repository path short to avoid long-path problems. Check that the NaN support of RandomForest in the installed scikit-learn version (recent versions only) is available, otherwise impute for RF only.

## Step 1. Inventory and parsing

1.1 Build an inventory table with one row per file: file name, extension, size, fiscal year, period (end month), release code (r number), part number, sheet names, row counts per sheet.
- Extract fiscal year and end month from the file name by regular expression, but also read the title row inside the workbook, because file names may be wrong.
- Record the end month in English (July to June) by mapping the Bangla month names: জুলাই, আগস্ট, সেপ্টেম্বর, অক্টোবর, নভেম্বর, ডিসেম্বর, জানুয়ারি, ফেব্রুয়ারি, মার্চ, এপ্রিল, মে, জুন. Note the names contain spelling variants (for example "্এপ্রিল", "জুলাই-মে" with and without spaces); match by substring, then confirm in-sheet.
1.2 Inspect, for each of the layout eras (FY2010-11 to FY2014-15 .xls; FY2015-16 .xls with parts; later .xlsx), one sample file: header rows, whether the title states the period, column positions, the unit (US$ or other), and whether parts _01 to _06 are separate sheets of one release or different content (for example different country groups). Do not assume.
1.3 Parser design:
- One function per layout, returning a long table with columns: fiscal_year, period_end_month, release_code, part, country, hs_level (2, 4, 6, 8), hs_code (string, zero-padded), description, value_usd.
- Read HS codes as strings so that leading zeros are kept (HS 01 to 09 would otherwise be lost).
- Identify country rows versus HS rows by pattern (country rows have no numeric HS code; HS rows have 2, 4, 6 or 8 digits). Test this rule on every era.
- Use the 8 Digit, 6 Digit, 4 Digit and 2 Digit sheets when they exist, or Country Details otherwise; check that the totals across levels reconcile (the sum of 8-digit values within an HS-6 code should equal the 6-digit value, up to rounding).
1.4 Save parsed data as Parquet in data/interim, one file per source file, plus a combined file. Log parse failures to a CSV.
1.5 Checks: row counts per file, number of distinct countries, number of HS-8 codes per year, total US$ per file. Compare the FY total against the published national total from EPB if available (not verified to exist; flag if not).

## Step 2. Cleaning

2.1 De-cumulation (only if a monthly or period series is wanted). Releases are cumulative from July, so the value for month m is cum(m) minus cum(m-1), for each country x HS code. Because the main design uses annual values, de-cumulation is optional and needed only for same-period features (Step 5). Negative differences indicate revisions and must be flagged, not silently clipped.
2.2 Revisions and multiple releases. The same period may appear in several files (r codes, parts). Rule: for each fiscal year and period, keep the release with the highest revision number only after confirming that the number orders revisions; document the rule and test how much the total changes between releases.
2.3 Annual value. The full-year value is the July-June cumulative release. FY2022-23: if no July-June release exists, set annual value to missing and record the reason. Do not extrapolate Jul-Nov to a full year in the main analysis; keep a sensitivity variant if needed.
2.4 Month names. Handle Bangla and English variants, including spelling variants, with a lookup table kept in config/months.yaml.
2.5 Duplicates. Detect duplicates on (fiscal_year, period, country, hs_code). If duplicate rows come from parts _01 to _06 covering different countries, they are not duplicates; if they repeat identical rows, drop them. Decide only after the Step 1.2 inspection.
2.6 Missing versus zero. A missing HS row in a year means no reported export (treated as zero for sums) only when the release is complete; for product histories, distinguish "not exported" (zero) from "file missing" (NaN, FY2022-23 possibly). Add a boolean `year_observed` flag per year.
2.7 HS concordance. HS is revised periodically (the WCO editions of 2012, 2017 and 2022 are assumed to apply; verify against EPB and the Bangladesh customs tariff). HS-6 codes can be split, merged or renumbered across editions. Plan: (a) work at HS-6 as the main level, (b) obtain official WCO concordance tables (HS2012 to HS2017 to HS2022) and map codes to a common edition, (c) for HS-8 (national tariff lines) group lines that cannot be tracked into their parent HS-6 code, (d) report the share of export value that is matched. Record the HS edition assumption in the paper.
2.8 Outliers. Detect with the log-value year-over-year change and a robust z-score (median and MAD) per product; inspect the top cases manually (for example one-off large shipments). Do not delete; flag, and run a sensitivity analysis with winsorised values.
2.9 Inflation and price effects. Values are nominal US$. Main analysis uses nominal values (as EPB reports them); a sensitivity analysis deflates by a published US price index (source to be chosen, for example US CPI or a unit-value index if quantities are found). State that growth in nominal US$ combines price and quantity changes. Quantity data were not verified; if present, compute unit values.
2.10 Partial-year handling. FY2010-11 (July-March), FY2022-23 (part-year only), FY2025-26 (treated as incomplete until verified) and FY2026-27 are excluded from CAGR and from the label. They may be used only for same-period features (for example July-to-October growth) when matching periods exist in other years. Maintain `is_complete_year` in the panel and assert in code that CAGR never uses a flagged year.
2.11 Output: data/processed/clean_long.parquet and a cleaning log (counts of rows dropped, flagged and corrected).

## Step 3. Organizing the panel

3.1 Panel: one row per product x fiscal year with columns: hs_level, hs_code, fiscal_year, value_usd, n_countries (number of destination countries with positive value, from the country-level rows), is_complete_year, year_observed. Build at HS-6 (main) and HS-8 (secondary or robustness).
3.2 Also keep an HS-2 (chapter) panel for aggregation and category analysis.
3.3 Minimum-history filter. A product enters the modelling set at origin t if it has observed, positive values in at least L of the previous years (suggested L = 4, to be tuned in a sensitivity check) and a minimum base value (Step 4). Products failing the filter are listed separately as "new or thin-history products" and analysed descriptively.
3.4 New-product entry and exit.
- Entry: first year with positive value after zero or missing years. Entry rows are not labelled by CAGR because the start value is zero; the CAGR formula is undefined for V_start = 0. They are tracked as a separate "newly active" list.
- Exit: values dropping to zero. Include exit as an event, and avoid survivorship bias by keeping products that later exit in the training data up to the exit year.
- Intermittent products (positive in some years only) are flagged by the share of zero years.
3.5 Label definition: see Step 4. Features use only years up to the origin year t; the label uses years after t.
3.6 Number of training origins. With about 13 to 14 complete years (and a possible hole at FY2022-23), a feature window of four years and a forward horizon of three years allow only a handful of origins. Compute the exact number once the panel is built and report it. If there are too few, use a one-year-ahead horizon, or define the label on a two-year forward CAGR, and state the trade-off.

## Step 4. Target definition

Let V_t be the export value of a product in fiscal year t (complete years only), t = start, ..., end.

4.1 Formulas.
- Year-over-year growth: YoY_t = V_t / V_(t-1) - 1.
- CAGR over n years: CAGR = (V_end / V_start)^(1/n) - 1, where n = end year minus start year (number of intervals, not number of observations).
- Consistency: share of years with positive growth, = (number of t with YoY_t > 0) / (number of YoY observations).
- Trend slope: the OLS slope b of ln(V_t) on t (needs V_t > 0); exp(b) - 1 approximates the average annual growth rate.
4.2 Worked example (hypothetical product, US$ million): V = 10.0, 11.0, 10.5, 12.6, 14.5 over five consecutive complete years.
- YoY: 11.0/10.0 - 1 = +10.0%; 10.5/11.0 - 1 = -4.5%; 12.6/10.5 - 1 = +20.0%; 14.5/12.6 - 1 = +15.1%.
- Consistency = 3 positive years of 4 = 0.75.
- CAGR with n = 4: (14.5/10.0)^(1/4) - 1 = 1.45^0.25 - 1 = 1.0973 - 1 = 9.7%.
4.3 Small-base artifact example (hypothetical): Product A goes from US$1.00 million to US$2.00 million in 5 years: CAGR = 2^(1/5) - 1 = 14.9%. Product B goes from US$0.01 million to US$0.05 million: CAGR = 5^(1/5) - 1 = 38.0%. B grows faster in percentage terms but its absolute gain is US$0.04 million against US$1.00 million for A. A minimum-base rule (for example V_start at least US$0.5 million) removes B from the high-growth set.
4.4 High-growth label (classification target) at origin t with forward horizon h (suggested h = 3, to be justified by the number of available origins):
- Compute forward CAGR_h = (V_(t+h) / V_t)^(1/h) - 1, defined only when V_t is at least the minimum base B_min and both years are complete and observed.
- Label = 1 if forward CAGR_h is at or above a threshold g*, or the product is in the top q percent of forward CAGR_h among eligible products at that origin; AND V_t is at least B_min; AND (optional) consistency of the forward window is at least c* (for example 0.6) to demand non-erratic growth.
- Label = 0 otherwise among eligible products. Products below B_min are excluded from the label set, not labelled 0.
- Two labelling modes are compared: absolute threshold (g* = 10, 15 or 20 percent) and relative threshold (top 10, 20 or 30 percent, per origin). Relative labels keep class balance stable across years and are less sensitive to a general growth boom or crash.
4.5 Regression targets: forward CAGR_h (or log growth ln(V_(t+h)/V_t)) and, optionally, ln V_(t+1) for value forecasting.
4.6 Ranking target: forward CAGR_h as graded relevance (or the binary label) for ranking metrics.
4.7 Sensitivity grid (to be run, results not assumed):

| Parameter | Values |
|---|---|
| g* (absolute threshold) | 10%, 15%, 20% |
| q (percentile) | top 10%, 20%, 30% |
| B_min (US$ million at origin) | 0.1, 0.5, 1, 5 |
| Horizon h (years) | 1, 2, 3 |
| Consistency c* | none, 0.5, 0.6, 0.75 |
| Minimum history L (years) | 3, 4, 5 |

For each cell, report the number of eligible products, the number of positives, the overlap (Jaccard index) of positive sets with the reference cell, and the Spearman correlation of rankings. Pick the reference configuration before looking at model results, and document it.
4.8 Descriptive analysis for RQ1: for the last complete window, compute CAGR, consistency and trend slope for all eligible products, rank them, and list products that satisfy CAGR at least g*, consistency at least c*, and base at least B_min ("consistent growers"). Provide a chapter-level summary.

## Step 5. Feature engineering

All features at origin t use values from years up to and including t only.

| Feature | Definition | Notes |
|---|---|---|
| lag_value_k | ln(V_(t-k)), k = 0 to 3 | Log scale; missing years stay NaN |
| yoy_lag_k | YoY at t-k, k = 0 to 2 | Clip extreme values at winsorisation limits |
| cagr_past_m | CAGR over the last m years, m = 2, 3 | Only if base positive |
| volatility | Standard deviation of YoY (or of log differences) over the window | |
| trend_slope | OLS slope of ln(V) on year over the window | Requires positive values |
| momentum | YoY at t minus mean YoY of the earlier window | Acceleration |
| consistency_past | Share of positive YoY in the window | |
| share_total | V_t divided by total exports in t | Product share |
| share_chapter | V_t divided by chapter total in t | |
| share_change | Share at t minus share at t-2 | |
| n_markets | Number of destination countries with positive value for the product | From country rows |
| n_markets_change | Change in n_markets over two years | Breadth expansion |
| top_market_share | Share of the largest destination (concentration) | Optional Herfindahl index across destinations |
| age | Years since first positive value | New or old product |
| zero_share | Share of zero years in the window | Intermittency |
| hs_chapter | HS-2 chapter | Target or one-hot encoding fitted on the training window only; CatBoost [17] is an optional alternative for native categorical handling |
| ytd_growth | Same-period (for example July to October) growth of the latest partial year vs the same months of the prior year, if matching releases exist | Optional early signal; must be available at the origin |

Notes:
- Do not use any feature computed from years after t (check by unit test: shift the data and confirm that features do not change).
- Target encoding of the chapter must be fitted inside each training fold to avoid leakage.
- Missing values: leave NaN for XGBoost and LightGBM (they handle missing values natively [13][14]); for scikit-learn Random Forest and Gradient Boosting, check version support or impute with the training median plus a missing-indicator.
- Network-style or relatedness features [22]-[25] are out of scope for the first version; add later if time allows.

## Step 6. Model selection

6.1 Three task views on the same panel:
- Regression: predict forward CAGR_h (or log growth, or next-year log value). Useful for ranking by predicted growth and for RQ2 error analysis.
- Classification: predict the high-growth label. Direct answer to RQ2.
- Ranking: order products by predicted growth or probability and evaluate the top of the list (Precision@K, NDCG, Spearman). Most relevant for the opportunity list; [24] and [26] use top-K style metrics for opportunity prediction.
6.2 Candidate models and why chosen:

| Model | Why chosen | Evidence |
|---|---|---|
| Random Forest | Robust, little tuning, handles non-linearity; strong in economic forecasting | [16], [19]; tree ensembles best in [22], [23], [10] |
| Gradient Boosting (scikit-learn) | Classic boosting baseline, interpretable via PDP | [15] |
| XGBoost | Regularised, sparsity-aware, widely used; used in comparable trade studies | [13]; [24] (XGBoost per product); [1], [7] |
| LightGBM | Fast, histogram-based, native missing values; second boosting implementation for comparison | [14]; [7], [18] |

6.3 Baselines (essential for honest comparison):
- Naive persistence for regression: predicted forward CAGR equals the past CAGR; for classification: label equals "was high-growth in the past window". This tests whether the models add anything beyond momentum.
- Linear regression (ridge or lasso) and logistic regression with the same features. Rationale: simple baselines remain competitive on short series, as in [5] and [8], and linear models were beaten by non-linear ones in [10] only when enough signal existed.
- ARIMA and ETS on each product's value series (statsmodels, or R forecast [37]); their forecast value is converted to implied growth and then to a label. Applicable only to products with enough history; report coverage. [5] found ETS ahead of ARIMA on annual RMG exports.
- Rank by past CAGR (a simple heuristic list) for the ranking task.
6.4 Why not other models (first version):
- LSTM, Transformer, TFT and similar deep models ([1], [3], [4]): they appear strong on some aggregate series, but the product panels here are short and sparse; [18] reports tree-based models ahead of neural models on intermittent, high-turnover product data (abstract-level), and [2] found the neural network the worst base model. Kept as future work.
- GNN [9]: requires a graph design and heavier data; out of scope, future work.
- Matrix completion and KNN/SVD recommenders [26][27]: target activation of products rather than growth; use as related methods, not baselines.
- CatBoost [17]: optional extra, not required by the study scope.
- Hierarchical reconciliation [6]: future extension.
6.5 Decide the primary metric before tuning: PR-AUC for classification and Spearman or Precision@K for ranking; RMSE and MAE for regression. State this in the code config.

## Step 7. Training

7.1 Splits (time-based, leakage-free). Use an expanding window by forecast origin. Example with origins t1 < t2 < ... : for test origin t_k, train on all origins whose label window ends at or before t_k (for horizon h, training origins up to t_k - h), validate inside the training set with the last available origin(s), then test on origin t_k. This avoids using labels that overlap the test period. Random k-fold is not allowed [35]. Where there are too few origins, use blocked folds by time and report that the test set is small.
7.2 Product-level leakage. The same product appears at several origins; its early rows are in training and its later rows in test. This is acceptable in a forecasting set-up (true forecasting situation) but must be stated; as a robustness check, also run a split that holds out a random subset of products entirely.
7.3 Class imbalance. Relative labels (top q percent) fix the positive rate by design; with absolute thresholds, positives may be rare. Handle by: class weights (RandomForest class_weight, XGBoost scale_pos_weight, LightGBM is_unbalance or scale_pos_weight), PR-AUC and F1 as the main metrics (not accuracy), and optionally threshold tuning on validation data. Avoid SMOTE as a default because synthetic rows break the time structure.
7.4 Hyperparameter ranges (starting ranges, tune on validation origins only; random search with a fixed budget, for example 50 trials per model):

| Model | Parameters and ranges |
|---|---|
| Random Forest | n_estimators 200 to 800; max_depth 4 to 20 or None; min_samples_leaf 1 to 20; max_features sqrt, 0.3, 0.5 |
| Gradient Boosting | n_estimators 100 to 600; learning_rate 0.01 to 0.2; max_depth 2 to 5; subsample 0.6 to 1.0; min_samples_leaf 5 to 50 |
| XGBoost | n_estimators 200 to 1000 with early stopping; learning_rate 0.01 to 0.2; max_depth 2 to 8; subsample 0.6 to 1.0; colsample_bytree 0.5 to 1.0; min_child_weight 1 to 20; reg_lambda 0.1 to 10; reg_alpha 0 to 5 |
| LightGBM | n_estimators 200 to 1000 with early stopping; learning_rate 0.01 to 0.2; num_leaves 7 to 63; min_child_samples 10 to 100; feature_fraction 0.5 to 1.0; bagging_fraction 0.6 to 1.0; lambda_l1 and lambda_l2 0 to 10 |

Small-data note: use shallow trees and strong regularisation because the effective sample is limited.
7.5 Probability calibration for classifiers: fit Platt scaling or isotonic regression on the validation origin (time-ordered, not random), then evaluate with Brier score and a reliability plot. Report calibration because the opportunity list will show probabilities.
7.6 Reproducibility: fix seeds, log all configs and results in results/runs/*.json.

## Step 8. Testing

8.1 Hold out the last available origin(s) as the final test set, untouched during tuning. State exactly which fiscal years form it.
8.2 Run every model and baseline on the same origins and the same eligible product set.
8.3 Also test robustness: (a) HS-8 panel instead of HS-6, (b) deflated values, (c) excluding FY2022-23 and its windows, (d) alternative label parameters from the Step 4 grid, (e) excluding RMG chapters (HS 61 and 62, as an assumption about the garments chapters; verify) to see whether the models only learn the garment story.
8.4 Test the code: unit tests for the parser, for CAGR and YoY functions (use the worked examples above as test cases), for no-leakage (features at t unchanged when future data are removed), and for label eligibility (no label when base below B_min or a flagged partial year is used).

## Step 9. Evaluation

Notation: y_i actual, yhat_i predicted, N test items.

9.1 Regression.
- MAE = (1/N) * sum |y_i - yhat_i|.
- RMSE = sqrt( (1/N) * sum (y_i - yhat_i)^2 ).
- Worked example (hypothetical forward CAGR): actual 0.10, 0.20, -0.05, 0.30; predicted 0.08, 0.25, 0.00, 0.20. Absolute errors: 0.02, 0.05, 0.05, 0.10, sum 0.22, so MAE = 0.055. Squared errors: 0.0004, 0.0025, 0.0025, 0.0100, sum 0.0154, mean 0.00385, so RMSE = 0.0620.
- Report errors for the naive baseline and the relative error (model RMSE divided by naive RMSE). Avoid percentage errors (MAPE) on growth rates because the actual value can be near zero or negative.
9.2 Classification.
- Precision = TP/(TP+FP); Recall = TP/(TP+FN); F1 = 2TP/(2TP+FP+FN).
- Worked example (hypothetical): TP = 8, FP = 4, FN = 2, TN = 86. Precision = 8/12 = 0.667; Recall = 8/10 = 0.800; F1 = 16/22 = 0.727. Accuracy would be 94/100 = 0.94, which hides the imbalance, hence PR-AUC (area under the precision-recall curve) is the main metric, compared with the base rate of positives (a random classifier's PR-AUC equals the positive rate).
- Also report ROC-AUC as secondary, Brier score for calibration.
9.3 Ranking.
- Precision@K = (number of true high-growth products in the top K) / K.
- Worked example: top 5 ranked items have relevance 1, 0, 1, 1, 0, so Precision@5 = 3/5 = 0.60.
- NDCG@K: DCG@K = sum over ranks i = 1..K of rel_i / log2(i + 1); NDCG@K = DCG@K / IDCG@K, where IDCG is the DCG of the ideal order.
- Worked example (binary relevance, K = 5, relevance 1, 0, 1, 1, 0): DCG = 1/log2(2) + 0 + 1/log2(4) + 1/log2(5) + 0 = 1 + 0.5 + 0.4307 = 1.9307. Ideal order 1, 1, 1, 0, 0: IDCG = 1 + 1/log2(3) + 1/log2(4) = 1 + 0.6309 + 0.5 = 2.1309. NDCG@5 = 1.9307/2.1309 = 0.906.
- Spearman rank correlation: rho = 1 - 6 * sum(d_i^2) / (n(n^2 - 1)), where d_i is the rank difference. Worked example: true ranks 1, 2, 3, 4, 5; predicted ranks 2, 1, 3, 5, 4; d = -1, 1, 0, -1, 1; sum of d^2 = 4; rho = 1 - 24/120 = 0.80. (This formula assumes no ties; use scipy.stats.spearmanr, which handles ties.)
- Choose K by policy use (for example 20 and 50) and also report Precision@K as a ratio to the base rate (lift).
9.4 Significance: Diebold-Mariano test [36] for equal squared-error loss between two forecast series: define d_t = e1_t^2 - e2_t^2, DM = mean(d) / sqrt( Var_hat(mean d) ), compared with a normal or t distribution. With few origins the test is approximate; for h greater than 1 use a heteroskedasticity-and-autocorrelation-consistent variance (a small-sample correction exists in the literature but is not in the reviewed papers, so verify before using). Interpret per [36]: it compares forecasts, not models. For classification and ranking, add a paired bootstrap over products (resampling products within the test origin) to get confidence intervals for PR-AUC, Precision@K and NDCG, and a paired comparison of differences.
9.5 Report results per test origin and averaged; report the number of products and positives for each.
9.6 Answering the research questions:
- RQ1: output of Step 4.8.
- RQ2: classification and ranking performance versus naive baselines.
- RQ3: Step 10 category analysis.
- RQ4: model comparison table with confidence intervals and tests.

## Step 10. Ranking and opportunity-list generation, explanation

10.1 At the final origin (the latest complete year), score all eligible products: predicted growth and, for classifiers, calibrated probability. Combine into a ranked list sorted by predicted probability, with columns: HS code, description, chapter, current value, base size, past CAGR, consistency, n_markets, predicted probability, predicted growth, model agreement (number of models that place the product in their top K).
10.2 Stability: report products that appear in the top K across multiple models, thresholds and the HS-6 and HS-8 variants; mark unstable entries.
10.3 Category view (RQ3): aggregate by HS chapter: number of products in the top K, share of the top-K value, past CAGR of the chapter, and the number of newly active products (from Step 3.4).
10.4 Separate lists: (a) established consistent growers, (b) predicted emerging products, (c) newly active products from the entry list (no CAGR, descriptive).
10.5 Explanation (optional): SHAP for the best tree model using TreeSHAP [38][39]: global summary of feature importance and a few local explanations for top products. Follow the three-step workflow of [40] (model comparison, feature importance, inference on Shapley values) in simplified form. Caution: SHAP shows how the model uses features, not causes of growth.
10.6 Sanity review: have a domain expert check the top list for artifacts (one-off shipments, re-exports, classification changes).

## Step 11. Reproducibility, repository layout and pseudo-code

11.1 Repository layout:

```
paper3/
  README.md
  requirements.txt (or environment.yml)
  config/
    config.yaml        (paths, seeds, label parameters, horizons, model ranges)
    months.yaml        (Bangla and English month map)
  data/
    raw/               (read-only copy or link to C:\Resreach\data\raw)
    interim/           (parsed parquet per file)
    processed/         (clean_long.parquet, panel_hs6.parquet, panel_hs8.parquet)
  src/
    inventory.py       parse_filename, build_inventory
    parse.py           layout parsers, long table
    clean.py           de-cumulation, revisions, duplicates, flags
    concordance.py     HS mapping
    panel.py           panel construction and eligibility
    labels.py          cagr, yoy, consistency, label functions
    features.py        feature builders
    models.py          model factories, baselines
    cv.py              expanding-window splitter
    evaluate.py        metrics, DM test, bootstrap
    rank.py            opportunity list
    explain.py         SHAP
  tests/
    test_growth.py     (worked examples above)
    test_leakage.py
    test_parse.py
  notebooks/
    01_inventory.ipynb ... 06_results.ipynb
  results/
    tables/ figures/ runs/
  docs/
    data_dictionary.md  cleaning_log.md
```

11.2 Pseudo-code:

```
config = load("config/config.yaml")
inv    = build_inventory(raw_dir)                  # Step 1
long   = parse_all(inv)                            # Step 1
long   = clean(long, config)                       # Step 2: dedupe, revisions, flags
annual = select_full_year_releases(long)           # July-June only, flag partial years
panel  = build_panel(annual, level="HS6")          # Step 3
panel  = add_flags(panel)                          # is_complete_year, year_observed

results = []
for origin in config.test_origins:                 # expanding window
    train_origins = [o for o in config.origins if o + config.h <= origin]
    X_tr, y_tr = make_dataset(panel, train_origins, config)   # features up to o, label from o to o+h
    X_te, y_te = make_dataset(panel, [origin], config)
    for model in [Naive, Logit, ARIMA_ETS, RF, GBM, XGB, LGBM]:
        model = tune(model, X_tr, y_tr, inner_split="time")
        pred  = model.fit(X_tr, y_tr).predict(X_te)
        results.append(score(pred, y_te, metrics=config.metrics))

table = aggregate(results)                         # Step 9
tests = dm_tests_and_bootstrap(results)
final = score_all_products(best_model, panel, latest_origin)    # Step 10
save(table, tests, final)
```

11.3 Practices: data versioning by file hash (SHA-256 of each raw file stored in the inventory); a single `make_all` script or Makefile; seeds in config; log package versions; keep notebooks light and put logic in src/; archive the final panel and result tables. Share the code under a licence of the author's choice and note that the raw EPB files may have their own terms of use (not verified).

## Step 12. Deliverables and checklist

Deliverables:
- Inventory table, cleaning log and data dictionary.
- Panel files (HS-6, HS-8) and chapter panel.
- Label and sensitivity tables.
- Model comparison tables with confidence intervals; ranking and calibration figures.
- Opportunity lists (consistent growers, emerging products, newly active products) and category summary.
- Code repository with tests and README; the IEEE-style paper (about 6 pages, per the conference template) and figures.

Checklist:
- [ ] Python (or R) environment created and versions recorded.
- [ ] All 230 files inventoried; fiscal year and period verified inside each file.
- [ ] Old .xls layout inspected and parser tested.
- [ ] Meaning of r numbers and parts _01 to _06 resolved and documented.
- [ ] FY2022-23 and FY2025-26 completeness verified; partial years flagged and excluded from CAGR.
- [ ] HS concordance applied; matched value share reported.
- [ ] Duplicates, revisions and negative de-cumulation cases handled and logged.
- [ ] Panel built at HS-6 and HS-8; minimum-history filter documented.
- [ ] Reference label configuration chosen before modelling; sensitivity grid run.
- [ ] Features checked for leakage by test.
- [ ] Baselines run (naive, linear or logistic, ARIMA/ETS, past-CAGR rank).
- [ ] RF, GB, XGBoost, LightGBM tuned on validation origins only.
- [ ] Final test origin untouched until the end.
- [ ] Metrics with confidence intervals; DM-style and bootstrap tests.
- [ ] Robustness runs (HS-8, deflated, excluding gap, excluding RMG chapters).
- [ ] Opportunity list reviewed for artifacts.
- [ ] Google Scholar queries run and the literature review updated.
- [ ] All claims about prior work marked "claimed; verify" where only abstracts were read.
- [ ] Code, config and results archived for replication.
