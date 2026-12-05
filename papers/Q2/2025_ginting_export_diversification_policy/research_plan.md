# Research plan adapted from: Export Diversification in Bangladesh: Overcoming Policy Impediments (2025)

Target: Bangladesh EPB country-wise and HS-wise exports, 2010-2026.

1. Source collection: obtain EPB country-wise and HS-wise export values (2010-2026) and, for mirror checks, UN Comtrade/ITC TradeMap bilateral data; record release dates, units (USD million) and fiscal vs calendar year.
2. Preprocessing: harmonise country names (ISO3), map HS revisions (HS2012/2017/2022) to a stable concordance, aggregate to HS2/HS4 plus a country x HS-chapter panel, handle zeros and missing months, deflate if needed.
3. Read the full paper via DOI to extract its diversification indicators and the non-RMG sectors it highlights.
4. Compute annual HHI/Theil and product-count indices from the EPB panel; define non-RMG as all HS chapters except 61-63.
5. Model non-RMG exports by destination with PPML gravity-type regressors plus time-series baselines (ETS, SARIMA).
6. Add a gradient-boosting forecaster with tariff/preference proxies as features.
7. Run scenario analysis for LDC graduation (2026) using tariff-change assumptions.
8. Report which HS chapters and markets drive diversification.
9. Evaluation: rolling-origin (expanding-window) cross-validation by year/month; metrics MAE, RMSE, MAPE/sMAPE, MASE; Diebold-Mariano tests versus a seasonal-naive benchmark; report errors per country and per HS chapter, and discuss the COVID-19, 2024 political-transition and 2026 LDC-graduation shocks.
