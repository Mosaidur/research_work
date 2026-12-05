# Implementation plan

## Goal
Use the remittance/ODA/export ARDL-NARDL framework as an interpretable macro layer for EPB export forecasting.

## Data mapping to EPB
- Exports -> EPB total (and HS-group) export value.
- Remittances, ODA, GDP -> Bangladesh Bank / World Bank / ERD.
- Note: the paper uses annual 1986-2021; EPB gives FY2010-2026 only (about 16 annual points), so use monthly where possible.

## Preprocessing
1. Convert to constant USD or log; align FY.
2. Unit-root tests; check I(0)/I(1) mix.
3. Build positive/negative partial sums for NARDL.

## Method steps
1. ARDL bounds test with exports as dependent variable.
2. NARDL with remittance asymmetry; Wald tests.
3. ML models with macro lags; ablation with/without remittances.
4. SHAP for remittance and ODA importance.

## Validation
Diagnostic tests (LM, Ramsey RESET, CUSUM); rolling-origin forecast errors; DM test.

## Libraries
statsmodels (ARDL), pandas, xgboost, lightgbm, shap.

## Risks
- Too few annual observations; use monthly.
- Remittance-export causal story is weak; present as predictive.

## Effort
About 1-2 weeks.

## What to confirm in full text
ABSTRACT-ONLY: variable definitions and transformations, lag selection, bounds-test results, NARDL asymmetry details, data sources, diagnostics, limitations, and quartile on Scimago.
