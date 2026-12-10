# Stages R4b and R5b: AUC for the 12 labels, classification metrics, Brier skill, origin-level bootstrap

Source: Kaggle notebook `notebook92e433c5f9`, live session, 2026-12-10, `code/kaggle/nb17_r4b_r5b.py` (255 s). File on Kaggle: `r4b_auc.csv`. Numbers were read from the notebook output (screenshots); not a saved version.

## R4b: mean AUC over test origins, by label (0.5 = chance)

| h | g | Ridge | LightGBM | XGBoost | CatBoost | Rule A2 (last-year growth) | Rule A1 (3-year CAGR) |
|---|---|---|---|---|---|---|---|
| 1 | 0.2 | 0.547 | 0.544 | 0.543 | 0.545 | 0.492 | 0.480 |
| 1 | 0.3 | 0.579 | 0.575 | 0.576 | 0.582 | 0.493 | 0.471 |
| 1 | 0.4 | 0.605 | 0.612 | 0.609 | 0.617 | 0.494 | 0.472 |
| 1 | 0.5 | 0.633 | 0.636 | 0.639 | 0.649 | 0.496 | 0.469 |
| 2 | 0.2 | 0.537 | 0.535 | 0.535 | 0.543 | 0.480 | 0.477 |
| 2 | 0.3 | 0.569 | 0.563 | 0.563 | 0.579 | 0.479 | 0.472 |
| 2 | 0.4 | 0.605 | 0.602 | 0.608 | 0.624 | 0.477 | 0.461 |
| 2 | 0.5 | 0.644 | 0.645 | 0.652 | 0.665 | 0.472 | 0.448 |
| 3 | 0.2 | 0.557 | 0.564 | 0.561 | 0.568 | 0.469 | 0.480 |
| 3 | 0.3 | 0.573 | 0.591 | 0.597 | 0.606 | 0.478 | 0.486 |
| 3 | 0.4 | 0.605 | 0.611 | 0.622 | 0.640 | 0.473 | 0.472 |
| 3 | 0.5 | 0.636 | 0.631 | 0.639 | 0.658 | 0.470 | 0.471 |

Reading: AUC does not depend on prevalence, and it rises steadily with the growth threshold at every horizon (h = 2: 0.537 to 0.644 for ridge, 0.543 to 0.665 for CatBoost). So the higher lift for stricter labels (R4) is a real ranking gain and not only the rare-class effect: very fast growers are easier to single out than 20% growers. The rules stay at or below 0.5 for every label. CatBoost is the highest model at the strict labels (0.64 to 0.67). Caveat: strict labels have few positives per origin (71 to 108 at 50%), so the intervals are wide; base features, fixed settings, no significance test for this grid. H4 is therefore supported on AUC as well as lift.

## R5b: classification metrics at fixed cut-offs (mean over 7 test origins, base label)

Prevalence 0.234; accuracy of "predict none" = 0.766. Top 50: the 50 highest scores per origin are called positive. Top 20%: the top fifth of scores is called positive.

| Model | Cut-off | Accuracy | Balanced accuracy | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| Ridge logit, rich | top 50 | 0.747 | 0.513 | 0.323 | 0.074 | 0.119 |
| Ridge logit, rich | top 20% | 0.676 | 0.522 | 0.274 | 0.233 | 0.247 |
| Logit all features, rich | top 50 | 0.747 | 0.513 | 0.326 | 0.074 | 0.119 |
| Logit all features, rich | top 20% | 0.671 | 0.514 | 0.262 | 0.220 | 0.235 |
| CatBoost, rich | top 50 | 0.746 | 0.512 | 0.323 | 0.074 | 0.119 |
| CatBoost, rich | top 20% | 0.678 | 0.524 | 0.279 | 0.235 | 0.251 |
| LightGBM, rich | top 50 | 0.746 | 0.513 | 0.326 | 0.074 | 0.120 |
| LightGBM, rich | top 20% | 0.673 | 0.518 | 0.267 | 0.226 | 0.241 |
| XGBoost, rich | top 50 | 0.747 | 0.513 | 0.329 | 0.076 | 0.117 |
| XGBoost, rich | top 20% | 0.676 | 0.521 | 0.274 | 0.231 | 0.247 |
| Random forest, rich | top 50 | 0.744 | 0.510 | 0.303 | 0.071 | 0.114 |
| Random forest, rich | top 20% | 0.671 | 0.514 | 0.261 | 0.220 | 0.234 |
| CatBoost, pruned | top 50 | 0.748 | 0.515 | 0.337 | 0.077 | 0.125 |
| CatBoost, pruned | top 20% | 0.678 | 0.524 | 0.278 | 0.235 | 0.251 |
| Rule A2, last-year growth | top 50 | 0.734 | 0.497 | 0.211 | 0.053 | 0.083 |
| Rule A2, last-year growth | top 20% | 0.664 | 0.510 | 0.244 | 0.218 | 0.22 |

Reading: accuracy (0.67 to 0.75) is below the 0.766 obtained by predicting no high-growth products, so accuracy is not a useful headline for this problem. Balanced accuracy is 0.51 to 0.52, barely above 0.5. Among the 50 products flagged each year about 32 to 34% become high-growth (base rate 23.4%); the 50 flagged products capture only about 7% of all high-growth products (recall 0.074). Flagging the top fifth gives precision 0.26 to 0.28 and recall 0.22 to 0.24. The F1 values for the two cut-offs are rounded from the screen (last digit wrapped in the output). The A2 top-20% F1 is approximate.

## R5b: Brier skill and Platt recalibration (origins from 2019, 5 origins; constant forecast = training prevalence)

| Model | Brier (constant) | Brier (raw) | Skill (raw) | Brier (Platt) | Skill (Platt) |
|---|---|---|---|---|---|
| CatBoost, rich | 0.192 | 0.200 | -0.041 | 0.2067 | -0.077 |
| Ridge logit, rich | 0.192 | 0.2087 | -0.087 | 0.2041 | -0.063 |

Note: raw probabilities do worse than a constant forecast (negative skill), and Platt recalibration on the previous origin does not fix this, because the relation between score and outcome changes between years. Use scores for ranking only, not as probabilities.

## R5b: origin-level bootstrap (7 test origins resampled, 10,000 draws)

| Comparison (difference in mean lift) | Mean | 95% interval | Share of draws at or below 0 |
|---|---|---|---|
| CatBoost rich minus rule A2 | +0.153 | 0.031 to 0.279 | 0.007 |
| Ridge rich minus rule A2 | +0.150 | -0.001 to 0.304 | 0.027 |
| Random forest rich minus base | +0.048 | 0.015 to 0.075 | 0.001 |
| Ridge rich minus base | +0.023 | -0.006 to 0.055 | 0.065 |
| CatBoost rich minus ridge rich | +0.002 | -0.037 to 0.056 | 0.486 |

Lift with origin-level 95% interval: CatBoost 1.161 (1.108 to 1.213), per origin 1.16, 1.03, 1.17, 1.22, 1.13, 1.14, 1.28; ridge 1.159 (1.084 to 1.229), per origin 1.16, 1.09, 1.17, 1.26, 0.98, 1.13, 1.31.

Reading: with test years (not chapters) as the resampling unit, the model-minus-rule gain for CatBoost is still above zero (+0.153, interval 0.03 to 0.28); for ridge the lower end is -0.001, so that gain is borderline. Random forest still gains from the rich features. CatBoost and ridge are indistinguishable. Lift stays above 1.08 even at the lower interval ends. Ridge dips to 0.98 in one origin year, so the edge is not present in every year.

## Not done in R5b
Model confidence set; formal Holm correction on these origin-level tests (7 origins limit what can be shown).
