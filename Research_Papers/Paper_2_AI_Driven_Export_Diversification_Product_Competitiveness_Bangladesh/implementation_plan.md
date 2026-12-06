# Implementation Plan

Paper: AI-Driven Export Diversification and Product Competitiveness Analysis in Bangladesh: A Data-Driven Approach Using HS-8 Trade Statistics

This plan is written so that a person who has not done the work before can follow it in order. Facts about the data are marked **Verified** (checked on the files), **Not verified** (not checked) or **Assumption** (a working choice to confirm). Paper citations refer to the literature review in this folder; most of those papers were read at abstract level only, so the "why" statements below say what the files support and no more.

## Data facts that shape everything (read first)

- **Verified:** C:\Resreach\data\raw holds 230 EPB country-wise export files (xls and xlsx), covering FY2010-11 to FY2026-27. Files are cumulative July-start releases and are split into parts _01 to _06.
- **Verified (one .xlsx only):** sheets `Country Details`, `Country Summary`, `2 Digit`, `4 Digit`, `6 Digit`, `8 Digit`. `Country Details` lists a country row followed by HS 2, 4, 6 and 8-digit rows with a US dollar value. Verified fields: country, HS code, description, value in US dollars.
- **Not verified:** quantity, monthly series, and the older .xls layout.
- **Not in the raw files: world export totals.** Balassa RCA needs the world's exports of product j and the world's total exports. These must come from external data (for example UN Comtrade or ITC TradeMap). Step 1b and Step 4 give the route and a fallback.
- **Python is not installed** on the author's machine (Step 0).
- **Consequence for scope:** the paper needs annual values. Annual values can be taken directly from the full-year release (July to June), so de-cumulation (Step 2) is needed only for in-year or partial-year use.

## Step 0: Environment

1. Install Python 3.11 or 3.12 for Windows (python.org installer, tick "Add python.exe to PATH"; or `winget install Python.Python.3.12`). This needs the user's action; confirm with `python --version`.
2. Create the project folder layout (Step 12) and a virtual environment:
   ```
   cd C:\Resreach\Research_Papers\Paper_2_AI_Driven_Export_Diversification_Product_Competitiveness_Bangladesh
   python -m venv .venv
   .venv\Scripts\activate
   ```
   Note: the deliverable folder must keep exactly three files at hand-in; keep code and data in a separate working repository (for example C:\Resreach\work\paper2) rather than in this folder.
3. Install libraries: `pip install pandas numpy openpyxl xlrd pyarrow scipy scikit-learn statsmodels matplotlib seaborn shap joblib jupyterlab`. Optional: `umap-learn`, `scikit-learn-extra` (not needed for the core design). Pin versions after install: `pip freeze > requirements.txt`.
   - `xlrd` (version 2 or later) reads old `.xls` only. `openpyxl` reads `.xlsx`.
4. Set a global random seed (for example 42) and record library versions in every run log.
5. Keep raw files read-only; never edit them. Write all outputs to `data/interim` and `data/processed`.
6. Note on pip: Home_I_do.md records that pip was blocked on this machine in an earlier session. If so, use a different network, an offline wheel folder, or a portable Python distribution; record the workaround.

## Step 1: Inventory and parsing of the raw EPB files

### 1a. Inventory
1. List all 230 files with path, extension, size.
2. Parse the filename into fiscal year, cutoff period, report id (the `_rNN_` token), part number (`_01` to `_06`). Period names are in Bengali with spelling variants; build a month map (including variant spellings recorded in IMPLEMENTATION_PLAN.md such as the two spellings of February and January) and test it on every filename; list files that do not parse.
3. Exclude the .jpg screenshot (**Verified** that one non-spreadsheet file exists).
4. Build a table: fiscal_year, cutoff_month, report_id, part, file path, format. Check that each (fiscal_year, cutoff_month, report_id) has a complete set of parts. **Assumption:** parts split one release by rows or countries; confirm by opening part 01 and part 02 of one release.
5. Choose the annual release per fiscal year: the file set with cutoff June (July-June). **Assumption:** the latest report id for a period is the most recent revision; confirm by comparing two releases of the same period.
6. Record which fiscal years have only partial coverage (FY2026-27 is partial; **Verified** by file coverage statement in the repository plan).

### 1b. Parsing
1. For `.xlsx`, read the `Country Details` sheet with `openpyxl` (read-only mode) or `pandas.read_excel(sheet_name="Country Details", header=None)`.
2. For `.xls`, first open two or three files by hand to see the sheet names and layout (**Not verified**). If the layout differs, write a second parser. Do not assume.
3. Row logic (**Assumption**, taken from the repository's implementation plan; confirm on real rows): a cell matching `^([A-Z]{2}|\d{2,8}):` is a code. Two letters starts a country block (for example `AE: UNITED ARAB EMIRATES`); digits give the HS level by code length (2, 4, 6, 8). Carry the current country forward.
4. Output a long table with columns: fiscal_year, cutoff_month, country_iso2, country_name, hs_code, hs_level, description, value_usd, source_file, source_row.
5. Parse the `Country Summary` sheet separately for country totals (used for validation).
6. Validation (hard checks, write results to a log):
   - For each country and release, the sum of HS-2 values equals the country total in Country Summary (tolerance for rounding).
   - For each HS-2 row, the sum of its HS-4 children equals the parent; likewise 4 to 6 and 6 to 8. Record the percentage of parents where children do not sum.
   - Row counts per file and per level.
7. Save as `data/interim/epb_long_raw.parquet`.

### 1c. External world data (needed for RCA)
1. Decide the reference source: UN Comtrade (world exports by HS product) or ITC TradeMap. Check the access rules and any registration or download limits before planning the download (**Not verified** here).
2. Needed: for each year t and each HS-6 product j, world exports X_wj(t), and world total exports X_w(t). Also optionally Bangladesh's own reported exports from the same source for a consistency check against EPB.
3. Alignment issues to document: EPB fiscal year is July to June; Comtrade is mostly calendar year. Choose and state a rule (for example FY t is matched to calendar year ending in t, or the later calendar year), and test sensitivity.
4. HS revision: world data are reported under a specific HS edition (for example HS2012, HS2017, HS2022). Use the same edition mapping as Step 2 so that codes match.
5. If external data cannot be obtained, use the fallback in Step 4 and label it as such throughout the paper.

## Step 2: Cleaning

1. **De-cumulation (only if a sub-annual series is used).** Within a fiscal year, value for a period = cumulative(this cutoff) minus cumulative(previous cutoff). Flag negative values (revisions) and keep a log. For the main annual analysis skip this and use the July-June release.
2. **Revisions and duplicates.** If two releases exist for the same period, keep the latest by report id and document. Remove exact duplicate rows across parts (same fiscal_year, cutoff, country, hs_code). Count and log removals.
3. **Month names.** Normalise Bengali and English names to a month index (July = 1 for fiscal order).
4. **Missing vs zero.** A product-country pair that does not appear is "no recorded export" and is treated as zero for share and RCA calculations, but it is stored as missing in the raw table. A recorded 0 is kept as 0. Do not impute.
5. **Country harmonisation.** Map country names and ISO codes to a stable key; flag renamed countries and unmatched codes.
6. **HS concordance.** HS editions change (for example 2012, 2017, 2022). Options: (a) restrict clustering and ML to HS-6 codes that are stable across the study window using an official concordance table; (b) aggregate to HS-4 for long-run trends. HS-8 is a national tariff line and its definitions can change at national level; compute descriptive HS-8 results per year, and for panel models require a code to be present and have the same description key in the analysis window. Record the share of export value covered after filtering (do not drop silently).
7. **Units and price level.** Values are in US dollars. Decide whether to deflate (for example a US price index) as a sensitivity analysis; main analysis in nominal US dollars with shares (which are less sensitive to inflation).
8. **Outliers.** Examine very large year-to-year jumps in a product (for example 100-fold). Distinguish genuine shocks (the COVID period, the July-August 2024 disruption mentioned in the repository plan) from errors (reclassification, parsing). Keep flagged values; run results with and without extreme values.
9. Save `data/interim/epb_long_clean.parquet` and a cleaning report (counts of each fix).

## Step 3: Data organising

1. **Product by year panel.** Sum over countries to get `value[product, year]` for HS-8, HS-6, HS-4, HS-2. Check the HS-2 total equals the national total.
2. **Country-product matrix (optional, destination features).** For each year, build `value[country, product]` as a sparse matrix. Used for market-spread features (number of destinations, share of top markets).
3. **HS-8 vs HS-6 aggregation.** Descriptive work and HHI at all levels. Clustering: run on HS-6 as the main level and on HS-8 as a robustness analysis (HS-8 is sparser and noisier). RCA only at HS-6 (world data are HS-6).
4. **Minimum-history filters.** Define a product as "analysable" if it has non-zero exports in at least m of the T years (for example m = 5; choose by looking at the distribution, and report the count and value share retained). Keep the unfiltered panel for the concentration indices.
5. **Time split.** For the supervised model use time-based splitting only: features from years up to t, target at t+h. Example: train on forecast origins up to t0, validate on the next origin, and test on the latest available origin(s). Never split rows randomly (Bergmeir and Benitez 2012 support blocked validation for time series, abstract-level).
6. Save `data/processed/panel_hs8.parquet`, `panel_hs6.parquet`, `panel_hs4.parquet`, `panel_hs2.parquet`, and a data dictionary.

## Step 4: Feature engineering

Notation: x_pt = export value of product p in year t; X_t = total exports in year t.

1. **Share:** s_pt = x_pt / X_t. Also share within its HS-2 chapter.
2. **Growth:** year-on-year growth g_pt = x_pt / x_p,t-1 - 1; CAGR over a window (Step 6); log growth ln(x_pt) - ln(x_p,t-1) for stability. Treat zero starts separately (new product indicator).
3. **Volatility:** standard deviation of log growth over a rolling window, coefficient of variation of value.
4. **Persistence:** number of years active; years since first appearance (spells).
5. **Market spread:** number of destination countries for product p; share of the top-1 and top-3 destinations; HHI over destinations for the product (separate paper covers destination concentration in detail; here it is a feature).
6. **Competitiveness index:**
   - **Primary (needs external data):** Balassa RCA_pt = (x_pt / X_t) / (W_pt / W_t), where W_pt is world exports of the product and W_t world total exports at HS-6. Binary indicator RCA >= 1.
   - **Fallback A (no external data): relative specialisation within Bangladesh data.** Compare the product's share with a benchmark computed from the Bangladesh data itself, such as its own median share in a base window (own-history specialisation index) or its share in exports to a group of reference destinations. State clearly that this measures specialisation, not Balassa advantage.
   - **Fallback B (partner-aggregate, if obtainable):** the aggregate import demand or a group of partner economies' imports of product j, used as W in place of world exports (a "partner-demand RCA"). This needs partner-side data and is not in the raw files.
   - **Fallback C: relative growth index** = growth of product p divided by growth of total exports (shows momentum, not advantage).
7. **Concentration measures per year and level:** HHI, normalised HHI, top-k shares, entropy (Step 6).
8. **Scaling-related transforms:** log1p(value) for skewed values; standardise features for clustering (Step 8).
9. **Lagged features for the supervised model:** values of s, g, volatility, RCA indicator at t, t-1, t-2.
10. Keep a features table with one row per (product, origin year) and a documented list of columns.

## Step 5: Exploratory data analysis

1. Total exports over time; top 20 HS-2 chapters by share per year; stacked area chart.
2. Rank-size (Pareto) and cumulative share plots of HS-8 products; Lorenz curve.
3. Number of active HS-8 and HS-6 products per year (extensive margin; link to Hummels and Klenow 2005 and Cadot et al. 2011).
4. Distribution of values (histogram on log scale), growth, volatility; missingness by product.
5. Correlation matrix of features (seaborn heatmap); pairwise plots for a small sample.
6. Destination view: top partners by year (context for market-spread features).
7. Mark known events (COVID-19 period, LDC graduation date) on time plots.
8. Save all figures at publication resolution to `reports/figures`.

## Step 6: Index computation (formulas and worked examples)

### 6.1 Share
s_i = x_i / sum_k x_k.

### 6.2 Herfindahl-Hirschman Index
- HHI = sum_{i=1..N} s_i^2, ranging from 1/N to 1.
- Normalised HHI = (HHI - 1/N) / (1 - 1/N), ranging from 0 to 1.
- Compute separately for HS-2, HS-4, HS-6 and HS-8 each year. Because N differs by level, use the normalised form for comparisons, and also report N.

**Worked example.** Three products with shares 0.5, 0.3, 0.2. HHI = 0.25 + 0.09 + 0.04 = 0.38. With N = 3, 1/N = 0.3333. Normalised HHI = (0.38 - 0.3333) / (1 - 0.3333) = 0.0467 / 0.6667 = 0.07. The unnormalised value looks high and the normalised value looks low because the maximum possible concentration with N = 3 is still 1 and the minimum is 0.333.

### 6.3 Balassa RCA
RCA_ij = (x_ij / X_i) / (x_wj / X_w), where x_ij is country i's exports of product j, X_i the country's total exports, x_wj world exports of j, and X_w world total exports.

**Worked example.** Using arbitrary units: country exports of j = 20 out of a total 100; world exports of j = 50 out of a total 1000. Country share = 0.20, world share = 0.05, RCA = 4.0 (above 1, so advantage). A second product: country 2 of 100 (0.02), world 40 of 1000 (0.04), RCA = 0.5.
Known limits (stated in the Balassa entry of the literature review): asymmetric scale, sensitivity to aggregation. Report both RCA >= 1 and a robustness threshold (for example RCA >= 0.5 and >= 2, as Mealy et al. 2019 tested thresholds 0.5, 1 and 2).

### 6.4 Growth
- Year-on-year growth g_t = x_t / x_(t-1) - 1.
- CAGR = (x_end / x_start)^(1 / n) - 1, where n is the number of years between start and end.
**Worked example.** x_start = 100, x_end = 144, n = 2: CAGR = (1.44)^(0.5) - 1 = 1.2 - 1 = 0.20, that is 20 percent a year.

### 6.5 Entropy and top-k share (supplementary)
- Shannon entropy H = - sum s_i ln s_i; exp(H) is the "effective number of products".
- Top-k share = sum of the k largest shares (k = 1, 5, 10, 20).

### 6.6 Optional: Theil and Gini
- Theil T = (1/N) sum (x_i / mu) ln(x_i / mu), with mu the mean value.
- Gini G = sum_i sum_j |x_i - x_j| / (2 N^2 mu).
**Worked example (values 50, 30, 20, mu = 33.33):** Theil: ratios 1.5, 0.9, 0.6; terms 1.5 ln1.5 = 0.6082, 0.9 ln0.9 = -0.0948, 0.6 ln0.6 = -0.3065; sum = 0.2069; T = 0.2069 / 3 = 0.069. Gini: absolute differences |50-30| = 20, |50-20| = 30, |30-20| = 10 sum to 60; counting each pair twice gives 120; G = 120 / (2 * 9 * 33.33) = 0.20.
Cadot et al. (2011) use a Theil index decomposed into between-product and within-product parts; an optional decomposition can mirror this (between HS-6 groups, within groups), if time allows.

### 6.7 Coding the indices
Write each index as a tested function with small unit tests that reproduce the worked examples above (HHI 0.38 and 0.07, RCA 4.0 and 0.5, CAGR 0.20, Theil 0.069, Gini 0.20).

## Step 7: Model selection (what and why, what else was considered)

Reviewed-paper support is limited to what each paper_info.md states; many were read at abstract level only.

| Method | Role | Why chosen | Why not the alternatives |
|---|---|---|---|
| K-Means | Main clustering | Simple, scalable, easy to explain; K-Means appears in a reviewed trade-ML paper (Batarseh et al. 2019, to cluster countries; results not clearly validated); spectral clustering is the formal reading of ECI and PCI (Mealy et al. 2019; Bottai et al. 2024) so clustering a country-product matrix is consistent with the literature | Assumes roughly spherical clusters and needs k; sensitive to scaling and outliers, hence the checks in Step 8 |
| Hierarchical (Ward, average) | Second clustering, dendrogram | Shows nested structure without fixing k first; Ward links with K-Means objective; average linkage is more robust to shape | Cost grows quadratically with products; use on a filtered or HS-6 set, or on cluster centroids |
| PCA | Dimension reduction, biplot, input to clustering | Brummitt et al. (2018, preprint) used PCA on 59 product categories (first component 57.2 percent of variance) to compress export baskets; helps interpretation and reduces collinearity | Linear only; components can be hard to name; not a substitute for clustering |
| Random Forest | Supervised opportunity ranking | Tree-based models gave best product-activation prediction in Albora et al. (2023), Tacchella et al. (2021), Albora and Zaccaria (2022) and Fessina et al. (2024) (abstract or partial reading); handles non-linearity and mixed features; gives importances and works with SHAP (Lundberg et al. 2020); Breiman (2001) provides out-of-bag error | May be outperformed by boosted trees (Tacchella et al. 2021 report XGBoost above other methods in their setting; they note a loss of interpretability); importance can be biased, so use permutation importance and SHAP |
| XGBoost or gradient boosting (optional) | Sensitivity benchmark | Same literature as above | Not in the required method list; adds tuning burden |
| DBSCAN | Not main | Damstrup et al. (2023) used DBSCAN after embeddings; no need to fix k | Density parameters are hard to set on mixed-scale, skewed trade features; the same paper states embeddings alone are not very useful and clusters need expert validation |
| Gaussian Mixture (optional) | Soft clustering | Bottai et al. (2024) use a Gaussian mixture on spectral components to get co-cluster probabilities | Needs more data per cluster; covariance estimation is unstable for small groups |
| UMAP or t-SNE (optional) | Visualisation only | Tacchella et al. used t-SNE/VAE in a Continuous Projection Space | Not evaluated as clustering; not stable for inference |
| Product-space proximity and density | Optional relatedness feature | Hidalgo et al. (2007) and Hausmann and Klinger (2006) provide the theory; Mishra et al. (2021) use a density score to rank products | Needs a country-product matrix from many countries (world data), which the raw files do not contain |
| Matrix completion | Optional alternative | Gnecco et al. (2022) reconstruct the RCA matrix (reported global AUC 0.81 in the notes) | Also needs a multi-country RCA matrix |
| KNN or SVD recommender | Optional benchmark | Che et al. (2020) use these for export recommendations on SITC data | Also multi-country; reported hit rate for China was 17 percent (file notes), so the benchmark is not strong |

Decision: core methods are K-Means, Hierarchical Clustering, PCA and Random Forest, as required. Everything marked optional is only added if time allows and data exist.

## Step 8: Training and fitting process

### 8.1 Clustering
1. **Feature set** (per product, computed over a window, for example the last 5 years): log of mean value, share, CAGR, volatility, number of active years, number of destinations, top-market share, and RCA or specialisation index (if available).
2. **Transform and scale:** apply log1p to skewed positive variables, winsorise at the 1st and 99th percentile (document), then standardise (StandardScaler). Test RobustScaler as a sensitivity check.
3. **PCA first (optional):** keep components for about 80 to 90 percent of variance; cluster on components or on original standardised features and compare.
4. **Choosing k for K-Means:** run k = 2 to 12. Use all of: elbow (inertia), silhouette score (higher better), Davies-Bouldin (lower better), Calinski-Harabasz, and the gap statistic (compare inertia with a reference from uniform random data; implement with a short loop). Pick k where criteria broadly agree and clusters are interpretable; do not pick on one index alone. Accept that the evidence for clear clusters may be weak (Mealy et al. note clusters may not be well separated).
5. **Stability across seeds:** run K-Means with n_init large and many seeds (for example 50); compare label sets with the adjusted Rand index; report the median ARI. Also bootstrap products (resample 80 percent) and compare.
6. **Hierarchical:** compute the linkage matrix with Ward (Euclidean) and average linkage; plot the dendrogram; cut at the height or k suggested above; compute the cophenetic correlation; compare with K-Means by ARI.
7. **Profile each cluster:** median values of each feature, top HS-2 chapters, top products by value, and sample descriptions.

### 8.2 Random Forest
1. **Unit of prediction:** product p at origin year t (HS-6 main; HS-8 as robustness).
2. **Target definition (choose one primary, others as sensitivity).**
   - T1 (activation, closest to the literature): y = 1 if RCA_p,t+h >= 1 and RCA_p,t < 1, with h = 3 years. Requires world data (Step 1c). Use the fallback specialisation index if not available and label accordingly.
   - T2 (growth class): y = 1 if the CAGR from t to t+h is in the top quartile among products active at t (tertile or other cut is an assumption to justify).
   - T3 (persistence): y = 1 if RCA_p,t+h >= 1 among products with RCA_p,t >= 1 (retention).
3. **Features:** Step 4 items at t, t-1, t-2 (lags), cluster label from Step 8.1 computed using data only up to t, share of chapter, destination spread.
4. **Split:** time-based expanding window. Example with origin years t1 < t2 < ... : train on origins up to t_k, tune on t_(k+1), test on the final origin(s). For tuning use TimeSeriesSplit style folds over origins (not random folds). All scalers and cluster fits are fit on training data only.
5. **Class imbalance:** use `class_weight="balanced_subsample"`; report prevalence of positives in each split; optionally threshold tuning on the validation set. Do not rely on accuracy (Albora and Zaccaria 2022 report about 0.4 percent positives in their setup, so accuracy and ROC-AUC mislead).
6. **Hyperparameters (RandomizedSearchCV on the validation folds):** n_estimators (200 to 1000), max_depth (3 to 15 or None), min_samples_leaf (1 to 20), max_features ("sqrt", 0.3, 0.5). Albora and Zaccaria tuned depth and report usually below 10; use as an informal reference only.
7. **Stability:** repeat with 20 seeds; report mean and spread of metrics.
8. **Importance:** impurity importance, permutation importance on the validation set, and TreeSHAP (Lundberg et al. 2020) summary and dependence plots; note that correlated features share importance.

## Step 9: Testing and validation

1. **Cluster validity:** internal indices (silhouette, Davies-Bouldin, Calinski-Harabasz); stability (ARI across seeds and bootstraps); external sanity check against HS chapter labels using adjusted mutual information (clusters are not expected to equal chapters; this is a reference only).
2. **Temporal hold-out for Random Forest:** a final test origin never used in tuning. Report metrics per origin if several are available.
3. **Baselines (must be reported):**
   - Persistence: predict y = 1 for products with RCA >= 1 now (for T3) or the highest current growth (for T2).
   - Share-rank baseline: rank by current share.
   - Autocorrelation or previous-growth baseline (Albora et al. 2023 report that tree models beat an autocorrelation baseline in their setting, abstract-level).
   - Logistic regression as a simple learned baseline.
   - Optional: relatedness baseline if world data exist.
4. **Statistical comparison:** bootstrap confidence intervals for AUC-PR and precision@k over products; paired comparison between RF and baselines.
5. **Leakage checks:** assert that no feature uses information after the origin year; recompute clusters and thresholds inside each training window.
6. **Sensitivity:** repeat with HS-6 vs HS-8, with and without outliers, with RCA thresholds 0.5, 1, 2, and with alternative horizons h = 1, 2, 3.
7. **Domain check:** compare top-ranked products with sectors named in the literature (for example light engineering in Rasel and Acharjee 2025; pharmaceuticals, leather, jute, fish in Rahman 2026). This is a plausibility check, not validation.

## Step 10: Evaluation metrics (formulas)

**Clustering**
- Silhouette for point i: s(i) = (b(i) - a(i)) / max(a(i), b(i)), where a(i) is the mean distance to points in its own cluster and b(i) the smallest mean distance to another cluster. Example: a = 2, b = 5 gives s = 3/5 = 0.6.
- Davies-Bouldin: DB = (1/k) sum_i max_(j != i) (S_i + S_j) / M_ij, with S the average within-cluster scatter and M the distance between centroids. Lower is better.
- Calinski-Harabasz: ratio of between-cluster to within-cluster dispersion, scaled by degrees of freedom. Higher is better.
- Adjusted Rand index (ARI): agreement between two labelings corrected for chance (1 is identical; about 0 is random).

**Classification (Random Forest)**
- Precision = TP / (TP + FP); Recall = TP / (TP + FN); F1 = 2 * P * R / (P + R).
- Accuracy = (TP + TN) / (TP + TN + FP + FN) (report but do not rely on it with imbalance).
- ROC-AUC (area under the ROC curve) and AUC-PR (area under the precision-recall curve; better under imbalance).
- Balanced accuracy = (TPR + TNR) / 2.
- Brier score for probability quality: mean of (p - y)^2.
- **Precision@k for opportunity ranking:** precision@k = (number of true positives among the top k ranked products) / k. Example: if 7 of the top 20 are true positives, precision@20 = 0.35. Compare with the baseline prevalence (random precision equals prevalence) and with baselines above. Tacchella et al. (2021) report precision@1000, best F1 and mAP@10 for their ranking evaluations.
- Optional: mean average precision at k and lift = precision@k / prevalence.

**Regression-type checks (if a growth value is predicted):** MAE, RMSE, and rank correlation (Spearman).

## Step 11: Interpretation and diversification-opportunity scoring

1. **Cluster interpretation:** name clusters from their profile (for example "high-value stable", "growing niche", "sparse volatile"), but only after reading the profile; do not impose names in advance.
2. **Opportunity score (transparent, rule-based, not a model):** for each analysable product compute components scaled to [0, 1] by percentile rank:
   - Competitiveness: current RCA or specialisation index.
   - Momentum: recent CAGR.
   - Stability: inverse volatility.
   - Market spread: number of destinations (and low top-market share).
   - Model probability: RF predicted probability for the chosen target.
   - Room to grow: low current share (so that large incumbent products do not dominate).
   Score = weighted sum with equal weights as the default; run a sensitivity analysis with random weights (for example 1000 draws) and report how stable the top-20 list is.
3. **Interpretation guardrails:** the ranking indicates data-based candidates, not policy recommendations; state that world demand, tariffs, capacity and LDC graduation effects are not modelled.
4. **Answer the research questions** in order: RQ1 contribution (shares, top-k); RQ2 diversification (HHI trend by level, effective number of products); RQ3 competitiveness (RCA list); RQ4 clusters; RQ5 opportunity ranking.
5. **Explainability:** SHAP summary and dependence plots for the RF; for the cluster story, feature profiles and PCA loadings.

## Step 12: Reproducibility, repository layout, pseudo-code

### Suggested repository layout (separate from the 3-file deliverable folder)
```
paper2/
  data/raw/            (link or copy of EPB files; read-only)
  data/external/       (world export data, with source and download date)
  data/interim/
  data/processed/
  src/
    inventory.py       (Step 1a)
    parse_epb.py       (Step 1b)
    clean.py           (Step 2)
    panel.py           (Step 3)
    features.py        (Step 4)
    indices.py         (Step 6, with tests)
    cluster.py         (Step 8.1)
    model_rf.py        (Step 8.2)
    evaluate.py        (Steps 9 and 10)
    score.py           (Step 11)
  tests/test_indices.py
  notebooks/           (EDA only)
  reports/figures, reports/tables
  requirements.txt
  README.md            (how to run, data sources, versions)
  run_all.py           (or Makefile)
```

### Reproducibility rules
- Fixed random seeds; record library versions; run log with timestamp.
- All steps as scripts that read from and write to files; no manual edits in spreadsheets.
- Data dictionary and a table of cleaning decisions with counts.
- Store the date and URL of the external world data download.
- Do not commit raw data if too large (the repository plan notes about 421 MB); store processed parquet and a download script.

### Pseudo-code
```
# indices.py
def hhi(values):
    s = values / values.sum()
    return (s**2).sum()

def hhi_norm(values):
    n = len(values)
    return (hhi(values) - 1/n) / (1 - 1/n)

def rca(x_ij, X_i, x_wj, X_w):
    return (x_ij / X_i) / (x_wj / X_w)

def cagr(x_start, x_end, n_years):
    return (x_end / x_start) ** (1 / n_years) - 1

# cluster.py
X = scale(log1p(features))
for k in range(2, 13):
    labels = KMeans(k, n_init=50, random_state=seed).fit_predict(X)
    record(k, inertia, silhouette(X, labels), davies_bouldin(X, labels))
choose k; check ARI across seeds
Z = linkage(X, method="ward"); labels_h = fcluster(Z, k, "maxclust")

# model_rf.py
for origin in origins:                # time-based
    train = rows with origin year <= origin
    valid = rows with origin year == next origin
    fit scaler/clusters on train only
    rf = RandomForestClassifier(class_weight="balanced_subsample", random_state=seed)
    tune on validation (AUC-PR)
test on last origin; compute AUC-PR, F1, precision@k; compare with baselines
shap.TreeExplainer(rf).shap_values(X_test)
```

## Step 13: Deliverables and checklist

Deliverables
- Cleaned HS-8 panel and data dictionary.
- Tables: concentration (HHI by level and year), top products and chapters, RCA list, cluster profiles, validity indices, RF metrics with baselines, opportunity ranking.
- Figures listed in the research plan.
- Code repository and README.
- Manuscript in IEEE format (Track 2).
- Final literature review (docx), research plan and this implementation plan.

Checklist
- [ ] Python and libraries installed; versions recorded
- [ ] 230 files inventoried; every file parsed or logged as failed
- [ ] Older .xls layout inspected and handled
- [ ] Parent-child sums validated at each HS level; country totals reconciled
- [ ] Annual release chosen per fiscal year; partial year handled
- [ ] Duplicates and revisions handled and logged
- [ ] HS concordance decision documented; coverage reported
- [ ] World export data obtained or fallback chosen and labelled
- [ ] FY versus calendar-year alignment rule stated
- [ ] Index functions unit-tested against worked examples
- [ ] HHI, RCA, growth computed and plotted
- [ ] k chosen with several criteria; stability reported
- [ ] RF target defined; time-based split; baselines run
- [ ] Imbalance-aware metrics reported
- [ ] SHAP and permutation importance generated
- [ ] Opportunity score with sensitivity analysis
- [ ] Threats to validity written honestly (including any negative result)
- [ ] Citations checked against paper files; quartiles stated as claimed, verify
