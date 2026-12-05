# Research plan (adapting Momin et al. 2025 to EPB export data)

1. Prepare monthly EPB export series (2010-2026) for top HS chapters and destination countries.
2. Decompose with STL; test additive vs multiplicative seasonality.
3. Fit ARIMA/SARIMA, ETS (incl. M,A,M form), STL+ARIMA, STL+ETS as baselines.
4. Use an 84:16 chronological split (and a rolling-origin variant) for evaluation.
5. Report MSE, RMSE, MAE, MAPE plus MASE for intermittent series.
6. Add ML/DL models (Random Forest, XGBoost, LSTM) trained on lag/seasonal features.
7. Compare per series; identify where classical models remain competitive.
8. Produce 3-5 year forecasts with prediction intervals for the best models.
9. Discuss the impact of COVID-19 and 2024 disruptions on seasonal patterns.
