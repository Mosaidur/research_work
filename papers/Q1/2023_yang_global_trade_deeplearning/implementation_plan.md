# Implementation plan: Yang, Lee, Chang (2023) - Export- and import-based economic models for predicting global trade with deep learning

**Access basis: ABSTRACT/SNIPPET-ONLY** (Crossref abstract field empty; snippets only). Known: DL models for export- and import-based economic models, ensemble, ten major countries. Unknown [FT]: DL architectures, input variables, frequency, period, ensemble method, metrics, results.

## 1. Goal
Test whether import-side information (especially intermediate-input imports) improves deep-learning forecasts of Bangladesh exports, and whether an ensemble across DL models beats single models, at country x HS level.

## 2. Data required and mapping
- Target: EPB monthly US$ by country and HS2/HS4 (RMG chapters 61/62/63 first).
- Import side (external; EPB has none): Bangladesh imports by HS (cotton HS52, yarn 54/55, fabrics 52-60, accessories, machinery) from Bangladesh Bank/NBR or Comtrade monthly/annual; global partner import demand from Comtrade.
- Mapping: HS52-60 imports (lagged 3-9 months) as backward-linkage features for HS61-62 exports.
- Optional other economy variables: BDT/USD, oil price, partner GDP (monthly proxies).

## 3. Preprocessing specific to this method
1. De-cumulate EPB; log transform; align import series monthly and shift by availability lag.
2. Standardise features (train-only statistics); build multivariate windows (L = 12/24, H up to 12).
3. Stationarity (differencing) check and cross-correlation analysis between imports and exports to choose lags.
4. Define two feature sets mimicking "export-based" (own export history + exogenous) and "import-based" (import variables as primary drivers) models [FT: real definition].

## 4. Method steps
1. Baselines: seasonal naive, ARIMA/ARIMAX, LightGBM with lags.
2. DL models: LSTM, GRU, 1D-CNN, and optionally a Transformer encoder (the paper's exact set is [FT]); train global models on multivariate windows.
3. Variants: (i) exports only, (ii) imports only, (iii) both.
4. Ensemble: simple mean, inverse-error weighted, and stacked (ridge meta-learner) of DL models (paper's ensemble approach [FT]).
5. Hyperparameters: lookback, hidden size, layers, dropout, learning rate, batch size, ensemble weights, import lag set.
6. Analysis: lead-lag importance via permutation importance/SHAP; test of improvement from import features.

## 5. Training/validation design
- Rolling-origin expanding window; early stopping on last 12 months of each train window; final holdout latest complete FY.
- Metrics: RMSE, MAE, MASE, WAPE; DM test; report by destination group and HS2.

## 6. Libraries
pandas, numpy, scikit-learn, PyTorch (or Keras), statsmodels, lightgbm, shap, optuna.

## 7. Risks and limitations
- Cannot reproduce exactly: architectures/data undisclosed in available text.
- Import data granularity/availability (monthly by HS) is uncertain and ends up the bottleneck.
- Bangladesh import-export link is strongest for RMG (bonded warehouse imports) but timing varies; some inputs are imported duty-free and not tracked in NBR customs.
- DL on short monthly history; seed variance.

## 8. Effort and deliverables
- ~9-12 days: import data acquisition (4), features and baselines (2), DL models (3), ensemble and ablations (2), buffer (1).
- Deliverables: backward-linkage dataset, DL ensemble code, ablation table (with/without imports), lead-lag figure.

## 9. Confirm in the full text
- All models, input variables, how "export-based" vs "import-based" models differ.
- Ensemble construction, frequency, period, countries, split.
- Metrics and quantitative results before any numeric comparison.
- Quartile status via Scimago.
