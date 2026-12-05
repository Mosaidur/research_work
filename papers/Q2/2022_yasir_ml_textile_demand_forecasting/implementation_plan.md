# Implementation plan: Yasir et al. (2022/2024), ML demand forecasting with endogenous and exogenous indicators (textile)

**Evidence status: ABSTRACT-ONLY access** (repository summary). Known: daily production/demand of one apparel firm (May 2021 to Jan 2022), models linear regression, SVR, LSTM; adding exchange rate and interest rate lowered SVR/LSTM errors. Not known: feature windows, hyperparameters, split, error numbers, exact country. Items marked [FULL-TEXT] need confirmation. The dataset is firm-level daily, not national exports, so only the design pattern (with vs without macro covariates) transfers.

## 1. Goal of adapting this paper
- Test whether macro exogenous indicators (USD/BDT, partner currencies, interest rate) reduce forecast error for EPB country x HS exports, comparing LR, SVR and LSTM with GBM and statistical baselines.
- Estimate exchange-rate sensitivity by destination.

## 2. Data required and mapping to EPB fields
- EPB: country_iso2, hs_code (focus HS61, HS62, HS63, plus top-20 HS4), fiscal-month, value_usd -> target y(c,h,t); lagged y as endogenous features (analogue of the paper's endogenous process indicators).
- External monthly: USD/BDT (Bangladesh Bank), partner-currency vs USD (FRED/IMF), policy/lending interest rate (Bangladesh Bank), optionally partner industrial production or CPI.
- Alignment: calendar month -> fiscal month index (July = 1); external series lagged by >=1 month to avoid look-ahead.

## 3. Preprocessing specific to this method
1. Monthly de-cumulated panel, log1p target; restrict to series with enough nonzero months (e.g. >=60% nonzero) for SVR/LSTM.
2. Standardise features (StandardScaler fit on train only) -- essential for SVR and LSTM.
3. Create endogenous features: lags 1,2,3,6,12, rolling mean 3/6/12, fiscal-month sin/cos.
4. Create exogenous features: levels and log-changes of exchange and interest rates, lagged 1-3 months; real effective exchange rate optional.
5. Supervised windowing for LSTM: input window 12 months, horizon 1 and 3/6/12 (direct strategy).

## 4. Method/model implementation steps
1. Baselines: seasonal naive, ETS, SARIMA.
2. Linear regression (ridge for stability) with lags only vs lags + exogenous.
3. SVR (RBF kernel): grid on C in {1,10,100}, epsilon in {0.01,0.1}, gamma {scale, 0.01}; one model per aggregation level (pooled with country/HS embeddings or one-hot top-N), or one per major series.
4. LSTM: 1-2 layers, 32-64 units, dropout 0.2, Adam, early stopping on a validation block; inputs = window of endogenous + exogenous; output = next-h log values. Pooled across series with series-id embedding.
5. Add LightGBM as the extra benchmark proposed in paper_info.md.
6. Ablation: endogenous only vs + exchange rate vs + interest rate vs both; report delta error per model, mirroring the paper's design.
7. Sensitivity: SHAP/permutation importance for exchange-rate features by destination group.

## 5. Validation design
- Rolling-origin by fiscal year (e.g. train FY11-FY20, test FY21; expand), final holdout latest full FY; no random split.
- Metrics: RMSE, MAE, MASE, WAPE (avoid MAPE with zeros); DM test between with/without exogenous variants.
- Leakage check: exogenous values known at forecast origin only; use forecasted/assumed paths for scenario horizons and report the oracle vs realistic gap.

## 6. Libraries/tools
- Python: scikit-learn (SVR, Ridge), PyTorch or TensorFlow/Keras (LSTM), lightgbm, statsmodels, shap, pandas.

## 7. Risks and data limitations
- Firm-level daily data vs national monthly: effect sizes will not transfer; only ~190 monthly points per series at best.
- Exchange rate is managed/crawling in Bangladesh; low variation, may give weak signal; collinearity with trend.
- LSTM instability on short series; many sparse HS6 lines.
- Cumulative-to-monthly differencing noise propagates into targets.

## 8. Effort estimate and deliverables
- 8 to 10 days: covariate collection 2d; feature pipeline 2d; models 3d; ablation/SHAP 1-2d; write-up 1d.
- Deliverables: feature table, trained-model scripts, ablation table (with/without macro), importance plots.

## 9. What to confirm in the full text
- Country and firm context, sample size, train/test split, and horizon.
- Exact exogenous variables, lag structure and how they were aligned to daily data.
- Hyperparameters (SVR kernel/C, LSTM layers/units/epochs) and reported RMSE/MAE gains.
- Whether endogenous variables were used in all models, and how missing/outliers were handled.
- Scimago quartile.
