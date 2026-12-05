# Implementation plan: Albora, Pietronero, Tacchella, Zaccaria (2023) - Product progression (ML for forecasting industrial upgrading)

**Access basis: ABSTRACT-ONLY.** Known: country-product RCA activation as target, tree-based models best, country-held-out CV best, beats autocorrelation baseline. Unknown [FT]: database, HS level, years, RCA threshold, feature definitions, hyperparameters, metrics, XGBoost/RF details beyond a search snippet.

## 1. Goal
Predict which HS products Bangladesh will newly export competitively (RCA activation) and by which destination, using relatedness-style features, and link to diversification potential.

## 2. Data required and mapping
- EPB covers only Bangladesh as exporter. RCA needs world export totals per product (Comtrade/OEC/BACI) - external data required. Alternative within EPB: activation defined as export > US$ threshold or share-of-basket threshold (our deviation).
- Country-held-out CV (the paper's best setup) requires many countries' country-product matrices: BACI/Comtrade HS6 annual for ~200 countries, 2010-2024.
- EPB role: Bangladesh product-level truth for temporal holdout 2023-2025, plus destination-level activation (country x HS6 > 0).
- Time resolution: annual (fiscal year), HS6 (or HS4 for stability).

## 3. Preprocessing specific to this method
1. Compute RCA_cp = (X_cp/X_c)/(X_p/X); binary M_cp = RCA >= 1 (alt: 0.25-1 thresholds sensitivity).
2. Use fixed HS vintage (HS2012 or HS2017) with concordance for earlier/later years.
3. Build features per (c,p,t): own-product history of M, RCA lags, density (relatedness-weighted share of related products active), product proximity matrix computed from co-occurrence (training years only), country diversification/complexity (ECI), product ubiquity/PCI.
4. Label: M_cp(t+k), k = 3 or 5 years (our choice; [FT] paper horizon); restrict to products inactive at t.
5. Class imbalance handling (activation is rare).

## 4. Method steps
1. Baselines: autocorrelation/persistence (own past activation), density/relatedness predictor, logistic regression.
2. Models: Random Forest, XGBoost/LightGBM classifiers on features above; optionally also an MLP.
3. CV modes: (a) random country-year CV, (b) country-held-out (train without target country) - paper's best [FT], (c) temporal holdout for Bangladesh.
4. Outputs: probability of activation per product; rank products by probability x market size; for destinations, repeat with country x HS (partner demand features).
5. Hyperparameters: n_estimators, max_depth, learning rate, subsample, class weights, RCA threshold, forecast horizon.
6. Combine with value forecasts: expected value = P(activation) x conditional forecast (from another paper's models).

## 5. Training/validation design
- Strict time cut: features from years <= t, labels at t+k; no use of future proximity matrix.
- Metrics: ROC-AUC, PR-AUC (imbalance), precision@k, top-k hit rate for Bangladesh holdout 2023-2025.

## 6. Libraries
pandas, numpy, scikit-learn, xgboost/lightgbm, shap, networkx, ecomplexity (optional), scipy; data: pyBACI/Comtrade API.

## 7. Risks and limitations
- External global data dependency (RCA denominators); EPB alone cannot reproduce country-held-out CV.
- Bangladesh is concentrated: very few activations in test period -> low statistical power.
- HS revisions and the Jul-Aug 2024 disruption in the test window.
- Value threshold vs RCA definitions may differ from paper.

## 8. Effort and deliverables
- ~12-15 days: global dataset acquisition (3), RCA/features (3), models and CV schemes (4), Bangladesh evaluation and ranking (3), buffer (2).
- Deliverables: activation dataset, classifier pipeline, ranked list of candidate products, precision@k table.

## 9. Confirm in the full text
- Dataset, HS level, years, RCA threshold, forecast horizon.
- Feature set and relatedness definitions; autocorrelation baseline formula.
- Hyperparameters, CV implementation, metric values.
- Which tree models exactly, and any non-tree competitors (full list not accessed).
