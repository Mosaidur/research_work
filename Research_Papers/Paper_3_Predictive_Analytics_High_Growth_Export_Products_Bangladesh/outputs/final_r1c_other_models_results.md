# Stage R1c: remaining models on the rich set (final ladder)

Source: Kaggle notebook `notebook92e433c5f9`, cell nb14 (`code/kaggle/nb14_r1_ladder.py`), job r1c, interactive session, 2026-12-10 (286 s). Kaggle files: `r1_runs_r1c.csv`, `r1_preds_r1c.csv.gz`. Not a saved version.

Design as in R1a/R1b: base label, expanding window, 7 test origins (2017 to 2023), rich feature set (52 columns). 5 seeds for the stochastic models (decision tree, MLP, gradient boosting, extra trees); k-NN and SVM are deterministic. Grids chosen on the latest earlier origin: tree depth 3/5/8; k = 30/80/150; SVM C = 0.3/1; MLP alpha 1e-3/1e-1; extra trees min leaf 3/10/30; gradient boosting fixed at depth 3. Lift = PR-AUC / prevalence, mean over origins.

## Results

| Model | Lift | SD across origins | PR-AUC | AUC | Precision@50 lift | NDCG@50 | Brier |
|---|---|---|---|---|---|---|---|
| F2 Gradient boosting | 1.132 | 0.075 | 0.265 | 0.541 | 1.233 | 0.294 | 0.192 |
| E4 MLP (32 units) | 1.100 | 0.051 | 0.256 | 0.532 | 1.110 | 0.258 | 0.196 |
| G1 Extra trees | 1.098 | 0.091 | 0.259 | 0.526 | 1.145 | 0.296 | 0.185 |
| E1 Decision tree | 1.044 | 0.055 | 0.244 | 0.503 | 1.285 | 0.279 | 0.213 |
| E3 SVM (RBF) | 1.043 | 0.072 | 0.242 | 0.509 | 0.980 | 0.254 | n/a (no probabilities) |
| E2 k-nearest neighbours | 1.031 | 0.090 | 0.243 | 0.502 | 1.022 | 0.262 | 0.188 |

## Reading

- These six models are weaker than the earlier ones. Gradient boosting (1.132) is the only one close to the linear and boosted models on the rich set (1.14 to 1.16). The MLP and extra trees reach about 1.10; the decision tree, SVM and k-NN are near chance (1.03 to 1.04, AUC about 0.50 to 0.51).
- This fits the picture so far: models that regularise strongly or average many shallow trees do slightly better than flexible local methods (k-NN, SVM) on a noisy label.
- The decision tree has a high precision@50 lift (1.285) but a near-chance AUC and the worst Brier score (0.213): its top-ranked products are not a reliable guide beyond a few leaves with many ties.
- Differences of this size (up to 0.1 in lift) are of the same order as the across-origin SD (0.05 to 0.09); the ordering within the weaker group is not reliable.

## R1 summary (rich set unless stated; lift over chance, 7 test origins)

| Group | Lift range |
|---|---|
| Rules A1 to A4 | 0.88 to 1.01 |
| Linear (logit, ridge, lasso) | 1.15 to 1.16 (pruned up to 1.168) |
| Boosted trees and random forest (XGBoost, LightGBM, CatBoost, RF) | 1.14 to 1.155 (pruned up to 1.169) |
| Gradient boosting (sklearn), MLP, extra trees | 1.10 to 1.13 |
| Decision tree, SVM, k-NN | 1.03 to 1.04 |

The group-B classical time-series models (not run yet) and the stacking and mixed-effects models (R3) are still to come. The best models are statistically indistinguishable from one another at this stage; stage R5 tests them against chance, against the rules and against each other.
