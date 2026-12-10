# Stage R1b: tree ensembles on three feature sets (final ladder)

Source: Kaggle notebook `notebook92e433c5f9`, cell nb14 (`code/kaggle/nb14_r1_ladder.py`), job r1b, interactive session, 2026-12-10 (372 s). Kaggle files: `r1_runs_r1b.csv`, `r1_preds_r1b.csv.gz`. Not a saved version.

Design as in R1a: base label (horizon 2, 20%, US$100k, never below base); expanding window; 7 test origins (2017 to 2023); 5 seeds per model, scores averaged over seeds within each origin; hyperparameters chosen on the latest earlier origin only (random forest depth 4/8/12; XGBoost depth 2/3/5; LightGBM leaves 4/8/16/31; CatBoost depth 3/4/6). Lift = PR-AUC / prevalence; mean over origins. Sets: base (30), rich (52), pruned (49).

## Results

| Model | Set | Lift | SD across origins | PR-AUC | AUC | Precision@50 lift | NDCG@50 | Brier |
|---|---|---|---|---|---|---|---|---|
| G2 CatBoost | pruned | 1.169 | 0.067 | 0.275 | 0.554 | 1.296 | 0.317 | 0.185 |
| F3 XGBoost | pruned | 1.162 | 0.081 | 0.274 | 0.546 | 1.301 | 0.330 | 0.190 |
| F4 LightGBM | pruned | 1.161 | 0.078 | 0.273 | 0.549 | 1.274 | 0.321 | 0.190 |
| G2 CatBoost | rich | 1.155 | 0.077 | 0.272 | 0.545 | 1.297 | 0.320 | 0.187 |
| F1 Random forest | pruned | 1.148 | 0.079 | 0.269 | 0.551 | 1.243 | 0.305 | 0.183 |
| F4 LightGBM | rich | 1.144 | 0.081 | 0.269 | 0.537 | 1.270 | 0.324 | 0.193 |
| F3 XGBoost | rich | 1.142 | 0.064 | 0.268 | 0.540 | 1.313 | 0.311 | 0.193 |
| F3 XGBoost | base | 1.140 | 0.091 | 0.267 | 0.539 | 1.258 | 0.299 | 0.195 |
| F1 Random forest | rich | 1.138 | 0.086 | 0.267 | 0.547 | 1.270 | 0.303 | 0.185 |
| G2 CatBoost | base | 1.126 | 0.078 | 0.263 | 0.538 | 1.204 | 0.289 | 0.189 |
| F4 LightGBM | base | 1.108 | 0.090 | 0.260 | 0.532 | 1.143 | 0.275 | 0.198 |
| F1 Random forest | base | 1.089 | 0.122 | 0.255 | 0.535 | 0.996 | 0.225 | 0.187 |

Paired differences in lift across 7 origins (mean difference; origins where the first set is better):

| Model | Rich minus base | Pruned minus rich |
|---|---|---|
| F1 Random forest | +0.049 (6 of 7) | +0.010 (4 of 7) |
| F3 XGBoost | +0.002 (3 of 7) | +0.020 (4 of 7) |
| F4 LightGBM | +0.037 (5 of 7) | +0.017 (4 of 7) |
| G2 CatBoost | +0.029 (5 of 7) | +0.013 (4 of 7) |

## Reading

- The tree ensembles do not beat the linear models. On the rich set the four tree models give 1.14 to 1.155; the linear models gave 1.149 to 1.159. On the pruned set the best tree model (CatBoost 1.169) equals the best linear model (ridge 1.168). Hypothesis H3 (boosted trees beat logistic regression) is not supported in the point estimates.
- Richer features help the trees more than the linear models in 3 of 4 cases (random forest +0.049, in 6 of 7 origins; LightGBM +0.037; CatBoost +0.029), with XGBoost flat (+0.002). The direction supports H2, but each gain is below one across-origin SD (0.06 to 0.12); no test yet.
- The pruned set is slightly ahead of rich for all four models (+0.010 to +0.020, 4 of 7 origins each). Because the pruned set was chosen from the ablation on the same origins, treat this as exploratory.
- Spread across origins is 0.06 to 0.12 for every model; all 12 rows lie within about 0.08 of one another. The ranking among models is not reliable.
- AUC is 0.53 to 0.55 and precision@50 lift 1.0 to 1.3. Brier values (0.183 to 0.198) are close to the constant-prediction value for a prevalence near 0.24 (about 0.18), so the predicted probabilities add little; calibration to be checked in R5.
- Overall: gradient-boosted trees, random forest and regularised linear models all reach about 1.14 to 1.17 lift. The data support a modest, model-independent signal, not a model-specific one.

## Next

R1c: decision tree, k-NN, SVM, MLP, gradient boosting and extra trees on the rich set. Then R5 (paired tests) using the saved per-product scores.
