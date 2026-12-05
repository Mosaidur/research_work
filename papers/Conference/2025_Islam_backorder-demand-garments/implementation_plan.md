# Implementation plan: Backorder prediction and risk-aware demand forecasting, garments (Islam et al., IEOM 2025) on EPB exports

**Access basis: ABSTRACT ONLY.** Known: 7 ML models (XGBoost, ANN, Random Forest, MLP, CatBoost, AdaBoost, LightGBM) for backorder classification; risk tiers high/medium/low; demand forecasting for higher-risk groups with three models; inventory-status indicator; +/-10% and +/-20% demand sensitivity; metrics accuracy, precision, MAE, MAPE, RMSE. Which three forecasting models, features, dataset size and risk-tier thresholds are not stated: [CONFIRM]. Backorders do not exist in EPB data, so this is a design analogue, not a replication.

## 1. Goal
Reuse its structure: (a) a tree-ensemble line-up for export-value forecasting by country/HS, (b) volatility-regime-dependent model selection (stable vs volatile), and (c) +/-10/20% shock sensitivity tests on forecasts. Translate "backorder risk" into an "export-shortfall risk" tier.

## 2. Data required and EPB mapping
- Target: monthly `value_usd` per `country_iso2 x HS2/HS4`; derived risk label from volatility/decline (e.g. coefficient of variation, share of months below trailing-12 mean), not from observed backorders.
- Features: lags 1-12, rolling mean/std, YoY growth, fiscal-month, partner share, HS chapter, shock dummies (COVID FY2019-20/2020-21, 2024 unrest).
- No inventory data exists; the "inventory-status indicator" analogue may be a capacity proxy such as a trailing-peak ratio.

## 3. Preprocessing specific to this method
1. De-cumulate monthly values; negatives flagged.
2. Compute per-series volatility metrics on training data only (CV, rolling std of log growth, intermittency ratio) and assign tiers by terciles; freeze thresholds before test.
3. Build lag/rolling feature table for a global tabular model; log1p target.
4. Encode country and HS as categorical (CatBoost native, others target/ordinal encoding).
5. Class balance of tiers checked; use stratification by series, not by row.

## 4. Method implementation steps
1. Tier classifier (analogue of backorder prediction): train XGBoost, RF, LightGBM, CatBoost, AdaBoost, MLP/ANN on "next-quarter shortfall" label; report accuracy/precision.
2. Regression stage: for high- and medium-volatility groups, forecast value with XGBoost, RF, LightGBM (and CatBoost); stable group also with ETS.
3. Hyperparameters: modest grids (trees 200-800, depth 3-8, lr 0.03-0.1, leaves 15-63), tuned on one validation FY.
4. Regime test: compare model ranking on stable vs volatile segments; check the abstract's pattern (tree models good when stable, LightGBM when volatile) as hypothesis, not assumption.
5. Sensitivity: perturb input lags/demand covariates by +/-10% and +/-20%, record change in MAE/MAPE and tier flips.
6. Baselines: seasonal naive, ETS, SARIMA; one DL baseline (LSTM) optional.
7. SHAP for feature importance by regime.

## 5. Validation design
- Time-based split: train through FY2020-21, validate FY2021-22, test FY2022-23 to latest; rolling-origin with 12-month horizon (direct multi-step, one model per horizon or horizon as feature).
- Metrics: MAE, RMSE, MAPE (zero-guarded; prefer WAPE/MASE), plus accuracy/precision for tier classification.
- Group results by tier and by shock windows; paired DM tests across models.

## 6. Libraries/tools
Python, scikit-learn, XGBoost, LightGBM, CatBoost, PyTorch/Keras (MLP/ANN), statsforecast, shap, pandas.

## 7. Risks and limitations
- No backorder ground truth; risk tiers are constructed, so classification results are not comparable with the paper.
- Look-ahead leakage from volatility labels if computed on full history.
- Intermittent HS6 lines inflate MAPE.
- Garment-firm dataset differs from national export aggregates; transfer of "which model wins" is uncertain.

## 8. Effort estimate and deliverables
~7-9 days: feature/tier construction 2, models + tuning 3, sensitivity + regime analysis 2, write-up 1-2.
Deliverables: tier table per series, model comparison by regime, sensitivity plots, SHAP summary.

## 9. Confirm in the full text
- The three forecasting models, feature list, dataset size and time span; tier definition and thresholds.
- Train/test protocol, hyperparameter settings, numeric metrics.
- How sensitivity was applied (to inputs or to demand) and the inventory indicator definition.
- Class imbalance handling and whether any time-based split was used.
