# Research plan (adapting Rahman et al. 2025 hybrid VARIMA + ML)

1. Build monthly export value matrix 2010-2026: rows = months, columns = top-N destination countries (and/or top HS chapters) from EPB data.
2. Stationarity tests (ADF/KPSS), log transform, seasonal differencing; check cointegration (Johansen) to decide VAR vs VECM.
3. Fit VARIMA/VAR (order by AIC/BIC) as the linear stage.
4. Collect residuals; engineer features (lags, month, Eid/festival dummies, fiscal-year flags, exchange rate, partner demand proxies).
5. Fit ML models (e.g. XGBoost, Random Forest, LSTM) on residuals; combine forecast = VARIMA + ML residual forecast.
6. Baselines: univariate ARIMA/ETS, standalone ML, standalone LSTM.
7. Rolling-origin evaluation with RMSE, MAE, MAPE, MASE; Diebold-Mariano tests.
8. Analyse by country group and HS chapter; discuss where hybrid helps.
9. Report limitations and release code/data description.
