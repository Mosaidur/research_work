# Research plan adapted from: Assessing the Dynamics of Export Performance and Economic Resilience in Bangladesh (2026)

Target: Bangladesh EPB country-wise and HS-wise exports, 2010-2026.

1. Source collection: obtain EPB country-wise and HS-wise export values (2010-2026) and, for mirror checks, UN Comtrade/ITC TradeMap bilateral data; record release dates, units (USD million) and fiscal vs calendar year.
2. Preprocessing: harmonise country names (ISO3), map HS revisions (HS2012/2017/2022) to a stable concordance, aggregate to HS2/HS4 plus a country x HS-chapter panel, handle zeros and missing months, deflate if needed.
3. Read the paper.
4. Map the six sectors to HS chapters.
5. Collect EPB 2010-2026 and compute shares and volatility.
6. Forecast by sector and compare with country-level models.
7. Check stability of non-RMG sectors.
8. Report.
9. Evaluation: rolling-origin (expanding-window) cross-validation by year/month; metrics MAE, RMSE, MAPE/sMAPE, MASE; Diebold-Mariano tests versus a seasonal-naive benchmark; report errors per country and per HS chapter, and discuss the COVID-19, 2024 political-transition and 2026 LDC-graduation shocks.
