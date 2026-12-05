# Research plan adapted from: ARIMA vs. ETS for RMG Export Forecasting of Bangladesh: A Comparative Study on Model Accuracy (2025)

Target: Bangladesh EPB country-wise and HS-wise exports, 2010-2026.

1. Source collection: obtain EPB country-wise and HS-wise export values (2010-2026) and, for mirror checks, UN Comtrade/ITC TradeMap bilateral data; record release dates, units (USD million) and fiscal vs calendar year.
2. Preprocessing: harmonise country names (ISO3), map HS revisions (HS2012/2017/2022) to a stable concordance, aggregate to HS2/HS4 plus a country x HS-chapter panel, handle zeros and missing months, deflate if needed.
3. Read the paper.
4. Collect EPB monthly totals.
5. Fit auto.arima and ets per series (loop over country/HS series).
6. Add ML models with the same hold-out design.
7. Run DM tests across series.
8. Report.
9. Evaluation: rolling-origin (expanding-window) cross-validation by year/month; metrics MAE, RMSE, MAPE/sMAPE, MASE; Diebold-Mariano tests versus a seasonal-naive benchmark; report errors per country and per HS chapter, and discuss the COVID-19, 2024 political-transition and 2026 LDC-graduation shocks.
