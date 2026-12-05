# Implementation plan: Biswas et al. (2023) - USD/BDT exchange rate forecasting with deep learning and macro features

**Access basis: ABSTRACT-ONLY.** Known: macro features of both countries (GDP, imports/exports, government revenue), Time Distributed MLP best, RMSE 0.1984 (0.1900 for proposed pipeline; figures inconsistent). Unknown [FT]: author list, frequency, period, source, other models, scaling, window length, hyperparameters, pipeline details.

## 1. Goal
Build a two-stage pipeline: (stage 1) forecast BDT/USD with macro-aware deep models following the paper, (stage 2) feed realised/forecast exchange rates as exogenous covariates into EPB export models, and measure whether this improves export forecasts and destination sensitivity.

## 2. Data required and mapping
- EPB: monthly US$ exports by country (and HS2) as stage-2 target; fiscal-month calendar.
- External (not in EPB): monthly BDT/USD (Bangladesh Bank), BDT cross rates for EUR/GBP, inflation, partner-country GDP/exports from IMF IFS, Bangladesh gov't revenue and trade aggregates (Bangladesh Bank/BBS) - mostly lower frequency, require interpolation to monthly [FT: paper's frequency].
- Because EPB values are in US$, a BDT depreciation affects competitiveness, not the reported unit; use real effective exchange rate (REER) as an option.

## 3. Preprocessing specific to this method
1. Align all macro series to monthly fiscal calendar; forward-fill quarterly/annual data using release-lag-aware shifts (no look-ahead).
2. Min-max or z-score scaling fit on training only.
3. Build sliding windows of shape (samples, timesteps, features) for the TimeDistributed MLP.
4. Stage 2: log-differences of exchange rate, lags 0-6; forecasted-rate features come only from out-of-sample stage-1 forecasts.

## 4. Method steps
1. Stage-1 baselines: random walk, ARIMA, VAR, LSTM, GRU, plain MLP.
2. Stage-1 model: Time Distributed MLP (Dense layers applied to each timestep, then flatten/dense head) with and without macro features. [FT: layer sizes, window, epochs]
3. Hyperparameters: window length, units per layer, number of layers, dropout, learning rate, batch size, epochs, early stopping patience.
4. Stage-2: add exchange-rate (realised and forecast) as covariates to LightGBM/LSTM/SARIMAX export models for top destinations; compare against the same models without the covariate.
5. Sensitivity: partial dependence / SHAP of exchange-rate features by destination.
6. Reproduce the "proposed pipeline" only after reading what it is [FT].

## 5. Training/validation design
- Time-ordered splits; expanding window for stage 1; stage-2 uses stage-1 forecasts generated out-of-fold to avoid leakage.
- Metrics: stage 1 RMSE/MAE/MAPE vs random walk; stage 2 MASE/RMSE improvement for exports; DM test.

## 6. Libraries
pandas, numpy, scikit-learn, tensorflow/keras (TimeDistributed layer) or PyTorch, statsmodels, lightgbm, shap, pandas-datareader/IMF API clients.

## 7. Risks and limitations
- BDT was managed/crawling-peg for long periods; stepwise devaluations hard for ML; random walk is hard to beat.
- Reported RMSE depends on rate scale (BDT/USD) and is not comparable to export errors.
- Macro series are low frequency; interpolation can fake information.
- Forecast-feeding stage creates error propagation; contemporaneous rate may be unavailable ex ante.
- Two RMSE values in the paper cast doubt on reproducibility.

## 8. Effort and deliverables
- ~8-10 days: macro/FX data gathering (3), stage-1 models (3), stage-2 integration (2), evaluation (2).
- Deliverables: FX dataset, stage-1 forecaster, covariate-augmented export results, small sensitivity table.

## 9. Confirm in the full text
- Authors, data source, frequency, period, train/test split.
- Full model list and the TimeDistributed MLP architecture; hyperparameters.
- Definition of the "proposed pipeline" and which RMSE (0.1984 vs 0.1900) is correct.
- Whether the exchange-rate regime changes were addressed.
