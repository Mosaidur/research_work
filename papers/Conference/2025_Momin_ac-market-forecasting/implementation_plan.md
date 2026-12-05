# Implementation plan: Classical hybrid forecasting of the Bangladeshi AC market (Momin et al., IEOM 2025) on EPB exports

**Access basis: ABSTRACT ONLY.** Known: monthly AC production Jan 2013-Dec 2024; additive trend with multiplicative seasonality; ARIMA, ETS, STL+ARIMA, STL+ETS; 84:16 train/test split; best ETS(M,A,M) with MSE 13,860,263, RMSE 3,722.94, MAE 2,846.54, MAPE 33.86%; 5-year forecasts. STL parameters, ARIMA orders, selection criteria and diagnostics are not stated: [CONFIRM]. Non-export domain; used as a statistical baseline template.

## 1. Goal
Implement the paper's four statistical models as mandatory, honest baselines for EPB exports: ETS (with multiplicative seasonality), ARIMA, STL+ARIMA, STL+ETS, on seasonal product-by-destination series. Then show where ML/DL adds (or fails to add) value, which the paper does not test.

## 2. Data required and EPB mapping
- Monthly `value_usd` by `fiscal_month`/`fiscal_year` from FY2010-11 (~190 months), de-cumulated.
- Series: total; RMG chapters 61/62; top countries (US, DE, UK, FR, ES, IT, NL, CA, JP, IN, AU...); seasonal HS groups (e.g. 03 fish, 53 jute, 64 footwear, 42 leather); selected country x HS2 pairs.
- Seasonal period m = 12 in calendar months starting July; keep fiscal-month label for reporting only.

## 3. Preprocessing specific to this method
1. De-cumulate, repair negatives, regular grid; treat zeros as missing only if clearly missing months, else keep.
2. Check seasonality: plot decomposition, seasonal strength (STL), test additive vs multiplicative (variance vs level); multiplicative ETS requires strictly positive data, so use log transform or add a small offset, or fall back to additive on log scale.
3. Handle outliers/shocks (COVID FY2019-20/2020-21, Jul-Aug 2024): optionally intervention dummies (ARIMAX) or winsorise before STL; keep an unadjusted run too.
4. Keep series with >=48 positive months for model fitting.

## 4. Method implementation steps
1. Seasonal naive and naive baselines.
2. ETS: fit all valid error/trend/season combos, select by AICc; explicitly report ETS(M,A,M) fit; damped-trend variants.
3. ARIMA/SARIMA: auto-ARIMA with m=12, AICc, plus log-transformed variant; check residuals (Ljung-Box).
4. STL+ARIMA and STL+ETS: STL on log series (robust=True, seasonal window 7-13), forecast the seasonally adjusted component with ARIMA/ETS, re-add seasonal naive component.
5. Adopt the paper's 84:16 split as one scheme (about 160 train / 30 test months) and replicate its metrics (MSE, RMSE, MAE, MAPE).
6. Extend: rolling-origin evaluation; add MASE/WAPE; add ML/DL comparators (LightGBM, LSTM, PatchTST) as the paper lacks them.
7. Produce multi-year forecasts only as illustrative scenarios with prediction intervals.

## 5. Validation design
- Scheme A: single 84:16 chronological split (replicates the paper).
- Scheme B (primary): rolling origin with 12-month horizon, origins annually from FY2018-19; hold out last 2-3 FYs for final test.
- Metrics: RMSE, MAE, MAPE (only for non-zero series), MASE, sMAPE, WAPE; residual diagnostics; DM tests between models.

## 6. Libraries/tools
Python `statsforecast` (AutoETS, AutoARIMA, MSTL), statsmodels (STL, ETS, SARIMAX), pmdarima optional, pandas, matplotlib. R `forecast` as cross-check if desired.

## 7. Risks and limitations
- 190 months and multiple structural breaks; ETS/ARIMA parameters unstable across shocks.
- Multiplicative models fail on zero or negative values (common after de-cumulation).
- 84:16 split puts the test window over 2022-2026, a high-volatility regime; MAPE comparable only within-series.
- STL hybrids were worse in the paper's AC data; this may not generalise either way.

## 8. Effort estimate and deliverables
~4-6 days: seasonal diagnostics 1, model fits across series 2 (automated), evaluation 1, reporting 1-2.
Deliverables: baseline forecast table for all series, model-selection report (which ETS form wins), error tables under both schemes, decomposition plots.

## 9. Confirm in the full text
- STL settings, ARIMA/SARIMA orders, ETS selection criterion, handling of zero values.
- Exact split details and whether forecasts were validated beyond a single split.
- How hybrid components were combined and why STL variants underperformed.
- Definition of MAPE used and any diagnostic tests reported.
