# Implementation plan

## Goal
Replicate an ML-vs-econometric comparison for Bangladesh export value of selected HS groups to key partners.

## Data mapping to EPB
- Durian export value -> monthly export value for chosen HS group / partner.
- China GDP -> partner GDP (World Bank/IMF), exchange rate (Bangladesh Bank).
- Related-fruit exports -> sibling HS group exports (e.g. knit vs woven apparel).

## Preprocessing
1. Aggregate EPB records to monthly HS x country values; log transform.
2. Unit-root tests (ADF/PP) for ARDL; difference where needed.
3. Scale (MinMax) for ANN/LSTM; windowing (e.g. 12-month lookback).
4. Align exogenous series, lag them.

## Method steps
1. Chronological split (e.g. 80/20) plus rolling origin.
2. OLS and ARDL (bounds testing, ECM).
3. ANN (MLP) and LSTM; hybrid ANN-LSTM.
4. XGBoost/LightGBM add-on.
5. Metrics: MAPE, RMSE, MAE, R2.
6. SHAP vs ARDL coefficient sign comparison.

## Validation
Rolling-origin, residual diagnostics for ARDL (serial correlation, CUSUM), DM tests.

## Libraries
statsmodels (ARDL), tensorflow/keras or pytorch, scikit-learn, xgboost, lightgbm, shap.

## Risks
- Short monthly history of some HS/partner pairs.
- Deep nets overfit with ~120-200 points.
- Spurious regression if non-stationarity is ignored.

## Effort
About 2-3 weeks.

## What to confirm in full text
ABSTRACT-ONLY (full text not retrieved): hybrid architecture design, train/test split, hyperparameters, exact metrics per model, predictor lists, data sources, authors' full names, and journal quartile on Scimago.
