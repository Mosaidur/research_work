# Stage 2 results: first model comparison (horizon 2, HS-8)

Source: Kaggle notebook `notebook92e433c5f9`, version 11, run 2026-12-09 (127 s of modelling time). Expanding-window evaluation: for each test origin 2017 to 2023, models are trained on origins up to (test origin minus 2), with a gap so no label overlaps the test year. Settings are tuned on the latest earlier origin only. Stochastic models use 2 seeds (averaged). K = 50 for precision and NDCG. Prevalence of high-growth products across test origins is 23.4 percent, so a random ranking gives PR-AUC of about 0.234 and precision at 50 of about 0.234.

This is a reduced configuration (2 seeds, small tuning grids, no elastic-net) chosen to fit the Kaggle queue. The final run needs 5 seeds, wider grids, and the groups still missing (see end).

| Model | Family | PR-AUC | SD over origins | AUC | Brier | Precision@50 | Lift@50 | NDCG@50 |
|---|---|---|---|---|---|---|---|---|
| C1 AR(1) logit (last-year growth only) | C | 0.267 | 0.102 | 0.520 | 0.180 | 0.300 | 1.28 | 0.293 |
| D2 Lasso logit | D | 0.267 | 0.084 | 0.539 | 0.191 | 0.326 | 1.36 | 0.326 |
| C2 Logit, all features | C | 0.267 | 0.085 | 0.535 | 0.194 | 0.331 | 1.38 | 0.334 |
| D1 Ridge logit | D | 0.266 | 0.085 | 0.537 | 0.193 | 0.326 | 1.37 | 0.324 |
| G2 CatBoost | G | 0.265 | 0.077 | 0.542 | 0.189 | 0.281 | 1.18 | 0.291 |
| F3 XGBoost | F | 0.265 | 0.078 | 0.537 | 0.196 | 0.276 | 1.17 | 0.287 |
| F4 LightGBM | F | 0.259 | 0.077 | 0.527 | 0.203 | 0.280 | 1.18 | 0.288 |
| F2 Gradient boosting | F | 0.259 | 0.078 | 0.533 | 0.193 | 0.264 | 1.11 | 0.257 |
| F1 Random forest | F | 0.259 | 0.077 | 0.538 | 0.186 | 0.253 | 1.08 | 0.251 |
| G1 Extra trees | G | 0.256 | 0.083 | 0.531 | 0.186 | 0.263 | 1.08 | 0.265 |
| E4 MLP | E | 0.247 | 0.061 | 0.526 | 0.202 | 0.246 | 1.07 | 0.232 |
| E1 Decision tree | E | 0.246 | 0.068 | 0.514 | 0.204 | 0.266 | 1.17 | 0.238 |
| E2 k-nearest neighbours | E | 0.244 | 0.069 | 0.523 | 0.188 | 0.234 | 0.97 | 0.222 |
| E3 SVM (RBF) | E | 0.239 | 0.082 | 0.511 | n/a | 0.217 | 0.90 | 0.217 |
| A2 Last-year growth rank | A | 0.231 | 0.054 | 0.480 | n/a | 0.211 | 0.94 | 0.193 |
| A1 Past 3-year CAGR rank | A | 0.228 | 0.059 | 0.477 | n/a | 0.194 | 0.87 | 0.194 |
| A3 Previous-window label persists | A | 0.228 | 0.071 | 0.460 | n/a | 0.249 | 1.05 | 0.254 |
| A4 Size rank (largest first) | A | 0.215 | 0.108 | 0.447 | n/a | 0.123 | 0.45 | 0.121 |

## What this shows (and does not show)

- Prediction is hard. Every model is only slightly above the random-ranking level (AUC 0.51 to 0.54, PR-AUC 0.24 to 0.27 against 0.234). The best lift at 50 is about 1.4.
- Regularised and plain logistic models are at the top; boosted trees are not better. The differences between the top models (0.265 to 0.267) are far smaller than the spread across test years (SD about 0.08), so no ranking among them can be claimed yet. Significance tests (Diebold-Mariano style paired comparisons, block bootstrap) have not been run.
- Simple rules (past growth, persistence, size) rank products below or at chance; the learned models add a small, consistent amount over them.
- The honest reading at this stage is that past export series alone carry weak signal for two-year-ahead high growth at HS-8 level, and that more complex learners do not help. This must be reported as found; it is a legitimate finding but changes how the paper should be framed (a careful benchmark and a warning about overclaiming, not a headline accuracy result).

## Checks still needed before any claim

1. Label definition: the 20 percent growth threshold with a "never below base" rule may be too noisy at HS-8; the sensitivity grid (threshold, base size, horizon 1 and 3) is not run.
2. HS edition changes (2012, 2017, 2022) may break product histories; the 2023 and 2024 jumps in products last seen are unexplained.
3. More signal may come from richer features (market-level data from the country-by-product table, which is parsed but not yet used) and from pooling products by parent code.

## Not yet run

Group B (classical time series per product), mixed-effects and hierarchical reconciliation (G3, G4), GRU (G5), stacking (G6), 5 seeds and wider grids, significance tests, model confidence set, SHAP, sensitivity grid, horizons 1 and 3.
