# Implementation plan: Silva, Wilhelm, Amancio (2024) - ML and economic forecasting: the role of international trade networks

**Access basis: ABSTRACT/SUMMARY-ONLY.** Known: network-topology features from HS-section bilateral trade (~200 countries) added to supervised regressors for GDP growth; nonlinear models (random forest, boosting) beat linear ones. Unknown [FT]: which network measures, years, horizon, models, tuning, metrics, feature importance results.

## 1. Goal
Reverse the direction: use trade-network topology features of Bangladesh's partners (and of Bangladesh) as predictors of EPB export values, and test via ablation whether they improve forecasts beyond lags and macro variables.

## 2. Data required and mapping
- Target: EPB country-wise export values (annual FY first; monthly with annual network features forward-filled), per country and HS section/chapter.
- Network features (external): annual global bilateral HS-section trade (Comtrade/BACI, 2010-2024) -> yearly graphs.
- Mapping: node = country; weighted directed edge = exports in HS section; one network per year (and optionally per section).

## 3. Preprocessing specific to this method
1. Build yearly weighted directed graphs (log or share-normalised weights; thresholding of small edges).
2. Compute per-country features: in/out-strength, degree, PageRank, eigenvector/HITS centrality, betweenness (sparse approx), clustering, Bangladesh-specific features (share of partner imports sourced from Bangladesh, partner's competitor centrality), partner concentration (HHI).
3. Lag all network features by one year (available at forecast time) - avoid leakage.
4. Merge with EPB panel by (country, FY); standardise; handle missing countries.

## 4. Method steps
1. Baselines: persistence, ARIMA/ETS on country series, linear (ridge/lasso) with lags + macro features (GDP growth, partner GDP).
2. Models: Random Forest, Gradient Boosting (LightGBM/XGBoost) with and without network features; global panel model with country embedding or categorical.
3. Target: next-FY log growth or log export value to each partner.
4. Ablation: lags only vs lags + macro vs lags + macro + network; permutation importance/SHAP on network features.
5. Hyperparameters: n_estimators, max_depth, learning rate, min_child_weight, feature subsample, graph edge threshold, centrality set.
6. Optional: section-level networks to produce HS-section specific partner features.

## 5. Training/validation design
- Panel with time-based expanding window by FY (train to t, predict t+1); last 2-3 FYs as test; no random k-fold.
- Metrics: RMSE, MAE, MASE, WAPE on country-level; Diebold-Mariano; ablation deltas with bootstrap CI.

## 6. Libraries
networkx / igraph / graph-tool (centralities), pandas, numpy, scikit-learn, lightgbm/xgboost, shap, statsmodels.

## 7. Risks and limitations
- Paper's target is GDP growth; transfer to bilateral export forecasting is our hypothesis, not evidence.
- Annual network features give ~15 time points; effects confounded with partner GDP.
- External global data needed; HS section aggregation loses product detail.
- Many partner countries with sparse data and weak signals.

## 8. Effort and deliverables
- ~8-10 days: global network data and features (4), panel merge and baselines (2), ML with ablation (2), interpretation and write-up (2).
- Deliverables: yearly network-feature table, ablation results, SHAP/importance figures.

## 9. Confirm in the full text
- Exact network metrics used, graph construction and weights, section vs product level.
- Dataset period, forecasting horizon, models, tuning, validation scheme.
- Which features mattered most; magnitude of gains.
- Preprint arXiv:2404.08712 may offer full detail (check accessibility).
