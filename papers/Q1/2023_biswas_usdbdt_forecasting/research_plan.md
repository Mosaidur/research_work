# Research plan: adapting Biswas et al. (2023, PLoS ONE) to the EPB study

1. Data collection: USD/BDT monthly rates (Bangladesh Bank), macro series (GDP, imports, remittances, revenue), EPB exports.
2. Preprocessing: align frequencies (monthly/quarterly interpolation), stationarity checks, scaling.
3. Stage 1: forecast USD/BDT with a Time Distributed MLP/LSTM using macro features.
4. Stage 2: feed realised and forecast exchange rates into export forecasting models (ARIMAX, XGBoost, LSTM).
5. Evaluation: compare export accuracy with and without exchange-rate inputs; rolling-origin RMSE/MAPE.
6. Sensitivity: simulate BDT depreciation scenarios on country-wise exports.
7. Report.
