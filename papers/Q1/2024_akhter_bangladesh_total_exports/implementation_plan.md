# Implementation plan: Akhter et al. (2024) - NARDL + Prophet/LSTM forecasting of Bangladesh total exports

**Access basis: ABSTRACT-ONLY.** Known: NARDL of oil price and inflation on total export volume (annual, ~1991-2021 per search summaries), Prophet vs LSTM, LSTM RMSE 1.88 (abstract), asymmetric long-/short-run signs. Unknown [FT]: data source, units, LSTM architecture and split, Prophet settings, NARDL lag orders, test statistics, RMSE scale.

## 1. Goal
(a) Replicate the paper's pipeline at national level as a sanity baseline on EPB annual/monthly totals; (b) show where disaggregation (country, HS) adds value using the same NARDL-feature idea and a wider model set.

## 2. Data required and mapping
- Total exports: sum of EPB country totals by fiscal year (FY2010-11 onward, only ~15 annual points - shorter than paper's ~30; supplement with BB/WDI total exports 1991-2021 for replication) and monthly totals (~180 points).
- Exogenous (external): Brent oil price (monthly/annual), CPI inflation (BBS/WDI), optional exchange rate.
- Disaggregated extension: country-level totals with partner-specific drivers.

## 3. Preprocessing specific to this method
1. Annual replication: log exports; unit-root tests (ADF/PP/KPSS) for ARDL integration order.
2. Partial sums of oil price changes (POS/NEG) and inflation changes.
3. LSTM: min-max scaling, supervised windows (lookback 3-5 for annual; 12-24 for monthly).
4. Prophet: dataframe ds/y; fiscal-year calendar, optional COVID holidays/changepoints.
5. Use calendar-to-fiscal alignment of oil/CPI (July-June averages).

## 4. Method steps
1. NARDL on annual data: UECM with lagged levels, POS/NEG oil terms, inflation; lag selection by AIC; bounds test; Wald tests for long/short-run symmetry; dynamic multipliers. Replicate sign pattern as a check [FT for specification].
2. Forecasting comparison: Prophet (yearly/trend settings; for monthly add yearly seasonality) vs LSTM (1-2 layers, 32-64 units) vs ARIMA/ETS/naive.
3. Extend: monthly total and then country-level series using LightGBM/XGBoost, GRU, Transformer (later phases); include NARDL-style asymmetric oil features and test with ablation.
4. Hyperparameters: LSTM units/epochs/lookback/dropout/lr; Prophet changepoint_prior_scale, seasonality mode; ARIMA orders; lag count in ARDL.
5. Report RMSE on original scale and on log scale to avoid comparing with the paper's unknown units.

## 5. Training/validation design
- Annual: expanding-window one-step-ahead with last 5-8 years as test; avoid a single split.
- Monthly: rolling origin horizons 1-12; final holdout latest FY.
- Metrics: RMSE, MAE, MASE, MAPE; DM tests; also report paper-style RMSE for comparability.

## 6. Libraries
statsmodels (ARDL/UECM), prophet, tensorflow/keras or PyTorch, pmdarima/statsforecast, lightgbm, pandas, shap.

## 7. Risks and limitations
- EPB has only ~15 annual points; NARDL with partial sums is badly over-parameterised there; use monthly/quarterly or longer external annual series.
- Single aggregate series with ~30 points makes LSTM > Prophet a fragile result; seed variance high.
- Oil price is a weak driver for RMG-dominant exports; asymmetry may be spurious.
- Unit/definition difference between "export volume" in paper and EPB value US$.

## 8. Effort and deliverables
- ~6-8 days: data (1.5), NARDL replication (2), Prophet/LSTM baselines (2), monthly/extension features (2), write-up (0.5).
- Deliverables: replication notebook, national baseline table, asymmetry-feature ablation, benchmark for later disaggregated models.

## 9. Confirm in the full text
- Data source, units and exact sample; LSTM architecture, train/test split, scaling.
- Prophet configuration; NARDL lag orders, bounds-test and symmetry-test statistics.
- Exact meaning of RMSE 1.88 (scale), figures for other metrics.
- Stated limitations/future scope (currently inferred).
