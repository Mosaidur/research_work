# Implementation plan: Saeed et al. (2024), forecasting monthly RMG exports by removing seasonal impact

**Evidence status: ABSTRACT-ONLY access** (RePEc; a full-text URL exists, https://ijsab.com/wp-content/uploads/2371.pdf, but was not read). Known: X-11 and X-12-ARIMA seasonal adjustment compared with SARIMA and moving averages on monthly RMG exports (secondary data from Bangladesh Bank reports); train/test split; MAPE/PMAD/MAD/RMSE; seasonal adjustment gives smaller errors. Unknown: period, split, model orders, how adjusted series are forecast, numbers. Items marked [FULL-TEXT] need confirmation.

## 1. Goal of adapting this paper
- Apply seasonal adjustment and seasonal-aware baselines to monthly EPB series at aggregate, country and HS level; compare adjust-then-forecast with SARIMA and moving averages; supply seasonal features for ML.
- Document fiscal-month seasonality of EPB data (Eid, fiscal year-end, winter peak).

## 2. Data required and mapping to EPB fields
- EPB: monthly de-cumulated value_usd for RMG (HS61/62/63), total, top countries (EU, US, UK, etc.), top HS2; fiscal-month index (July=1) and calendar month; ideally 150+ months.
- Calendar regressors: Eid-ul-Fitr/Adha dates (moving holiday), working days, Ramadan; COVID and 2024 outlier dummies.
- Cross-check against Bangladesh Bank monthly RMG totals used by the paper.

## 3. Preprocessing specific to this method
1. Obtain clean monthly series (de-cumulated; fix negatives from revisions) with no gaps; at least 3 full years, preferably >=7 for X-13.
2. Log transform when seasonal amplitude grows with level (multiplicative); check via spread-level plot.
3. Outlier handling: X-13 regARIMA with AO/LS/TC outlier detection for COVID and Aug 2024.
4. Moving-holiday regressors (Eid) and trading-day effects through X-13 user regressors.

## 4. Method/model implementation steps
1. Seasonal diagnostics: seasonal subseries plots, F-test for stable seasonality (X-11 M7), STL decomposition (period 12, robust).
2. X-13ARIMA-SEATS (X-11 mode and SEATS mode) on RMG, total, top countries/HS2; regARIMA model automatic selection (e.g. (0,1,1)(0,1,1)); extract seasonal factors and SA series.
3. Forecast SA series with ARIMA/ETS (and ML), then re-seasonalise using projected seasonal factors; compare with direct SARIMA and 3/12-month moving average benchmarks.
4. Seasonal features for ML: STL seasonal component, fiscal-month dummies, Fourier terms, Eid indicators; train LightGBM on SA vs raw target.
5. Seasonality clustering: group countries/HS by seasonal factor profile (k-means on normalised factors).

## 5. Validation design
- Time split: last 12-24 months as test (also rolling-origin with 12-month horizon, folds each FY); caution that X-13 seasonal factors must be recomputed using only training data to avoid leakage.
- Metrics: MAPE, PMAD (Percent Mean Absolute Deviation), MAD, RMSE as in the paper, plus MASE/WAPE; DM test.
- Diagnostics: M-statistics and Q-statistic from X-13, residual seasonality tests, stability of seasonal factors (sliding spans).

## 6. Libraries/tools
- Python: statsmodels (STL, SARIMAX, x13 via statsmodels.tsa.x13 with X13 binary), pandas, statsforecast, lightgbm. R: seasonal (X-13), forecast, stl.

## 7. Risks and data limitations
- X-13 requires binary installation and regular long series; HS6/country series are too short or sparse; restrict to aggregates and top series.
- Moving holidays shift between fiscal months; mis-specified Eid regressors distort factors.
- De-cumulation noise introduces artificial irregularity in months following revisions.
- Evaluation sensitivity: SA-series accuracy is not directly comparable to raw-series accuracy unless re-seasonalised.

## 8. Effort estimate and deliverables
- 5 to 7 days: calendar regressors/data 1-2d; X-13 and STL 2d; forecast comparison 1-2d; seasonality clustering 1d; write-up 1d.
- Deliverables: seasonal factor tables, SA series, forecast accuracy table (SA vs SARIMA vs MA), seasonal feature set for ML.

## 9. What to confirm in the full text
- Data period/length, split and measure definitions (PMAD).
- How the X-11/X-12 adjusted series are forecast and re-seasonalised.
- SARIMA orders and moving-average window; reported error values.
- Whether outlier/holiday adjustments were made.
- Scimago/indexing status (Q4 or unindexed unverified).
