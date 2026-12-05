# Research plan adapted from: High-accuracy prediction of international raw material trade flows using temporal fusion transformer

Target: Bangladesh EPB country-wise and HS-level export data, FY2010-2026.

1. Reshape EPB data to long format (series id = country x HS group, time, value)
2. Select/aggregate HS to keep enough non-sparse series
3. Engineer covariates: partner GDP, USD/BDT, dummies for COVID and 2024 unrest, GSP/EBA indicators
4. Train a global TFT (pytorch-forecasting or similar) with rolling-origin splits
5. Benchmarks: seasonal naive, ETS, ARIMA, LightGBM
6. Metrics: MASE, RMSSE, sMAPE guarded for zeros, quantile loss
7. Extract attention and variable importance, interpret by region
8. Ablate covariates and horizon length
9. Write up limitations given short history
