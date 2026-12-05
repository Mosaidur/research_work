# Implementation plan: Aloudah et al. (2025) - AI-powered forecasting of Saudi non-oil exports

**Access basis: ABSTRACT-ONLY** (publisher full text 403). Known: LSTM, Transformer variants, TFT with GDP, RF, XGBoost, AdaBoost, stacking/blending with XGBoost meta-learner; best Transformer MAPE 0.73%, blending 1.23%, TFT+GDP 5.48%; lags 1, 2, 3, 10 important; SHAP/PDP. Unknown [FT]: data frequency/period/size, split, lag construction, hyperparameters, Transformer layout, scaling.

## 1. Goal
Reuse the model line-up (LSTM, Transformer, TFT, RF/XGBoost/AdaBoost, blending ensemble) as the benchmark set on EPB country x HS monthly data, with rolling-origin validation, SHAP/PDP lag analysis, and a test of whether partner macro variables help at disaggregated level.

## 2. Data required and EPB mapping
- Target: monthly US$ exports by (country, HS2/HS4), plus aggregates (total, RMG, non-RMG as analogue to non-oil).
- Exogenous: partner GDP (annual/quarterly interpolated), BDT/USD, oil price; known-future covariates for TFT: fiscal-month, year-month index, policy dummies (LDC graduation, COVID).
- Static covariates: country, HS chapter, region (embeddings).

## 3. Preprocessing specific to this method
1. De-cumulate; log1p; per-series scaling (train-only) or global scaling with series id.
2. Lag features lags 1-12 and 24 (to test lag-10-like effects); rolling means; calendar features.
3. Windowing for sequence models: encoder length 24, decoder length 12 (our choice).
4. Drop/aggregate series with excessive zeros; keep track of series count by density class.
5. Blending data: hold-out validation block per origin for fitting the meta-learner.

## 4. Method steps
1. Baselines: seasonal naive, ETS, ARIMA.
2. Tree models: Random Forest, XGBoost, AdaBoost with lag features (global model across series).
3. LSTM: 1-2 layers, 64-128 units, dropout; global across series with embeddings.
4. Transformer: encoder (and variant with more attention heads, as the paper's best); positional encodings; d_model 64-128, heads 4-8, layers 2-3; PatchTST-style tokenisation as an extension.
5. TFT (pytorch-forecasting or Darts) with GDP as covariate and static embeddings.
6. Blending ensemble: RF + XGB + AdaBoost predictions on validation block -> XGBoost meta-learner; also stacking variant.
7. Explainability: SHAP for tree/blending, PDP for lags; permutation importance for sequence models.
8. Hyperparameters: Optuna over depth/lr/n_estimators (trees), heads/layers/d_model/dropout/lr (Transformer), encoder length.
9. Probabilistic extension (quantile loss in TFT) - listed in paper_info as our contribution.

## 5. Training/validation design
- Rolling-origin expanding window, 4-6 origins, horizons 1/3/6/12; final holdout latest complete FY. No single split.
- Metrics: MAPE (for comparability on aggregate), MASE, RMSE, WAPE, pinball for quantiles; DM / MCB tests; report by aggregation level and density class.
- Compare our aggregate MAPE with the 0.73%-1.23% range only with caveats on series length and volatility.

## 6. Libraries
pandas, numpy, scikit-learn, xgboost, lightgbm, torch, pytorch-forecasting or darts, neuralforecast, shap, optuna, statsforecast.

## 7. Risks and limitations
- Abstract gives no data/split detail; MAPE values may reflect single-split/smooth aggregate and may not transfer.
- Transformers need many series/time points; EPB monthly history is ~180 points per series, though pooled across thousands of series.
- Lag-10 importance may be data artefact; check against fiscal-seasonality (lag 12).
- GDP interpolation, mismatched frequencies; zero-heavy HS6 series inflate MAPE.

## 8. Effort and deliverables
- ~12-16 days: features (2), tree/blend (3), LSTM/Transformer/TFT (5), SHAP and tuning (3), evaluation and write-up (3).
- Deliverables: benchmark code and results table across models/levels/horizons, SHAP and PDP figures, covariate ablation.

## 9. Confirm in the full text
- Data period/frequency and size; train/validation/test split; scaling.
- Exact Transformer/TFT configurations, lag construction, hyperparameters, blending protocol.
- Whether MAPE values come from a single split and how many test points.
- GDP integration details and why TFT performed worse.
