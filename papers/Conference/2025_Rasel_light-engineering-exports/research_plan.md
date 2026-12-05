# Research plan (adapting Rasel & Acharjee 2025 to EPB country-wise data)

1. Extract EPB export records 2010-2026 and map items to HS codes; define the light-engineering HS group (and other non-RMG groups) as sub-panels.
2. Reproduce the paper's descriptive step: export items, annual/monthly volume, YoY and CAGR growth per group.
3. Break each group down by destination country; compute market share and concentration (HHI).
4. Compute RCA/diversification indicators per group to extend beyond descriptive growth.
5. Build baselines (naive, seasonal naive, ETS, ARIMA/SARIMA) per group and per top-N destinations.
6. Add ML/DL models (XGBoost/LightGBM with lag features, LSTM) on the same panels.
7. Evaluate with rolling-origin CV (MAPE, RMSE, MASE) and compare with the descriptive-trend extrapolation as the paper's implicit baseline.
8. Interpret which products/markets show growth potential; report policy implications.
9. Document limitations (short series, COVID/2022-2024 shocks) and write up.
