# Research plan (adapting Roy, Borsha and Karim 2022 to the EPB dataset)

1. Assemble EPB export data FY2010-FY2026 by country and HS code; harmonise HS revisions and country names.
2. Rebuild the paper's setting as a baseline: aggregate woven (HS 62), knit (HS 61) and made-up textiles (HS 63) into quarterly series and fit ARIMA, Holt-Winters, single/double exponential smoothing.
3. Run unit-root diagnostics (ADF, PP, KPSS) and document differencing choices as in the paper.
4. Add the missing evaluation: rolling-origin out-of-sample tests with MAE, RMSE, MASE, sMAPE at 1-, 4-, 8-step horizons.
5. Add stronger models (ETS/auto-ARIMA with intervention terms, LightGBM, global deep models) and compare to the paper's baselines.
6. Extend from top-10 destination sums to individual destination countries and HS-4/HS-6 products; apply hierarchical reconciliation.
7. Model COVID (2020) and post-2022 disruptions with dummies and test sensitivity of forecasts to the final window (the paper's own caveat).
8. Compare our projections with official outcomes now observable (FY2020-FY2025) to validate or refute the paper's pessimistic forecast.
9. Write up: positioning against regional-journal literature, error tables, and policy implications.
