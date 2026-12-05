# Implementation plan: Trade-flow prediction with bilateral trade provisions (Pan et al., 2024) on EPB exports

**Access basis: ABSTRACT ONLY; venue unconfirmed (arXiv preprint).** Known: two-stage approach, SHAP-based variable selection over PTA provisions, then factorization machines for pairwise provision interactions; gravity model as reference. Dataset, provision database, metrics and hyperparameters are not stated and are marked [CONFIRM].

## 1. Goal
Build an explainable ML-gravity hybrid for Bangladesh's destination-level exports: use SHAP to select drivers (agreement provisions, GDP, distance, tariffs, LDC/EBA/GSP status), then a factorization-style model for interactions (country x product x agreement features). Support LDC-graduation (2026) preference-loss scenarios.

## 2. Data required and EPB mapping
- Target: annual (fiscal-year) and, secondarily, monthly `value_usd` for `country_iso2 x HS2/HS4`. Annual aggregation suits gravity-type models best.
- Needs external data not in EPB: partner GDP/population (World Bank), bilateral distance (CEPII), agreement indicators for Bangladesh partners (EU EBA, GSP, SAFTA, APTA, UK DCTS, etc.), and PTA provision-level data (e.g. DESTA/TAPED style databases; the paper's source is [CONFIRM]). Bangladesh has few PTAs, so provision-level variation is limited.
- Join keys: `country_iso2` (EPB country code) to ISO3 for external sources; `fiscal_year` to calendar-year conventions.

## 3. Preprocessing specific to this method
1. Aggregate de-cumulated monthly values to fiscal-year totals (use complete FYs only, FY2010-11 to FY2024-25).
2. Build panel: row = (country, HS2 or total, FY). Target log1p(value) for ML; raw value for PPML.
3. Construct features: log GDP partner, log distance, contiguity-type dummies, language, tariff preference margin, agreement dummies, LDC/EBA flags, lagged exports, year effects.
4. Handle zeros: keep zero flows (PPML-compatible); an optional two-part (hurdle) variant.
5. Standardise numeric features on train years only; one-hot or embed country and HS2 ids.

## 4. Method implementation steps
1. Gravity baselines: PPML with exporter-fixed (constant) / importer and year fixed effects; OLS log-gravity for reference.
2. Stage 1: fit tree-based model (XGBoost/LightGBM/random forest) on all candidate features; compute SHAP values; rank and keep top-k features by mean |SHAP| (k chosen on validation).
3. Stage 2: factorization machine (order 2, latent dim k=4-16, L2 regularisation) on selected sparse/dense features to capture pairwise interactions; tune by validation.
4. Alternatives: FM vs GBM-with-interactions vs MLP; deepFM optional.
5. Scenario module: set preference-related features (EBA to GSP/MFN) to post-2026 values and compare predicted flows by country/HS2.
6. Interpretation: SHAP summary and dependence plots, FM interaction weights for country x agreement.
7. Combine with a time-series model (e.g. ETS/LightGBM on lags) as a stacked comparison.

## 5. Validation design
- Time-based: train FY2010-11..FY2020-21, validate FY2021-22, test FY2022-23..latest; also leave-one-year-ahead rolling origin.
- Metrics: RMSE/MAE on log scale, WAPE and sMAPE on US$, rank correlation of country shares; compare to PPML gravity and naive (last year).
- Robustness: drop COVID year; evaluate by RMG vs non-RMG.

## 6. Libraries/tools
Python, scikit-learn, XGBoost/LightGBM, `shap`, `xlearn`/`pytorch-fm`/`fastFM`, statsmodels or `pyfixest` (PPML), pandas; external datasets via World Bank API/CEPII.

## 7. Risks and limitations
- Few years (~15) and ~150 partners: small sample; provision-level variation is minimal because Bangladesh has few reciprocal PTAs (benefits are unilateral).
- External data merging and HS-version changes; SHAP under multicollinearity can be unstable.
- Causal claims on LDC graduation are not supported; scenarios are conditional projections.
- Abstract gives no evidence the method works for unilateral preferences.

## 8. Effort estimate and deliverables
~10-14 days: external data collection 4, panel building 2, gravity/GBM/SHAP 3, FM + scenarios 3, write-up 1-2.
Deliverables: feature panel, gravity vs ML result table, SHAP figures, scenario tables for LDC graduation.

## 9. Confirm in the full text
- Provision database and trade dataset used; level of aggregation (HS, year); sample size.
- Exact SHAP selection rule and FM configuration; evaluation metrics and baselines.
- Whether the venue/acceptance is confirmed.
- Treatment of zero flows and fixed effects; handling of time dimension (static vs panel).
