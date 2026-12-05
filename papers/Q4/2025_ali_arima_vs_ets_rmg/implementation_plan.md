# Implementation plan: Ali, Sadia & Khanam (2025), ARIMA vs ETS for RMG export forecasting

**Evidence status: ABSTRACT-ONLY access** (BanglaJOL). The abstract supplies unusually concrete details: annual RMG exports 1983-2023 (BGMEA); train 1983-2015, test 2016-2023; log transform; auto.arima and ets in R; ARIMA(2,2,0) vs ETS(A,Ad,N); MAPE 8.47% (ETS) vs 19.74% (ARIMA), RMSE 3794.72 vs 8334.12; DM test favours ETS at the 15% level; forecasts for 2024-2028. Not known: units, exact transformation handling, DM loss/horizon. Items marked [FULL-TEXT] need confirmation.

## 1. Goal of adapting this paper
- Reproduce the ARIMA vs ETS comparison on aggregate RMG and extend to monthly, country-wise and HS-level EPB series as the statistical baseline layer, using the DM test.
- Provide the benchmark against which ML/DL models are judged.

## 2. Data required and mapping to EPB fields
- EPB: RMG (HS61+62+63) and total exports, annual FY and monthly, value_usd; country-wise and HS2 series.
- Replication series: annual RMG 1983-2023 from BGMEA (external; EPB only covers FY2010-11 onward). Need FY alignment (July-June).
- No exogenous variables (paper has none).

## 3. Preprocessing specific to this method
1. Aggregate EPB to FY (complete years); for monthly use de-cumulated series with fiscal-month seasonality.
2. Log-transform (or Box-Cox lambda via guerrero) with bias-adjusted back-transformation.
3. Stationarity checks: ADF/KPSS and ndiffs/nsdiffs; unit-root evidence to justify d=2 in the reported ARIMA(2,2,0).
4. Series filtering: keep series with adequate length and non-zero share; fallback to aggregates for sparse HS6.

## 4. Method/model implementation steps
1. Replicate: annual BGMEA series, split 1983-2015 / 2016-2023, fit auto.arima (AICc stepwise off, approximation off) and ets (ets(model="ZZZ")); confirm orders ARIMA(2,2,0) and ETS(A,Ad,N) on log data.
2. Forecast h=1..8 and 2024-2028; compare MAPE, RMSE, MAE, MASE.
3. DM test (dm.test with h-step, power 1 and 2, small-sample HLN) and report p-values across significance levels (note the 15% level in paper).
4. Extension: apply to monthly aggregate (SARIMA/ETS with seasonal terms, TBATS), country-level (top 20) and HS2-level (top 20) series; use statsforecast AutoARIMA, AutoETS, SeasonalNaive, Theta.
5. Combine with simple forecast combination (ETS+ARIMA mean) and as inputs for hybrids (ARIMA residual into ML).
6. Use outputs as baseline table for all other models in the project.

## 5. Validation design
- Replication split exactly as in paper; extension with rolling-origin by FY (min train 8 FY; horizons 1-3), 12-month horizons for monthly.
- Metrics: MAPE (where no zeros), RMSE, MASE, WAPE; DM tests with Holm adjustment across many series; coverage of 80/95% prediction intervals.
- Residual diagnostics: Ljung-Box, normality.

## 6. Libraries/tools
- R: forecast (auto.arima, ets, dm.test), tseries, fpp3. Python: statsforecast, statsmodels, pmdarima, sktime.

## 7. Risks and data limitations
- Annual 41-point series gives weak statistical power; DM significance only at 15% suggests fragile ranking.
- ARIMA with d=2 on log data can explode over long horizons; use damped/trend checks.
- EPB-only history is too short for annual models; need BGMEA series for the replication.
- Many HS/country series are intermittent; ARIMA/ETS assumptions fail.

## 8. Effort estimate and deliverables
- 3 to 5 days: replication 1d; monthly/country/HS extension 2d; DM matrix and summary 1d; write-up 0.5-1d.
- Deliverables: baseline forecasts for all selected series, accuracy table, DM test results, reusable baseline module.

## 9. What to confirm in the full text
- Units/deflation of the RMG series and exact BGMEA table used.
- Back-transformation after log; horizon and loss function in the DM test; reported intervals.
- Hyperparameters/stepwise settings of auto.arima; model diagnostics.
- Forecast values 2024-2028 for comparison with actuals.
- Indexing status (Q4/unindexed unverified).
