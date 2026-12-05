# Implementation plan: Khiem et al. (2022) - Super learner for Vietnamese shrimp export price to the US using competitor information

**Access basis: PARTIAL FULL TEXT** (PMC, first ~100k of ~153k characters). Base-learner list, meta-learner, horizons (3/6/9/12), 75/25 split, 13 predictors, MAPE results are from paper_info. Hyperparameter grids, forward-selection details and feature definitions beyond that are [FT].

## 1. Goal
Adapt the competitor-aware super learner to Bangladesh: predict monthly export value/unit value for key HS products (RMG chapters 61/62, plus shrimp HS0306, jute, leather) to key destinations, using competitor-country information, at 3/6/9/12-month horizons.

## 2. Data required and EPB mapping
- Target: EPB monthly US$ by (country, HS4/HS6). Price is not available in EPB (value only; quantity absent from our parsed fields) - target = value (US$), or unit value if quantity columns exist [verify in raw files].
- Competitor data (external, not EPB): India, Vietnam, China, Pakistan, Cambodia export values/prices to the same destination by HS (UN Comtrade monthly via mirror imports from US/EU/UK customs; USITC/Eurostat).
- Macro/event variables analogous to WTO membership/disease: LDC graduation dummy, EU GSP/EBA status, US tariff events, COVID dummy, BDT/USD rate.

## 3. Preprocessing specific to this method
1. De-cumulate EPB to monthly; log transform of target.
2. Build competitor-gap features: Bangladesh value minus/ratio to each competitor, lags 1-12.
3. Create target at horizon h by shifting (direct strategy: one model per h in {3,6,9,12}).
4. Align monthly dates (fiscal-month feature added), impute missing competitor months by linear interpolation within short gaps only.
5. Scaling for k-NN, SVR, MLP, lasso (fit scaler on training only).

## 4. Method steps
1. Base learners as in paper: linear regression, lasso, ridge, elastic net, k-NN, SVR, decision tree, random forest, gradient boosting, MLP (scikit-learn).
2. Super learner: out-of-fold predictions via time-aware CV; forward selection of base learners; extra-trees meta-learner on selected predictions. [FT: exact forward-selection criterion, CV folds]
3. Train one super learner per (series group, horizon); begin with 5-10 key product x destination pairs, then scale to a global model with product/country as categorical features.
4. Hyperparameters: alpha (lasso/ridge/enet), k, SVR C/epsilon, tree depth/min leaf, n_estimators, learning rate, MLP layers, meta-learner trees and depth.
5. SHAP (TreeExplainer on meta/base models or KernelExplainer on stack) to rank competitor gaps vs policy variables.
6. Baselines: seasonal naive, ARIMA, best single base learner (lasso reported best in paper), unweighted average of base learners.

## 5. Training/validation design
- Replace paper's single 75/25 split with rolling-origin expanding window; inner CV for stacking must be forward-chaining (TimeSeriesSplit), never shuffled.
- Metrics: MAPE (paper), plus MASE, RMSE, WAPE (MAPE unstable at low values); Diebold-Mariano tests.

## 6. Libraries
scikit-learn (StackingRegressor or custom OOF stacking), lightgbm/xgboost optional, shap, pandas, statsmodels, optuna, comtrade API client (requests).

## 7. Risks and limitations
- EPB has no price; value forecasts conflate price and volume - weaker analogue to the paper's price target.
- Competitor mirror data availability, lags and HS mismatch with EPB.
- 1995-2019 sample (~290 months) in paper vs ~180 months here; multicollinearity among competitor prices.
- Paper's MAPE (about 1%) may reflect autocorrelated price level and single split; unlikely to transfer to volatile value series.
- Paper has table/text inconsistencies on linear regression MAPE.

## 8. Effort and deliverables
- ~10-12 days: competitor data collection (4), feature build (2), super learner (3), SHAP and validation (2), buffer (1).
- Deliverables: competitor-feature dataset, stacked-model code, horizon-wise accuracy table, SHAP plots.

## 9. Confirm in the full text
- Forward-selection procedure and CV folds used for stacking; hyperparameter tuning method.
- Definition of "competitive information" features and their lags.
- Remaining ~50k characters: limitations, SHAP details, correct linear-regression MAPE.
- Whether series were stationary-transformed.
