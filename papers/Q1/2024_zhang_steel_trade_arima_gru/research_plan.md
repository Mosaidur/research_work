# Research plan: adapting Zhang (2024, Expert Systems) to the EPB study

1. Data collection: EPB monthly exports for major HS chapters and top countries (2010-2026).
2. Preprocessing: seasonal adjustment, stationarity tests, scaling.
3. Stage 1: fit SARIMA per series; extract fitted values and residuals.
4. Stage 2: train GRU (and LSTM) on residual sequences; combine with ARIMA forecast.
5. Baselines: pure SARIMA, pure GRU, ETS, XGBoost.
6. Evaluation: rolling-origin RMSE/MAE/MAPE; Diebold-Mariano tests.
7. Scale-up: run on all top series, report win rates by model.
8. Report.
