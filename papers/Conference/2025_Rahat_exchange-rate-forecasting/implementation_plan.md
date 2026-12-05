# Implementation plan: Exchange rate forecasting with ML/AI (Rahat et al., MECON 2025) on EPB exports

**Access basis: ABSTRACT ONLY (PDF restricted; arXiv 2506.09851 match unconfirmed).** Known: USD/BDT 2018-2023, LSTM vs ARIMA, LSTM RMSE 0.9858 vs ARIMA 1.342, trend decline 0.012 to 0.009, normalised daily returns for volatility; arXiv version mentions a Gradient Boosting Classifier for direction prediction. Network architecture, window length, split and epochs are not stated: [CONFIRM]. This paper is about FX, not exports; the plan uses it to build an exchange-rate covariate and an LSTM-vs-ARIMA protocol.

## 1. Goal
(a) Produce a USD/BDT (and optionally partner-currency) series/forecast to use as an exogenous covariate in export forecasting; (b) test whether adding FX features improves country x HS export forecasts for LSTM and ARIMAX; (c) reuse the LSTM vs ARIMA comparison on exports.

## 2. Data required and EPB mapping
- Exports: monthly `value_usd` by `country_iso2`, HS2 (and HS4 for key lines), de-cumulated.
- FX: daily USD/BDT (source Yahoo Finance in the arXiv listing; Bangladesh Bank for official rates preferred), aggregated to monthly mean/end/volatility; partner currencies (EUR, GBP, JPY, INR) per `country_iso2` mapping (euro-area countries share EUR).
- Alignment: calendar month of FX to `fiscal_month`; lag FX by 0-6 months.

## 3. Preprocessing specific to this method
1. FX: daily to monthly mean, month-end, monthly return (log diff), realised volatility (std of daily returns), 3/6/12-month change; note BDT regime shifts (crawling peg 2022-23, float changes).
2. Normalise as in the paper (normalised daily returns, [CONFIRM] exact scheme) using training stats only.
3. Export side: de-cumulate, log1p, regular grid, same-train scaling.
4. Build sequences for LSTM: window of past 12-24 months of [export, FX features, calendar] to predict next H months.
5. Avoid look-ahead: for forecasting, FX covariate values for the horizon must be forecast (or use scenario/known values) rather than actuals.

## 4. Method implementation steps
1. FX sub-study (replication of spirit): forecast monthly and daily USD/BDT with ARIMA and LSTM; compare RMSE; optional direction classifier with gradient boosting.
2. Export baselines without FX: seasonal naive, ETS, ARIMA/SARIMA, univariate LSTM.
3. With FX: ARIMAX/SARIMAX (FX lags as regressors), LSTM with FX channels (1-2 layers, 32-128 units, dropout 0.2, Adam lr 1e-3, window 12-24, epochs with early stopping), and LightGBM with FX features.
4. Compare with vs without FX per series; test Granger causality FX -> exports for top countries.
5. Variants: partner-currency vs USD/BDT; levels vs returns vs volatility.
6. Scenario: apply +/-5-10% BDT depreciation to FX covariate and report forecast response (illustrative only).

## 5. Validation design
- Rolling-origin by FY with 12-month horizon (FY2019-20..FY2023-24 origins; last 2-3 FYs as test); FX models evaluated on the same windows (daily FX: walk-forward).
- Metrics: RMSE, MAE (FX); MASE, WAPE, sMAPE for exports; DM tests for FX vs no-FX; direction accuracy for the optional classifier.
- Report where FX helps (large exporters, price-sensitive HS) versus where it hurts.

## 6. Libraries/tools
Python, PyTorch or Keras, statsmodels (ARIMA, SARIMAX, Granger), scikit-learn/LightGBM, pandas, yfinance or Bangladesh Bank downloads.

## 7. Risks and limitations
- Abstract RMSE and "99.45% accuracy" are not comparable across scales and may be level-based (trivially low for persistent series); treat with caution.
- Only 6 years in the paper; BDT is administratively managed so purely statistical FX forecasts are weak.
- FX effect on exports is lagged and partly confounded (order books, LDC preferences).
- Covariate forecasting error propagates.

## 8. Effort estimate and deliverables
~6-8 days: FX data build 1, FX models 2, export with/without FX experiments 3, analysis/write-up 1-2.
Deliverables: monthly FX feature file, FX forecast table, with/without FX comparison, Granger results.

## 9. Confirm in the full text
- LSTM architecture, window size, train/test split, epochs, scaling.
- Whether the arXiv paper matches this conference paper; exact data frequency (daily) and source.
- Definition of "accuracy" and metrics; ARIMA order selection.
- Any discussion of exports or trade-related use of the forecasts.
