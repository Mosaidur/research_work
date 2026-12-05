# Research plan: adapting Aloudah et al. (2025, BDCC) to the EPB country-wise HS export dataset

1. Data collection: assemble EPB monthly export values by country and HS code (2010-2026); add partner-country GDP, exchange rate, and global demand indices; collect comparable literature.
2. Preprocessing: clean/standardise HS codes, handle zero months, build lag features (1-12, 24), calendar features, rolling means; log-transform values.
3. Define targets: total exports, top-10 destinations, top HS chapters (RMG chapters 61/62 plus emerging products).
4. Baselines: seasonal naive, SARIMA/ETS per series.
5. ML models: Random Forest, XGBoost, AdaBoost, and a blended ensemble with an XGBoost meta-learner (mirroring the paper).
6. DL models: LSTM, Transformer, and Temporal Fusion Transformer, trained as global models with country/HS embeddings.
7. Evaluation: rolling-origin splits, MAPE/sMAPE/MASE/RMSE, Diebold-Mariano tests; report separately for dense and intermittent series.
8. Explainability: SHAP and PDP to identify key lags and exogenous variables; check whether GDP helps at disaggregated level.
9. Robustness: COVID-19 and LDC-graduation-period stress tests; compare with the paper's accuracy ranges.
10. Write-up: tables by model and level, policy discussion for diversification.
