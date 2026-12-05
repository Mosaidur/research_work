# Implementation plan

## Goal
Identify which existing Bangladeshi export products raise the probability of new product exports using explainable tree models.

## Data mapping to EPB
- EPB: Bangladesh product exports by HS (FY2010-2026) -> Bangladesh row of the country-product matrix.
- Need external multi-country data (e.g. BACI/Comtrade) for training; EPB alone cannot reproduce the cross-country design.

## Preprocessing
1. Harmonize HS revisions.
2. Compute RCA, binarize.
3. Compute product complexity (ECI/PCI) for the correlation analysis.

## Method steps
1. Construct features: export basket vector at t; label: activation at t+k.
2. Temporal train/test split.
3. Train RF and XGBoost per target product (or multi-output).
4. Compare with co-occurrence/relatedness baseline.
5. Compute feature importances, validate with permutation nulls; compute SHAP.
6. Build explainer network; compute correlation of complexities.
7. Apply model to Bangladesh basket and list top candidate products.

## Validation
AUC, PR-AUC, precision@k, temporal split, null-model significance.

## Libraries
scikit-learn, xgboost, shap, networkx, pandas, economic-complexity packages (e.g. ecomplexity).

## Risks
- Requires external global dataset.
- Sparse positives for rare products.
- HS6 gives many models; start at HS4.

## Effort
About 3-4 weeks.

## What to confirm in full text
ABSTRACT-ONLY: exact journal title and DOI (verify on publisher page), dataset and years, product classification level, model hyperparameters, statistical validation procedure, baselines, and quartile on Scimago.
