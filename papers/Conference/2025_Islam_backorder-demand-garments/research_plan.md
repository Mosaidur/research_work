# Research plan (adapting Islam et al. 2025 to EPB data)

1. Build the EPB panel (country x HS x month, 2010-2026) with lag, rolling and calendar features.
2. Label volatility regimes (stable vs disrupted) using rolling coefficient of variation and known shock periods.
3. Group series into high/medium/low risk (volatility or growth-uncertainty tiers), analogous to backorder-risk tiers.
4. Train XGBoost, Random Forest, LightGBM, CatBoost, AdaBoost, MLP/ANN forecasters.
5. Evaluate per regime and tier with MAE, MAPE, RMSE using chronological splits.
6. Run +/-10% and +/-20% shock sensitivity on key drivers (partner demand, exchange rate).
7. Select model per regime; compare against ARIMA/ETS baselines.
8. Interpret with SHAP and report policy implications.
