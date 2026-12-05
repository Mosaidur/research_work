# Implementation plan

## Goal
Test whether partner policy uncertainty adds explanatory and predictive value for country-wise Bangladesh exports.

## Data mapping to EPB
- Bilateral exports to 17 partners -> EPB country-wise monthly export value.
- Partner EPU -> public EPU / TPU / GPR indices (policyuncertainty.com), mapped by country.
- Controls: partner GDP/industrial production, BDT exchange rate.

## Preprocessing
1. Monthly country panel; log values; handle zero-export months.
2. Merge EPU series (partners lacking an index: use regional/global EPU).
3. Panel stationarity (CIPS), CD test (Pesaran).
4. Lag construction for ML.

## Method steps
1. Linear panel ARDL / CS-ARDL (Stata xtdcce2 or Python equivalent via custom).
2. Nonlinear: decompose EPU into positive/negative partial sums.
3. Granger/Dumitrescu-Hurlin causality.
4. XGBoost/LightGBM with and without EPU; LSTM optional.
5. Compare forecast errors; SHAP for EPU effect.

## Validation
Rolling-origin; DM test for EPU vs no-EPU models; ARDL diagnostics.

## Libraries
statsmodels, linearmodels, xgboost, lightgbm, shap; Stata/R (xtdcce2, plm) if needed.

## Risks
- EPU indices exist for few countries.
- Panel ARDL code less available in Python.
- Positive EPU effect may be sample specific.

## Effort
About 2-3 weeks.

## What to confirm in full text
ABSTRACT-ONLY: partner list, EPU index sources, estimator details (CS-ARDL vs CCEMG), diagnostic results, data source for exports, robustness checks, and quartile on Scimago.
