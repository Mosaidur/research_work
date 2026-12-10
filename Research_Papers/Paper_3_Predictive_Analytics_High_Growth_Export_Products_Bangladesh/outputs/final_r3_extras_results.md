# Stage R3: stacking (G6) and chapter-intercept logit (G3)

Source: Kaggle live session, 2026-12-10, `code/kaggle/nb20_r3_extras.py` (5 s). Numbers read from the notebook output; not a saved version. Per-origin rows were only partly visible on screen, so only the means are reported.

Methods:
- Rank average: mean percentile rank of the scores of ridge, CatBoost, LightGBM, XGBoost and random forest (rich set, seed-averaged stored test scores from R1).
- Stack: a logistic regression (C = 0.1) on the logit of those five scores, trained on the stored out-of-sample scores of earlier origins only (origins at least 2 years before the test origin), so it can be run from origin 2019 (5 test origins).
- G3 chapter-intercept logit: ridge logit on the rich features plus a dummy for every HS chapter (a penalised random intercept per chapter; not a full mixed model with estimated variance). Compared with the identical ridge code without the chapter dummies.

## Mean lift

| Model | All 7 origins | Origins 2019 to 2023 |
|---|---|---|
| Ridge logit, rich (R1 stored scores) | 1.159 | 1.171 |
| Rank average of five models | 1.171 | 1.196 |
| Stack (logit on five scores) | not available before 2019 | 1.136 |
| G3 chapter-intercept logit | 1.168 | 1.176 |
| Ridge logit, rich, same code without chapter dummies | 1.160 | 1.173 |

## Reading

- The rank average is the best combination (1.171; 1.196 over 2019 to 2023), +0.012 over the best single model (ridge 1.159). That is as small as the differences among the single models, and no test was run; treat it as a possible small gain from averaging.
- The learned stack (1.136) is worse than the simple average and than ridge alone: with only 2 to 5 earlier origins to train on, learning the weights adds noise. The simple average is the more defensible ensemble.
- Chapter intercepts add almost nothing (+0.008 over the same ridge code; +0.003 over 2019 to 2023). The chapter signal is already largely in the rich features (chapter growth and high-growth rate, peer features).
- The conclusion holds: all of these methods sit at lift 1.14 to 1.20, so the model family, ensembling and chapter handling do not change the picture.
- Not run: the GRU (G5, optional; about 9,500 rows) and hierarchical reconciliation (G4, dropped by decision). A full mixed-effects model was not fitted; the penalised-dummy version is stated as such.
