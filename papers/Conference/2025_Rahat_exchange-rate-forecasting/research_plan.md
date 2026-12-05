# Research plan (adapting Rahat et al. 2025 to EPB export data)

1. Collect monthly BDT/USD and partner-currency (EUR, GBP) rates for 2010-2026 aligned with EPB export months.
2. Build export forecasting dataset with exchange-rate level, returns and volatility features.
3. Baselines: ARIMA/ARIMAX per top destination and HS group.
4. Deep model: LSTM (and optionally GRU) with and without exchange-rate features.
5. Evaluate with RMSE, MAE, MAPE on a chronological holdout; do not rely on a single accuracy percentage.
6. Ablation: contribution of exchange-rate features.
7. Optionally forecast the exchange rate first, then feed it as a covariate (two-stage).
8. Report and discuss limitations (data leakage risk, small sample).
