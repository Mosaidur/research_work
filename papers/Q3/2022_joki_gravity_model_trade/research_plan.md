# Research plan adapted from: The International Trade of Bangladesh: An Empirical Analysis with Gravity Model (2022)

Target: Bangladesh EPB country-wise and HS-wise exports, 2010-2026.

1. Source collection: obtain EPB country-wise and HS-wise export values (2010-2026) and, for mirror checks, UN Comtrade/ITC TradeMap bilateral data; record release dates, units (USD million) and fiscal vs calendar year.
2. Preprocessing: harmonise country names (ISO3), map HS revisions (HS2012/2017/2022) to a stable concordance, aggregate to HS2/HS4 plus a country x HS-chapter panel, handle zeros and missing months, deflate if needed.
3. Read the paper for its variable list.
4. Collect EPB exports by country 2010-2026 plus GDP, distance and tariffs.
5. Estimate PPML with fixed effects, then extend to HS chapters.
6. Forecast with PPML-based predictors under assumed GDP paths.
7. Compare with ML models out of sample.
8. Report elasticities and accuracy.
9. Evaluation: rolling-origin (expanding-window) cross-validation by year/month; metrics MAE, RMSE, MAPE/sMAPE, MASE; Diebold-Mariano tests versus a seasonal-naive benchmark; report errors per country and per HS chapter, and discuss the COVID-19, 2024 political-transition and 2026 LDC-graduation shocks.
