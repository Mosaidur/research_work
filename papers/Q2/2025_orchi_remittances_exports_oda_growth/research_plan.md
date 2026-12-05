# Research plan (adapting Orchi & Ahmed 2025 to EPB data)

1. Assemble EPB annual and monthly total exports FY2010-2026.
2. Collect remittance, ODA, GDP, REER series (Bangladesh Bank, World Bank).
3. Test stationarity and cointegration (ADF, bounds test).
4. Re-estimate ARDL/NARDL with exports as the dependent variable and remittances/ODA as drivers.
5. Create decomposed (positive/negative) remittance features.
6. Fit ML forecasters (XGBoost/LightGBM/LSTM) with/without these macro features.
7. Compare out-of-sample accuracy; SHAP on macro drivers.
8. Check robustness across sub-periods (pre/post COVID, post-2022 FX stress).
9. Extend to major HS groups if monthly data permit.
