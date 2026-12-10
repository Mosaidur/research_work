# Stage R1a: rules and linear models, three feature sets (final ladder)

Source: Kaggle notebook `notebook92e433c5f9`, cell nb14 (`code/kaggle/nb14_r1_ladder.py`), job r1a, interactive session, 2026-12-10 (18 s). Kaggle files: `r1_runs_r1a.csv`, `r1_preds_r1a.csv.gz` (seed-averaged test scores per product, for the later tests). Not a saved version.

Design: base label (horizon 2, 20% CAGR, US$100k, never below base); expanding window; test origins 2017 to 2023 (k = 7); hyperparameters chosen on the latest earlier origin only. Lift = PR-AUC divided by that origin's prevalence (1.0 = chance), averaged over origins. Feature sets: base (30), rich (52 = base + 22), pruned (rich without age, npos5, ch_growth = 49). Ridge and lasso grid C in {0.01, 0.05, 0.2, 1}; plain logit has no tuning parameter. The linear models are deterministic, so 5 seeds do not apply.

## Results (mean over 7 test origins)

| Model | Set | Lift | SD across origins | PR-AUC | AUC | Precision@50 lift | NDCG@50 | Brier |
|---|---|---|---|---|---|---|---|---|
| D1 Ridge logit | pruned | 1.168 | 0.110 | 0.275 | 0.547 | 1.333 | 0.335 | 0.186 |
| D2 Lasso logit | pruned | 1.164 | 0.107 | 0.273 | 0.550 | 1.236 | 0.305 | 0.186 |
| C2 Logit | pruned | 1.161 | 0.114 | 0.274 | 0.549 | 1.354 | 0.334 | 0.187 |
| D1 Ridge logit | rich | 1.159 | 0.107 | 0.273 | 0.544 | 1.320 | 0.329 | 0.192 |
| D2 Lasso logit | rich | 1.158 | 0.102 | 0.272 | 0.548 | 1.320 | 0.319 | 0.187 |
| C2 Logit | rich | 1.149 | 0.115 | 0.271 | 0.542 | 1.317 | 0.331 | 0.195 |
| C2 Logit | base | 1.137 | 0.086 | 0.267 | 0.535 | 1.381 | 0.334 | 0.194 |
| D1 Ridge logit | base | 1.136 | 0.083 | 0.266 | 0.537 | 1.354 | 0.322 | 0.192 |
| D2 Lasso logit | base | 1.127 | 0.117 | 0.264 | 0.531 | 1.288 | 0.323 | 0.188 |
| A2 Last-year growth rank | - | 1.008 | 0.138 | 0.231 | 0.480 | 0.941 | 0.193 | - |
| A1 Past 3-year CAGR rank | - | 0.985 | 0.100 | 0.228 | 0.477 | 0.871 | 0.194 | - |
| A3 Previous-window label persists | - | 0.975 | 0.108 | 0.228 | 0.460 | 1.051 | 0.254 | - |
| A4 Size rank (largest first) | - | 0.884 | 0.150 | 0.215 | 0.447 | 0.448 | 0.121 | - |

Paired differences in lift across the 7 origins (mean difference; origins where the first set is better):

| Model | Rich minus base | Pruned minus rich |
|---|---|---|
| C2 Logit | +0.012 (5 of 7) | +0.013 (4 of 7) |
| D1 Ridge logit | +0.023 (5 of 7) | +0.009 (5 of 7) |
| D2 Lasso logit | +0.031 (4 of 7) | +0.006 (5 of 7) |

## Reading

- All three linear models beat all four rules, by about 0.13 to 0.19 in lift. The rules sit at or below chance (0.88 to 1.01): last-year growth, past 3-year growth and "the previous window's label persists" carry no usable signal; ranking by size is worse than chance (0.884).
- The best linear lift is 1.168 (ridge, pruned set). With an across-origin SD of about 0.11, differences of 0.01 to 0.03 between sets or between the three linear models are not distinguishable. The direction (rich above base, pruned slightly above rich) is consistent across the three models but small; no test has been run yet (stage R5).
- AUC is 0.53 to 0.55, only a little above 0.5: the ranking skill over all products is weak; precision in the top 50 is 1.2 to 1.4 times the base rate.
- Pre-registered H5 (a model beats the last-year-growth rule): supported in point estimates (1.13 to 1.17 against 1.008); uncertainty still to be estimated in R5.
- Caveat on the pruned set: it was specified from the stage 8 ablation, which used the same test origins. The pruned-set result is therefore reported as a secondary comparison; the primary comparison for H2 is rich against base.

## Next

R1b: random forest, XGBoost, LightGBM and CatBoost on the same three sets (5 seeds, wider grids), then R1c: the remaining models (decision tree, k-NN, SVM, MLP, gradient boosting, extra trees) on the rich set.
