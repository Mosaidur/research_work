# Research plan (adapting the durian export paper to EPB data)

1. Select pilot series: top Bangladesh export-HS groups (e.g. HS61, HS62, HS63, HS03) and top partners (EU, US, UK, Germany).
2. Assemble monthly value series FY2010-2026 plus exogenous drivers: partner GDP, BDT/USD, sibling-product exports.
3. Fit econometric benchmarks: OLS and ARDL (bounds test) for structural interpretation.
4. Fit ANN and LSTM; build a hybrid ANN-LSTM (e.g. LSTM features feeding an MLP head).
5. Add XGBoost/LightGBM as extra comparators (not in the source paper).
6. Time-ordered holdout and rolling-origin evaluation; metrics MAPE, RMSE, MAE, R2.
7. Compare sign/direction of drivers between ARDL coefficients and ML attributions (SHAP).
8. Discuss accuracy vs interpretability; test robustness across HS groups.
9. Report which model class wins by product/partner.
