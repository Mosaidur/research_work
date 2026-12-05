# Research plan (adapting Momin et al. 2025 to EPB export data)

1. Assemble EPB series 2010-2026 at monthly (and annual) frequency for total, top countries and top HS chapters.
2. Classify series (smooth, seasonal, intermittent) and handle zeros/missing values.
3. Fit conventional models: ARIMA, ETS, TBATS, ANN.
4. Fit hybrids: ARIMA+ANN, ARIMA+ARNN, ARIMA+WARIMA, STL+ARIMA, THETA-based.
5. Use the same seven metrics (MSE, RMSE, MAE, MPE, MAPE, MASE, SMAPE) with a chronological split.
6. Rank models per series class; aggregate rankings across countries and HS groups.
7. Add modern ML/DL (XGBoost, LSTM) as extension beyond the paper.
8. Test significance of differences (Diebold-Mariano / Model Confidence Set).
9. Generate multi-year forecasts from the best model per class and discuss.
