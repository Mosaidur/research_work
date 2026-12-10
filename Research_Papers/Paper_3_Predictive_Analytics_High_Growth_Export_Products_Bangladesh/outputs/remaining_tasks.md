# Remaining tasks to finish Paper 3 (as of 2026-12-10, after R0, R1, R4, R5)

Source of truth for status: `ACTIVITY_LOG.md`. Order within each block is the order I plan to work.

## Done so far (summary)

Data parsed (15 fiscal years, HS-8, 5,347 codes); leakage and label checks (R0); full model ladder with 5 seeds on base, rich and pruned feature sets (R1); label grid with 12 labels (R4); bootstrap, Holm, calibration and shuffle tests (R5); sensitivity grid, feature-group ablation, code-continuity and FY2017-18 checks.

## Block 1: finish the experiments (Kaggle live session)

| # | Task | Time | Output |
|---|---|---|---|
| 1 | R4b: add AUC (and recalibrated comparison) for the 12 labels, to separate real gain from the rare-class effect | 5 min | update `final_r4_labels_results.md` |
| 2 | R5b: accuracy, balanced accuracy, precision, recall and F1 at the top-50 cut-off (with the "predict none" baseline); Brier skill score and recalibration; block bootstrap over test origins; model confidence set | 15 min | update `final_r5_tests_results.md` |
| 3 | R2: classical time series (naive drift, ETS, ARIMA on logs) converted to a high-growth call; report fit failure rate | 15 min | `final_r2_timeseries_results.md` |
| 4 | R3: mixed-effects logit with chapter random effect (G3) and stacking of logit, random forest, LightGBM, CatBoost (G6); GRU (G5) only if time | 20 to 30 min | `final_r3_extras_results.md` |
| 5 | R6: SHAP for the best tree model, partial dependence for the top features, stability of the top-50 list across seeds and origins | 15 min | `final_r6_explain_results.md` |
| 6 | R7: ranked product list for FY2025-26 (two years ahead) with its uncertainty and the track record of past top-50 lists | 5 min | `final_r7_ranking.md` and CSV |
| 7 | Secondary robustness: final models on the Taka label; base-size variants (US$30k, 300k, 1m) with final models; richer features for the stricter labels; FY2022-23 included or excluded | 20 min | add to the robustness table |
| 8 | One clean saved-version run of the whole pipeline (Kaggle "Save and run all"), then check the numbers match the live-session numbers | queue dependent | cite the version in the data and code statement |

## Block 2: data and documentation checks

| # | Task | Who |
|---|---|---|
| 9 | Compare yearly totals (especially FY2022-23: parsed US$46.43bn) with a published EPB table | needs a source from you |
| 10 | Inspect raw FY2016-17 and FY2017-18 sheets for sample dropped codes; confirm the HS 2017 link; identify region code "BL"; explain the 2024-25 drop (355 and 568 codes) | me |
| 11 | Update `data/dataset/DATASET_INFORMATION.md` (FY2022-23 present, Taka and quantity mostly empty, derived Taka value and its exchange-rate source and limits); copy the HS-8 panel and exchange-rate table into `data/dataset/` | me |
| 12 | Read the EPB source page and record the data-collection method (the page had a certificate error) | you in a browser |
| 13 | Figures: Figure 1 (exports by year), Figure 2 (label prevalence by origin), model comparison with intervals, calibration plot, feature importance | me |

## Block 3: the paper

| # | Task |
|---|---|
| 14 | Novelty statement and ablation table (what is new: HS-8 Bangladesh panel, pre-specified label, leakage-checked design, benchmark with honest negative and small-effect results) |
| 15 | Revise `complete_paper_plan.md` and `research_implementation_plan.md` to the HS-8-only scope and the actual runs |
| 16 | Choose the target IEEE journal and verify its quartile and page limit (your decision) |
| 17 | Draft all sections: abstract, introduction, related work, data, methods, results, discussion, limitations, conclusion |
| 18 | Reference verification: re-check the DOI, authors, year and venue of the top 30 references; confirm quartiles |
| 19 | Ethics checklist, tool-use disclosure (as required by the journal), similarity check |
| 20 | IEEE compliance checklist and rejection-risk review |
| 21 | Claim-evidence audit: every number in the text traced to a result file; weak claims softened |
| 22 | Final `manuscript/Paper3_Final.docx` and PDF; submission package (cover letter, highlights, data and code statement) |

## Decisions I need from you

1. Drop hierarchical reconciliation (G4) and keep the GRU optional (my recommendation: yes).
2. A published EPB or BBS table for FY2022-23 (and a quick check of the other yearly totals).
3. Target journal.
4. Whether to commit anything to git (nothing is committed; the raw data folder should not be committed as is).

## What the paper can honestly claim (current evidence)

- Models beat chance at HS-8 (lift 1.14 to 1.17 against a no-skill level of about 1.03), and beat simple momentum rules; the edge is small and model-independent.
- Trees do not beat regularised logistic regression; richer features help mainly the random forest.
- Stricter labels give higher lift but part of that is a rare-class effect (to be settled by task 1).
- The paper is a careful benchmark and negative-result study, not a high-accuracy forecasting system.
- Results so far are from live Kaggle sessions; task 8 makes them reproducible.
