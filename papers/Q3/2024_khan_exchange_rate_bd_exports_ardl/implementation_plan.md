# Implementation plan

## Goal
Quantify and forecast the exchange-rate channel in Bangladesh exports, benchmarked against the paper's ARDL.

## Data mapping to EPB
- Exports -> EPB value series (annual FY2010-2026 for replication; monthly for extension).
- Real exchange rate, inflation, real interest rate, capital formation -> Bangladesh Bank/WDI.
- Paper sample is 1981-2022; EPB sample is shorter, so results will not be directly comparable.

## Preprocessing
1. Log-transform; deflate to real terms.
2. ADF/KPSS unit-root tests; ensure no I(2).
3. Align FY and calendar frequencies.

## Method steps
1. ARDL with AIC/BIC lag selection and bounds test.
2. Long-run and ECM short-run estimates.
3. NARDL extension.
4. ML models (XGBoost/LightGBM/LSTM) with FX lags.
5. Ablation: with vs without FX; SHAP dependence plots.

## Validation
Serial correlation, heteroskedasticity, CUSUM; rolling-origin forecasts; DM test.

## Libraries
statsmodels (ARDL, UECM), pandas, xgboost, lightgbm, shap.

## Risks
- Short annual sample (about 16 points) limits ARDL.
- Negative capital-formation effect may be spurious.

## Effort
About 1-2 weeks.

## What to confirm in full text
ABSTRACT/LANDING-PAGE ONLY: lag order, bounds-test statistics, diagnostic results, variable definitions (real vs nominal), literature gaps, and quartile on Scimago.
