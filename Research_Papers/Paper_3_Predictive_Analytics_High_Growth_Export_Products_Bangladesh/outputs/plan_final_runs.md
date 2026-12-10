# Plan: final runs, tests and reporting (phases B7 to B8)

Written 2026-12-10, after stages 1 to 8. Purpose: turn the exploratory runs into the results the paper can stand on, with fixed choices made before the final numbers are seen.

## 1. What the exploratory stages settle

| Question | Answer so far | Source |
|---|---|---|
| Can product-level history predict 2-year-ahead high growth at HS-8? | Weakly. Lift over chance 1.05 to 1.3 (best single models about 1.14 to 1.17 on the base label) | stages 2, 3, 7 |
| Do richer features help? | Small gains in PR-AUC (+0.0003 to +0.011) for all 7 models tested; not significant | stage 3 |
| Do region or exchange-rate features help? | No (within +-0.008, mixed signs) | stage 4 |
| Is the Taka label easier? | No; higher PR-AUC comes from a higher positive rate | stage 4 |
| Do HS edition changes drive the label? | No | stage 5 |
| Does the FY2017-18 coverage drop drive the result? | No (gap filling changes nothing) | stages 6, 7 |
| Does last-year growth predict next growth? | No (at chance) | stage 7 |
| Is the macro-year feature the source of the edge? | No | stage 8 |
| Which feature groups carry the edge? | Chapter, size, market count; each alone is near chance | stage 8 |

Consequence for the paper: it is a careful benchmark with an honest, modest effect size. Claims must be stated as lift with uncertainty, and the study must not claim practical forecasting power.

## 2. Fixed design (decided now; do not change after seeing final results)

- Unit and data: HS-8 product, 15 fiscal years (FY2011-12 to FY2025-26), US$ values.
- Primary label: horizon 2, CAGR at least 20%, base at least US$100,000, never below base in the window. Eligibility: age at least 3 years, positive previous year.
- Secondary labels (reported, not primary): growth 30% and 50%, horizon 1 and 3, no never-below rule, Taka label.
- Primary feature set: base 30 columns plus the 22 richer features (rich set); comparisons: base set, rich set, pruned rich set (drop age, ch_growth). Region and exchange-rate features excluded from the main model (stage 4).
- Evaluation: expanding window; test origins 2017 to 2023; training rows only from origins at least h years earlier; hyperparameters chosen on the latest earlier origin only; no look-ahead anywhere. Leakage test repeated for every feature set.
- Primary metric: PR-AUC divided by that origin's prevalence (lift). Secondary: AUC, precision@50, NDCG@50, Brier score (calibration), top-50 hit counts.
- Seeds: 5 for every stochastic model.
- Baselines: rules A1 to A4 (A2 is at chance), a constant "chapter base rate" rule, and the previous-window label.

## 3. Pre-specified hypotheses (to avoid searching for a result)

| ID | Hypothesis | Test |
|---|---|---|
| H1 | The best models beat chance: lift above 1 | One-sided paired bootstrap of lift minus 1 across origins and products (clustered by chapter) |
| H2 | The rich set beats the base set | Paired difference in lift across origins, per model family; Holm correction across families |
| H3 | Gradient-boosted trees beat logistic regression | Same paired test, pre-registered direction: trees better |
| H4 | Stricter labels (growth 50%, horizon 3) give higher lift | Compare lift across label variants with the same models; report the spread across origins |
| H5 | A model beats the last-year-growth rule | Paired test against A2 |

Multiple comparisons: Holm correction within each hypothesis family. With only 7 test origins, report effect sizes and intervals first and p-values second; do not rely on a single p-value.

## 4. Method list (final ladder)

| Group | Methods | Status |
|---|---|---|
| A | Rules A1 to A4 | Run (stage 2) |
| B | Classical time series on each product's series: naive drift, ETS, ARIMA (on logs), then a growth-class label from the forecast | Not run |
| C | Logit AR(1), logit with all features | Run |
| D | Ridge, lasso, elastic net | Ridge, lasso run |
| E | Decision tree, k-NN, SVM, MLP | Run |
| F | Random forest, gradient boosting, XGBoost, LightGBM | Run |
| G1, G2 | Extra trees, CatBoost | Run |
| G3 | Mixed-effects logit (chapter random effect) | Not run |
| G4 | Hierarchical forecast reconciliation (HS-2 to HS-8) | Not run; only meaningful if the HS-2/4/6 tables are rebuilt, which the HS-8-only scope dropped. Candidate to drop and report as out of scope |
| G5 | GRU on the 15-year series | Not run; small sample (about 9,500 rows), low expected value; run only if time allows |
| G6 | Stacking of logit, random forest, LightGBM, CatBoost | Not run |

Novelty statement must rest on what is actually run. If G4 and G5 are dropped, the paper says so.

## 5. Run stages (each fits in one Kaggle live-session cell group, results saved to `/kaggle/working` and copied into `outputs/`)

| Stage | Content | Est. time | Output |
|---|---|---|---|
| R0 | Rebuild panel, richer features, region table; leakage test for all feature sets | 5 min | `outputs/final_r0_panel_checks.md` |
| R1 | Full ladder (A, C, D, E, F, G1, G2) on rich set with 5 seeds and the wider grid; also on base set and pruned set for H2 | 40 to 70 min, split by model family | `final_r1_*.csv` summaries |
| R2 | Group B classical time series | 15 min | `final_r2_timeseries.csv` |
| R3 | G3 mixed-effects, G6 stacking (G5 only if time) | 20 to 30 min | `final_r3_extras.csv` |
| R4 | Secondary labels (stricter, horizons 1 and 3, no never-below, Taka) for the best three models plus the rules | 20 min | `final_r4_labels.csv` |
| R5 | Statistics: paired block bootstrap, Holm correction, model confidence set, calibration table, permutation check (shuffle labels within origin: lift must return to 1.0) | 10 min | `final_r5_tests.csv` |
| R6 | SHAP for the best tree model, partial dependence for the three top features; stability of top-50 lists across seeds and origins | 15 min | `final_r6_explain.csv` |
| R7 | Ranked product list for the latest origin (FY2025-26 data, forecast for 2 years ahead), shown with its uncertainty and the track record of past top-50 lists | 5 min | `final_r7_ranking.csv` |

Order: R0, R1, R5 on R1, then R2 to R4, then R6 and R7. The paper can be drafted after R1, R4 and R5.

## 6. Execution constraints and how they are handled

- Saved-version (commit) runs on Kaggle have repeatedly stalled in the queue (versions 10, 12, 13 and 14). The interactive session has started within minutes each time. Plan: run in the interactive session in cell groups under 10 minutes, saving each group's results to CSV and printing a compact summary table.
- The interactive session is shut down when idle, which loses all variables. Each stage therefore starts by rebuilding the panel from the parser (about 1.5 minutes) and writes its own results file.
- Reading results from the browser pane is slow because of rendering lag. Every stage prints one compact table so it can be read in a few screenshots.
- Files cannot be downloaded without your permission and a file picker. Final tables are copied into `outputs/` as Markdown from the printed text. When a saved version finally runs, I will check that the numbers match and then cite the version.
- Before submission, one clean saved version of the complete pipeline must run end to end ("full regeneration test", task B10.2). If the queue still blocks it, say so in the data and code availability statement and list the live-session date.

## 7. Items to settle with you

1. Drop G4 (hierarchical reconciliation) and keep G5 (GRU) optional? Recommended: drop G4, keep G5 optional.
2. Are 5 seeds and the wider grid enough, or should the ladder be limited to the 8 best models to save time? Recommended: full ladder for R1, limited set for R4.
3. Provide EPB or published totals so the FY2022-23 headline figure (US$46.43bn parsed vs about US$55bn from memory) can be checked before the data section is written.
4. Target journal and its quartile (task C1), because it sets the page budget and the reporting checklist.

## 8. Risks

- The effect is small. Intervals may include a lift of 1.0 for some models; the paper must then say that the evidence for forecastability at HS-8 is weak, which is itself a publishable benchmark result if the design is clean.
- 7 test origins give wide intervals. Adding a 2024 origin is impossible (labels need 2 more years), so this cannot be improved with this panel.
- Classical time-series models on very short, intermittent series (many zeros and gaps) may fail or be unstable; report the failure rate.
- Time: a full pass is roughly 3 to 4 hours of live-session compute, plus reading time, but reading and the queue have been the larger cost.
