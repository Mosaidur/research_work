# Implementation plan: Wahidah et al. (2024), Indonesia's export value, hybrid ARIMAX-NN

**Evidence status: ABSTRACT-ONLY access** (PDF could not be parsed). Known: two-step hybrid (time-series regression first, then ARIMAX combined with a neural network for nonlinearity); selected model ARIMAX([1,5,12],1,0)-NN with one neuron, chosen by MAPE. Unknown: dataset, exogenous variables, NN architecture/training details, error values, comparison models (ARIMA-LSTM mentioned only in a secondary summary). Items marked [FULL-TEXT] need confirmation.

## 1. Goal of adapting this paper
- Implement the ARIMAX-NN hybrid for Bangladesh aggregate exports and top HS chapters/country groups, benchmarked against LSTM, ETS, SARIMA, and GBM.
- Test exogenous variables suited to Bangladesh (exchange rate, partner demand).

## 2. Data required and mapping to EPB fields
- EPB: monthly total exports and top HS2 chapters (HS61, 62, 63, 03, 42, 52, 53, ...) and top 10 destinations, value_usd.
- Exogenous (monthly): USD/BDT, partner industrial production/import demand (EU, US), oil price, COVID/2024 dummies, fiscal-month dummies; the paper's actual exogenous set is [FULL-TEXT].
- Time index: fiscal-month with calendar month for external merges.

## 3. Preprocessing specific to this method
1. Monthly de-cumulated series; transform (log; first difference d=1 as in the selected model).
2. Check stationarity after differencing (ADF/KPSS); identify significant lags via ACF/PACF, allowing the non-contiguous lag set (e.g. lags 1,5,12) as in the reported model.
3. Scale residuals/inputs to [0,1] or standardise for the NN stage (fit on training only).
4. Create exogenous matrix, lagged to be known at forecast origin.

## 4. Method/model implementation steps
1. Step 1 (linear): time-series regression of y on exogenous variables and trend/seasonal dummies (OLS) to remove deterministic/regression component.
2. Step 2: ARIMAX on the regression residual or on y with exogenous regressors; search over p/q subsets including seasonal lag 12, d=1; choose by AIC and residual whiteness (Ljung-Box).
3. Step 3 (nonlinear): feed the ARIMAX residuals (lagged windows of 1,5,12 or identified significant lags) into a feed-forward NN: hidden neurons grid {1,2,3,5,8,10}, tanh/ReLU, Adam, early stopping, 20-30 random seeds averaged.
4. Final forecast = linear ARIMAX forecast + NN-forecast of residual (Zhang hybrid); recursive multi-step or direct h=1,3,6,12.
5. Benchmarks: SARIMAX, ARIMAX alone, NN alone, LSTM, ARIMAX-LSTM hybrid, LightGBM, ETS, seasonal naive.
6. Apply to (i) aggregate exports, (ii) top-10 HS2, (iii) top-10 destinations; summarise per-series model choice rates.

## 5. Validation design
- Time-based split: train ~ Jul 2011 to FY2021, validation FY2022, test FY2023-FY2025; additionally rolling-origin 12-month forecasts.
- Metrics: MAPE as in the paper (check zeros), plus RMSE, MASE, WAPE; DM test hybrid vs ARIMAX; seed variability reported.
- Diagnostics: Ljung-Box on residuals before/after NN stage; check for overfitting via train-test gap.

## 6. Libraries/tools
- Python: statsmodels (SARIMAX), pmdarima, scikit-learn (MLPRegressor) or PyTorch/Keras, statsforecast, pandas. R: forecast (nnetar, Arima with xreg), tseries.

## 7. Risks and data limitations
- Full methodology unknown: ARIMAX-NN stages may be organised differently from the Zhang hybrid assumed here [FULL-TEXT].
- Very small NN (one neuron) suggests limited nonlinearity; hybrid gains may be negligible on noisy HS-level series.
- Exogenous variable forecasts needed for out-of-sample; leakage risk if realised values are used.
- Computation for many HS x country series; sparse series unsuitable.

## 8. Effort estimate and deliverables
- 6 to 8 days: data/exogenous 2d; ARIMAX pipeline 2d; NN residual stage 1-2d; benchmarks 1-2d; write-up 1d.
- Deliverables: hybrid implementation module, forecast tables per series, comparison metrics, model-selection summary.

## 9. What to confirm in the full text
- Dataset (period, frequency, source) and exogenous variables used.
- Exact two-step hybrid structure and NN configuration (activation, training algorithm, input lags).
- MAPE values and competing models; exact lag notation meaning for ARIMAX([1,5,12],1,0).
- Out-of-sample horizon and train/test split.
- Scimago quartile (Q3 claimed).
