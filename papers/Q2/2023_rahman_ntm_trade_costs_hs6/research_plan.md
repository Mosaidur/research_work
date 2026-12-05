# Research plan adapted from: Trade-restricting impacts of non-tariff measures in Bangladesh (2023)

Target: Bangladesh EPB country-wise and HS-wise exports, 2010-2026.

1. Source collection: obtain EPB country-wise and HS-wise export values (2010-2026) and, for mirror checks, UN Comtrade/ITC TradeMap bilateral data; record release dates, units (USD million) and fiscal vs calendar year.
2. Preprocessing: harmonise country names (ISO3), map HS revisions (HS2012/2017/2022) to a stable concordance, aggregate to HS2/HS4 plus a country x HS-chapter panel, handle zeros and missing months, deflate if needed.
3. Read the paper's methodology section.
4. Assemble HS6 x country x year exports from EPB; add GDP, distance (CEPII) and tariffs (WITS/MAcMap).
5. Estimate PPML gravity with exporter/importer-year effects where feasible and compute implied bilateral trade costs.
6. Use trade costs and PPML fitted values as inputs to ML forecasters.
7. Compare out-of-sample PPML vs XGBoost vs ETS.
8. Report elasticities and forecast accuracy.
9. Evaluation: rolling-origin (expanding-window) cross-validation by year/month; metrics MAE, RMSE, MAPE/sMAPE, MASE; Diebold-Mariano tests versus a seasonal-naive benchmark; report errors per country and per HS chapter, and discuss the COVID-19, 2024 political-transition and 2026 LDC-graduation shocks.
