# Implementation plan: Apfel et al. (2025), Out-of-sample gravity predictions and trade policy counterfactuals (arXiv:2509.11271)

**Basis: ABSTRACT ONLY; preprint, not peer reviewed.** Known: framework to evaluate out-of-sample predictions from gravity and ML; three-way gravity (fixed effects) hard to beat for policy counterfactuals; ML can be preferable for individual flows; ML names from a search snippet (random forests, neural networks, gradient boosting); data possibly UN Comtrade (snippet). Protocol details, splits and metrics unseen; flagged [FULL-TEXT].

## 1. Goal of using this item in our study
- Provide the out-of-sample evaluation protocol for comparing gravity-type models with ML on Bangladesh export flows.
- Use three-way fixed-effects gravity (PPML) as the structural benchmark.
- Support the split in goals: ML for flow-level prediction, gravity for counterfactuals such as LDC graduation.

## 2. Data required & mapping to EPB fields
- EPB provides only Bangladesh as exporter, so a bilateral panel with destination j, HS product k and year t (and optionally month): value in USD from EPB.
- Three-way FE (exporter-time, importer-time, pair) is degenerate with a single exporter; need adaptation: importer-time and product (or importer-product) fixed effects, plus a pair dimension replaced by country x HS. Whether the paper's specification can be adapted is unknown [FULL-TEXT].
- Gravity covariates (external): partner GDP, population, distance (CEPII), contiguity not relevant, FTA/preference indicators, tariffs, BDT/USD. Benchmarking against other exporters would require UN Comtrade data (external, licence/access to confirm).

## 3. Preprocessing specific to the method
- Annual (fiscal-year) panels: PPML handles zeros, so keep zeros without log transform; define the zero-vs-missing rule explicitly.
- Merge covariates by ISO code, harmonise country names (EPB codes such as "AE:" to ISO).
- HS level: start at HS2, extend to HS4; ensure consistent HS version via concordance.
- Features for ML: same covariates plus lagged exports, importer and product ids (embeddings or target encoding computed in-training only).

## 4. Implementation steps
1. Read paper [FULL-TEXT]; extract the out-of-sample evaluation framework, data splits, metrics, definitions of counterfactual prediction bias.
2. Build the annual country x HS panel with covariates and a data dictionary.
3. Fit PPML gravity with adapted fixed effects (importer-year, HS-year, importer-HS) on training years.
4. Fit ML: random forest, gradient boosting, neural network on the same features.
5. Evaluate out-of-sample under the paper's protocol, adapted: temporal holdout (last 2-3 FYs) and possibly leave-destination-out or leave-product-out blocks for generalisation.
6. Counterfactual exercise: simulate LDC-graduation tariff change on selected destinations in gravity model; compare with ML-implied response, as in the paper's logic, being explicit that the ML counterfactual is exploratory.
7. Report which approach predicts flows better and which yields stable counterfactuals.

## 5. Validation design
- Temporal holdout (train to FY t, predict t+1..t+3) plus blocked cross-validation by destination.
- Metrics: RMSE and MAE on levels and on log(1+x), Poisson deviance, correlation of predicted vs actual, aggregate bias at importer level (important for counterfactuals) [exact metrics from paper to confirm].
- Compare against naive lagged-value prediction as a time-series baseline.
- Robust standard errors clustered by importer and product.

## 6. Libraries/tools
Python: pyfixest or statsmodels GLM Poisson with dummies; scikit-learn, lightgbm, PyTorch. R alternative: fixest (fepois), ppmlhdfe in Stata (not available). CEPII gravity dataset (verify licence).

## 7. Risks & data limitations
- One exporter: standard three-way gravity identification does not apply directly; adaptation may alter the comparison.
- Preference/tariff data at HS level is hard to source.
- The paper focuses on cross-sectional/policy counterfactuals rather than time-series horizon forecasts (inferred).
- Preprint status; results may change between versions (v3 noted in paper_info).
- Short annual panel (about 15 years).

## 8. Effort estimate & deliverables
- Reading: 1.5 days. Panel and covariates: 4 days. PPML gravity: 2 days. ML models: 2.5 days. Out-of-sample evaluation and counterfactuals: 3 days. Text: 1 day. Total about 14 days.
- Deliverables: bilateral-product annual panel, gravity and ML results, evaluation tables, counterfactual note, methods text.

## 9. What to confirm in the full text
- Precise prediction-evaluation framework and metrics.
- Datasets and sample split; whether temporal forecasting is evaluated.
- Fixed-effect structure and handling of zero flows.
- ML hyperparameters and feature sets.
- Any guidance for single-exporter or developing-country applications; final version number.
