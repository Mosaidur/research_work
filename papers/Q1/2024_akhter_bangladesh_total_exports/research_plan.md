# Research plan: adapting Akhter et al. (2024, Heliyon) to the EPB country-wise HS export dataset

1. Data collection: obtain EPB export data (country x HS code x month/year, 2010-2026) and collect exogenous series (Brent oil price, USD/BDT, CPI, partner GDP from World Bank/IMF); gather related literature via Google Scholar and publisher pages.
2. Preprocessing: harmonise HS revisions (2012/2017/2022), convert to constant USD, fix missing months, aggregate to total, country, and HS2/HS4 levels.
3. Replicate the paper at the aggregate level: decompose oil price into positive/negative partial sums and run a NARDL-style regression on total exports to check asymmetry.
4. Baseline forecasting: Prophet and LSTM on the total series, matching the paper's setup.
5. Extend downward: run the same models on top partner countries and top HS chapters (RMG chapters 61/62 first), adding asymmetric oil/exchange-rate features.
6. Add stronger models: SARIMA/ETS, XGBoost/LightGBM, GRU, and a Transformer; use global (cross-series) models for sparse HS series.
7. Evaluation: rolling-origin cross-validation with RMSE, MAE, MASE, and sMAPE; Diebold-Mariano tests; report by series intensity (dense vs intermittent).
8. Reconciliation and diversification analysis: reconcile forecasts across hierarchy; compute forecast concentration (HHI) by destination and product.
9. Interpretation: SHAP on the best ML model; discuss policy implications for diversification and LDC graduation.
10. Reporting: reproducible notebooks, tables, and figures; compare against the paper's RMSE-level findings.
