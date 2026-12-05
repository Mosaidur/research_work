# Research plan adapted from: Predicting exporters with machine learning (2023)

Target: Bangladesh EPB country-wise and HS-wise exports, 2010-2026.

1. Source collection: obtain EPB country-wise and HS-wise export values (2010-2026) and, for mirror checks, UN Comtrade/ITC TradeMap bilateral data; record release dates, units (USD million) and fiscal vs calendar year.
2. Preprocessing: harmonise country names (ISO3), map HS revisions (HS2012/2017/2022) to a stable concordance, aggregate to HS2/HS4 plus a country x HS-chapter panel, handle zeros and missing months, deflate if needed.
3. Read the full paper for features and the missing-data approach.
4. Define an active link (export > 0 for two consecutive years) in the EPB country x HS x year panel and label emergence/discontinuation events.
5. Build features: lagged values, destination GDP, distance, tariff proxies, product complexity proxies.
6. Train logistic baseline, RF, XGBoost and BART with time-based validation (AUC, precision/recall).
7. Rank candidate new markets/products as diversification opportunities.
8. Feed emergence probabilities into the value-forecasting stage.
9. Evaluation: rolling-origin (expanding-window) cross-validation by year/month; metrics MAE, RMSE, MAPE/sMAPE, MASE; Diebold-Mariano tests versus a seasonal-naive benchmark; report errors per country and per HS chapter, and discuss the COVID-19, 2024 political-transition and 2026 LDC-graduation shocks.
