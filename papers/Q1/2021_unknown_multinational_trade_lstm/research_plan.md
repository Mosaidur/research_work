# Research plan: adapting the 2021 ESWA LSTM trade-forecasting paper to the EPB study

1. Obtain full text and confirm data, architecture, and metrics (this plan is provisional).
2. Data collection: EPB exports by country (monthly) and Bangladesh imports from the same partners.
3. Preprocessing: align export/import series per partner; log-transform; scale; build sliding windows.
4. Models: LSTM with export and import channels; baselines ARIMA, XGBoost.
5. Evaluation: rolling-origin RMSE/MAE/MAPE; Diebold-Mariano tests.
6. Test the import-export causality assumption (Granger tests) at partner level.
7. Report.
