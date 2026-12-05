# Implementation plan: Zhang (2024) - Liaoning steel import/export trade, ARIMA-GRU hybrid

**Access basis: ABSTRACT-ONLY** (Crossref). Known: hybrid ARIMA (linear) + GRU (nonlinear), reported better than traditional models. Unknown [FT]: whether GRU models ARIMA residuals or is combined otherwise, data frequency/source/period, lookback, hyperparameters, baselines, metrics, numbers. Quartile unverified (Expert Systems, Wiley) - check Scimago.

## 1. Goal
Implement an ARIMA-GRU hybrid for major EPB series (national total, top countries, key HS2 chapters, e.g., 61, 62, 63, 03, 42, 53) and test whether it beats pure ARIMA, pure GRU, and global gradient-boosting models.

## 2. Data required and mapping
- Series: monthly US$ exports from de-cumulated EPB, fiscal-month index; selected series (top ~20 country totals, top ~20 HS2 chapters, top ~30 country x HS2 pairs).
- No external variables required (univariate hybrid); optional exogenous (exchange rate, partner GDP) as GRU inputs in an extension.

## 3. Preprocessing specific to this method
1. Log transform; check stationarity (ADF/KPSS); seasonal differencing at 12 for SARIMA.
2. Fit ARIMA on training window only; compute in-sample residuals e_t = y_t - yhat_t.
3. Scale residuals (train-only min-max/standard) and create windows (lookback 12/24) for GRU.
4. Interpolate short missing runs; skip series with excessive zeros (use other methods).

## 4. Method steps
1. Auto-select ARIMA/SARIMA via AIC (pmdarima or statsforecast AutoARIMA).
2. Hybrid A (assumed standard Zhang-type design): GRU learns residuals; final forecast = ARIMA forecast + GRU residual forecast. Hybrid B (variant to test): GRU on [y_t, ARIMA forecast] as inputs. [FT: which design the paper uses]
3. GRU architecture: 1-2 layers, 16-64 units, dropout 0.1-0.3, dense output, Adam, early stopping; direct multi-horizon (H = 1..12) or recursive.
4. Baselines: seasonal naive, ETS, SARIMA, pure GRU, pure LSTM, LightGBM global lag model, and global GRU across series.
5. Hyperparameters: ARIMA orders, lookback, hidden units, layers, dropout, lr, batch, epochs.
6. Multiple seeds (5-10), report mean/std; per-series vs global hybrid (shared GRU on residuals across series).

## 5. Training/validation design
- Rolling-origin expanding window (first origin ~FY2016-17, step 6 months); inner validation = last 12-18 months for early stopping; final test latest FY.
- Residuals for GRU must come from ARIMA fitted at each origin (no leakage from future fitted values).
- Metrics: RMSE, MAE, MASE, sMAPE (non-zero series), DM test.

## 6. Libraries
statsmodels or pmdarima / statsforecast, PyTorch or Keras, scikit-learn, lightgbm, pandas, optuna.

## 7. Risks and limitations
- Abstract gives no details: our hybrid design may differ from the paper's; label as "ARIMA-GRU residual hybrid".
- Residuals from in-sample ARIMA fits are nearly white and short (~180 points); GRU may learn nothing or overfit.
- Training thousands of per-series networks is costly; need global residual model.
- Reported gains in single-region series may not generalise.

## 8. Effort and deliverables
- ~6-8 days: baselines and ARIMA (2), hybrid pipeline (2), global variants and seeds (2), evaluation (1-2).
- Deliverables: hybrid forecasting module, benchmark table across selected series, residual diagnostics.

## 9. Confirm in the full text
- Hybrid structure (residual vs input), data source/frequency/period, split.
- GRU configuration and training details, baselines, metrics and numeric gains.
- Quartile/indexing status of Expert Systems for the "Q1" label.
