# Implementation plan: "Effective multinational trade forecasting using LSTM recurrent neural network" (Expert Systems with Applications, 2021)

**Access basis: TITLE + SEARCH SNIPPET ONLY.** Authors, dataset, countries, architecture, lookback, metrics and results are NOT known. All design below is our own LSTM-with-import/export-interaction design inspired by the stated hypothesis (two-way causality between imports and exports), not a replication. Every detail marked [FT] must be checked before citing.

## 1. Goal
Test whether an LSTM that conditions on partner-level import-export interaction improves forecasts of Bangladesh country-wise exports relative to univariate LSTM and non-DL baselines.

## 2. Data required and mapping
- Target: monthly US$ exports by country_iso2 for top ~30 destinations (aggregate level first), later HS2 per country.
- "Import" side: EPB covers exports only. Needed externally: Bangladesh imports from each partner (BB/NBR/Comtrade mirror data, monthly if available) and partner's imports from Bangladesh (mirror). This data is NOT in our dataset - sourcing risk.
- If imports cannot be sourced monthly, use annual Comtrade/partner series interpolated, and flag as lower-quality.
- Time index: fiscal-month; include fiscal-month sin/cos.

## 3. Preprocessing specific to this method
1. De-cumulate EPB, aggregate to country monthly; log1p transform and per-series standardisation fitted on training only.
2. Align imports with exports on calendar and fiscal-month; handle publication lags (shift import features by their real availability lag to avoid leakage).
3. Build sliding windows (lookback L = 12/24, horizon H = 1..12), multivariate: [export_t, import_t, lags, fiscal-month encodings].
4. Granger-causality screening (statsmodels) per country to test the import-export hypothesis before modelling.

## 4. Method steps
1. Baselines: seasonal naive, ARIMA/ETS per series, LightGBM with lags, univariate global LSTM.
2. Model A: univariate global LSTM (shared across countries, with country embedding).
3. Model B: multivariate LSTM with import covariates (the interaction hypothesis).
4. Output: direct multi-horizon (H outputs) vs recursive; compare both.
5. Hyperparameters: hidden units (32/64/128), layers (1-2), dropout, lookback, learning rate, batch size, epochs with early stopping, loss (MSE on log scale vs Huber).
6. Ablation: with/without imports; with/without country embedding; stacked vs bidirectional encoder is not justified by abstract - skip unless needed.
7. Multiple seeds (5) and report mean +/- std.

## 5. Training/validation design
- Expanding-window rolling origin; validation block of last 12 months of each training window for early stopping; final test = latest complete FY.
- Metrics: RMSE, MAE, MASE, WAPE; sMAPE only on non-zero series; Diebold-Mariano vs best baseline.

## 6. Libraries
pandas, numpy, scikit-learn, statsmodels (Granger), PyTorch or TensorFlow/Keras, lightgbm, statsforecast, optuna.

## 7. Risks and limitations
- Cannot reproduce the paper (design unknown); claims must be phrased as "inspired by".
- Import data availability/frequency may block the main hypothesis test.
- Short monthly history (~180 points per country) limits LSTM; risk of overfitting and instability across seeds.
- Granger causality is predictive, not structural.
- Cumulative-release revisions add noise.

## 8. Effort and deliverables
- ~8-10 days: data sourcing for imports (3), windows/baselines (2), LSTM models (2), ablations and tests (2), write-up (1).
- Deliverables: import-covariate dataset with provenance, LSTM code, ablation table, Granger results.

## 9. Confirm in the full text
- Authors, dataset, countries, frequency and period.
- Exact LSTM architecture, lookback, loss, normalisation.
- How the import-export causality hypothesis was operationalised (inputs, joint output?).
- Benchmarks and reported accuracy; quartile verification (Scimago).
