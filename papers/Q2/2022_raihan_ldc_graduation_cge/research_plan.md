# Research plan adapted from: Navigating LDC graduation: modelling the impact of RCEP and CPTPP on Bangladesh (2022)

Target: Bangladesh EPB country-wise and HS-wise exports, 2010-2026.

1. Source collection: obtain EPB country-wise and HS-wise export values (2010-2026) and, for mirror checks, UN Comtrade/ITC TradeMap bilateral data; record release dates, units (USD million) and fiscal vs calendar year.
2. Preprocessing: harmonise country names (ISO3), map HS revisions (HS2012/2017/2022) to a stable concordance, aggregate to HS2/HS4 plus a country x HS-chapter panel, handle zeros and missing months, deflate if needed.
3. Read the full paper and extract the tariff-change assumptions by market.
4. Build baseline RMG export forecasts per major destination from EPB data.
5. Construct a scenario variable for post-graduation preference loss (EU/UK/others).
6. Fit regression/ML models with the scenario variable using historical analogues (e.g., GSP changes).
7. Generate scenario forecasts 2026-2030 with uncertainty intervals.
8. Compare to the CGE magnitudes and run sensitivity checks.
9. Evaluation: rolling-origin (expanding-window) cross-validation by year/month; metrics MAE, RMSE, MAPE/sMAPE, MASE; Diebold-Mariano tests versus a seasonal-naive benchmark; report errors per country and per HS chapter, and discuss the COVID-19, 2024 political-transition and 2026 LDC-graduation shocks.
