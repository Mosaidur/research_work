# Research plan (adapting Hobor et al. 2026 to EPB data)

1. Define forecasting targets: monthly/annual export value (USD) at four levels: total, country, HS2 chapter, country x HS4/HS6.
2. Profile sparsity: share of zero/missing months, series length, product turnover (HS lines appearing/disappearing FY2010-2026).
3. Build baselines: seasonal naive, ETS, ARIMA.
4. Build global and local tree models (XGBoost, LightGBM) with lags, rolling stats, month/FY, partner and HS embeddings or target encodings.
5. Build deep comparators (N-BEATS, N-HiTS, TFT) on the same splits.
6. Test imputation variants (zero-fill vs interpolation vs learned imputation such as SAITS) per aggregation level.
7. Rolling-origin evaluation (RMSE, MAE, MASE, WAPE) per level and per sparsity bucket.
8. Statistical comparison (Diebold-Mariano / MCS) across models.
9. Interpret best model (SHAP) and report where tree models beat deep models and why.
10. Write up with the "fit model to data characteristics" conclusion tested on export data.
