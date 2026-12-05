# Implementation plan

## Goal
Reproduce the tree-vs-deep, aggregation x imputation comparison on EPB export series.

## Data mapping to EPB
- Store/product sales -> country x HS-product export value (USD) per month or FY.
- Aggregation levels -> HS6 -> HS4 -> HS2 -> country -> total.
- Product turnover -> HS lines that appear/disappear across FY2010-2026.
- Exogenous: FX rate, partner GDP, tariff/GSP status (if obtainable).

## Preprocessing
1. Harmonize HS revisions (HS2012/2017/2022 concordance).
2. Build complete panel; flag structural zeros vs missing.
3. Log1p transform; scale per series for deep models.
4. Create lag (1,2,3,6,12), rolling mean/std, month, FY, trend features.

## Method steps
1. Fix train/validation/test by rolling origin (last 12-24 months held out).
2. Fit seasonal naive/ETS/ARIMA per series.
3. Fit global LightGBM and XGBoost (and local variant for top series).
4. Fit N-BEATS, N-HiTS, TFT (e.g. neuralforecast / pytorch-forecasting).
5. Repeat each under 2-3 imputation settings and 2-3 aggregation levels.
6. Compute metrics per level and sparsity bucket.
7. SHAP on best tree model.

## Validation
Rolling-origin CV; RMSE, MAE, MASE, WAPE; DM test; model confidence set.

## Libraries
pandas, numpy, lightgbm, xgboost, statsforecast, neuralforecast or pytorch-forecasting, shap, pypots (SAITS), scikit-learn.

## Risks
- Sparse HS6 series make deep models unstable.
- HS concordance errors.
- Short annual history (about 16 FY) if only annual data are available.

## Effort
About 3-4 weeks (1 week data, 1 week trees, 1-2 weeks deep + analysis).

## What to confirm in full text
ABSTRACT-ONLY: confirm dataset size/source, exact baselines, the four configurations, evaluation protocol, feature set, hyperparameters, DOI, and whether the CRORR version matches arXiv 2506.05941. Verify the journal's quartile on Scimago.
