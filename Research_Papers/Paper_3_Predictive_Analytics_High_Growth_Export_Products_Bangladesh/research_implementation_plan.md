# Research Implementation Plan: Zero to Submission

Paper 3: Predicting High-Growth Export Products from Product-Level Trade Data: Evidence from Bangladesh.

This plan lists every step in order, with inputs, actions, outputs and a check that must pass before the next step starts. It builds on `complete_paper_plan.md`, `research_plan.md`, `implementation_plan.md`, `dataset_preprocessing.md`, `references_top30.md`, `Q1_journal_prompt.md` and the procedures in `C:\Resreach\Research_Papers\skills\`.

## Execution mode

I will review this plan first. When I reply "process", every phase below runs in sequence without further prompting, including installing tools, parsing files, running models, generating exhibits and drafting the manuscript. If a check fails, the step stops, the failure and the fix are written to `docs/run_log.md`, and the run continues from that step after the fix. Decisions that change the research design (for example a different label definition) are logged with the reason and date.

## Strict compliance and activity log

**Strict rules.** Every phase has a compliance gate. A phase is not closed until its gate is passed and the evidence is recorded; a failed gate stops the run until it is fixed. The rule sets that apply are:

| Phase group | Rules checked at the gate |
|---|---|
| Data (1 to 4) | Skill 13 (provenance, reconciliation, manifest), skill 22 (terms of use) |
| Analysis (5 to 8) | Skill 11 (leakage, validation, tests), skill 07 (reproducibility), skill 21 (Kaggle token handling, private datasets) |
| Writing (9) | Skills 04 to 09, 24 (structure, voice, novelty), skill 12 (exhibits) |
| Compliance (9b to 10) | Skill 22 (ethics), skill 23 (IEEE rules and checklist), skills 03 and 10 (references, claim-evidence) |
| Final (11) | Skills 18 and 23 (format), journal limits |

If two rules conflict, the stricter one applies and the choice is logged.

**Activity log.** `ACTIVITY_LOG.md` (this folder) is the live record. It lists every task at the lowest level, grouped by phase, with Status (DONE, PARTIAL, NOT DONE, BLOCKED), date, evidence file and a remark. It is updated after every task, not at the end of the run. A task is DONE only when its output exists and its check passed; otherwise it stays PARTIAL or NOT DONE with the reason in the remark. Open items and decisions are tracked in a separate table, and every change to the plan is added to the change history. At the end of the run the log is the completion report: all rows DONE, or each exception explained.

## Current state (before processing)

| Item | State |
|---|---|
| Raw data | 230 files copied to `data/raw_data` |
| Dataset specs | Four HS-level files and `DATASET_INFORMATION.md` written; tables not generated |
| Skills library | 20 files in `C:\Resreach\Research_Papers\skills` |
| References | Top 30 list prepared; not yet verified against DOIs |
| Python and Kaggle CLI | Neither installed; pip reported blocked in earlier notes. Kaggle sign-in is not done: the API token must be created by me in my Kaggle account |
| EPB page | Not readable from this machine (certificate error); provenance statements to confirm |

## Where the work runs

| Work | Where |
|---|---|
| Parsing, reconciliation, tables, light models (Phases 1 to 5, rule-based and classical methods) | Local machine |
| Heavy model runs: tuning and multi-seed training of tree ensembles, CatBoost, GRU, stacking, SHAP, sensitivity grid (Phases 6 to 8) | Kaggle notebooks (kernels), driven from the local machine with the Kaggle command-line tool |
| Writing, figures from saved outputs, manuscript | Local machine |

Kaggle is used for compute, not as a data release. The derived tables go to a **private** Kaggle dataset; the raw EPB files are not uploaded unless the publisher's terms allow it, and the kernels only need the derived `hs*_annual` and `train_hs6_h*` tables.

## Phase 0. Environment and project skeleton (0.5 day)

1. Install Python 3.11 or newer (try winget or the python.org installer; fall back to Miniforge, then to Colab).
2. Install the Kaggle command-line tool (`pip install kaggle`, or through conda if pip is blocked) and check it with `kaggle --version`.
3. Kaggle sign-in: create the API token in the Kaggle account settings and place it as the tool expects (the `kaggle.json` file under the user's `.kaggle` folder, or the token environment variable that the installed version documents). The token is a credential that I enter myself; it is never written into the repository, notes or logs, and `.kaggle` is excluded from version control. Test with `kaggle datasets list --mine`.
4. Create the environment and install: pandas, numpy, pyarrow, openpyxl, xlrd, scikit-learn, xgboost, lightgbm, catboost, statsmodels, scipy, shap, torch (CPU locally; GPU on Kaggle if used), matplotlib, optuna, pyyaml, pytest, jupyter.
3. Create folders: `code/`, `configs/`, `data/interim`, `data/processed`, `outputs/figures`, `outputs/tables`, `docs/`, `manuscript/`.
4. Write `requirements.txt`, a seed policy (42, plus 5 repeats) and `docs/run_log.md`.
**Check:** a test script imports every library and prints versions.

## Phase 1. Data inventory and manifest (0.5 day)

1. List all 230 files, mark the screenshot as excluded.
2. Compute SHA-256 hashes, sizes and modification dates; write `data_manifest.csv`.
3. Extract fiscal year, period end month, release number and part from file names (handle Bangla text with UTF-8 paths).
4. Build a coverage matrix (fiscal year x month) and flag gaps.
**Check:** 229 spreadsheet rows in the manifest; coverage matrix matches the table in `DATASET_INFORMATION.md`.

## Phase 2. Layout profiling (1 day)

1. Open one file per layout era (FY2010-11 `.xls`, FY2015-16 `.xls` parts, later `.xlsx`).
2. Record sheet names, header rows, columns, title text, unit, whether parts are separate sheets or separate content, and whether periods overlap across files.
3. Decide the parser rule for each era (see the decision table in `dataset_preprocessing.md`, section 2.5).
**Check:** a profiling report `docs/layout_profile.md` with an example of the first 20 rows of each era.

## Phase 3. Parse, reconcile and build the four HS-level tables (3 days)

1. Parse each workbook with a state machine: country row, then HS 2, 4, 6, 8 rows; labels split into code and description; codes kept as text.
2. Write `data/interim/<file_id>.parquet` per file and the combined `long_clean_annual.parquet`.
3. Select the July-June release per fiscal year as the annual value; keep the latest release when duplicates exist; mark incomplete years.
4. Reconcile: HS-8 to HS-6 to HS-4 to HS-2 to country total to grand total; list every mismatch above tolerance.
5. External check: compare annual totals with a published independent series (central bank or mirror trade data) and record the gap.
6. Build `hs2_annual`, `hs4_annual`, `hs6_annual`, `hs8_annual` in `data/dataset/`, each with `n_markets`, `is_full_year` and `reclass_flag`.
7. Build the HS-edition concordance for HS-6 and mark entries and exits created by reclassification.
**Check:** reconciliation error below 0.1 percent of value (or each exception explained); tables load; row counts logged; `outputs/data_quality_report.md` written.

## Phase 4. Exploratory analysis and descriptives (1 day)

1. Export totals, chapter shares, concentration (HHI, top 10 share) by year.
2. Number of products per year, entry and exit, distribution of values and growth (log scale).
3. Market breadth per product.
**Output:** Figures 1 and 2 (coverage, concentration) and Table 1 (descriptives).

## Phase 5. Label and feature construction (1.5 days)

1. Fix the label grid in `configs/config.yaml`: g* (absolute CAGR threshold), q (top share), B_min (minimum base), c* (consistency), horizon h in {1, 2, 3}, minimum history L.
2. Build features at each origin t using data up to t only: lags, growth rates, volatility, trend slope, share of total, market count and concentration, chapter indicators, panel age.
3. Build labels from t+1..t+h.
4. Run leakage tests (unit tests that perturb future data and confirm features do not change).
**Check:** `train_hs6_h{h}.parquet` files created; leakage tests pass; class balance logged.

## Phase 6. Conventional comparison methods (2 days)

The tree-based learners are judged against a ladder of conventional methods, from the simplest rule to classical statistical and machine-learning models. Every method uses the same panel, labels, origins, embargo gap and metrics, so differences come from the method and not from the setup.

| Family | Methods | Tasks |
|---|---|---|
| A. Rule-based and naive | Last-value persistence; historical mean growth; drift; "past CAGR rank" rule (rank products by trailing CAGR, take top K); "last high-growth stays high-growth" label persistence | Regression, classification, ranking |
| B. Classical time series (per product) | Simple exponential smoothing, Holt linear trend, damped trend, ETS (automatic selection), ARIMA (automatic order), Theta method, forecast combination (simple average of ETS, ARIMA, Theta) | Regression of growth or value; converted to class and rank |
| C. Econometric panel models | Pooled AR(1) on log growth (growth persistence, Gibrat-type), panel regression with chapter fixed effects, OLS with the same features as the tree models, probit and logit for the high-growth label | Regression, classification |
| D. Regularised linear | Ridge, Lasso, Elastic Net regression; L1 and L2 penalised logistic regression | Regression, classification |
| E. Other standard machine learning | Single decision tree, k-nearest neighbours, support vector machine (linear and RBF), shallow multilayer perceptron | Regression, classification, ranking |
| F. Main tree ensembles | Random Forest, Gradient Boosting, XGBoost, LightGBM | Regression, classification, ranking |
| G. Six additional methods (maximum, fixed list) | G1 Extra Trees; G2 CatBoost; G3 multilevel mixed-effects model with random intercepts and slopes by chapter and heading; G4 hierarchical forecast reconciliation across HS-2, HS-4, HS-6 (bottom-up, top-down, MinT) applied to the best time-series forecasts, following the reconciliation idea in [6]; G5 a global recurrent network (GRU) trained across all products; G6 a stacked ensemble (out-of-time stacking of the best learners from families B, D and F with a regularised meta-model) | Regression, classification, ranking (G4 regression, then converted) |

Procedure:
1. Implement every method behind one common interface (`fit(train)`, `predict(origin)`), so any method can be added or removed from a config file.
2. Tune A to E with the same inner time-ordered tuning budget as F (small grids, for example regularisation strength, k, SVM C and gamma, tree depth). Do not under-tune the conventional methods.
3. Per-product time-series methods (B) run only where at least L years of history exist; report how many products each method can cover, and compare all methods on the common covered set as well as on each method's own set.
4. Run the expanding-window folds with an embargo gap, 5 seeds for stochastic methods.
5. Compare in three views: (a) all methods on the common set, (b) each family's best against the best tree ensemble, (c) accuracy versus complexity and run time. The list is closed at 6 additional methods (G1 to G6); nothing else is added after seeing results, to avoid a search over methods.
6. Diebold-Mariano tests (small-sample correction) for forecast pairs, a model confidence set across all methods, and block-bootstrap intervals. False-discovery control over the many pairwise comparisons.
7. Report a "value of complexity" table: the gain of each family over the previous rung of the ladder (A to B to C or D to E to F), with intervals, so the reader can see where the improvement actually comes from.
**Check:** every method has results for every origin it can cover; coverage counts are reported; the simple-rule methods are reproduced by hand on three products to confirm the code.
**Output:** the comparison table (all methods by metric and origin), the value-of-complexity table, and a coverage table.

## Phase 6b. Kaggle run setup (1 day)

1. Package the derived tables (`hs2_annual` to `hs8_annual`, `train_hs6_h{h}`, folds file, `config.yaml`) into a folder with a `dataset-metadata.json` (title, slug, licence field, private visibility). Create it with `kaggle datasets create -p <folder>` and update with `kaggle datasets version`.
2. Write the model code as notebooks or scripts (`code/kaggle/`): one kernel per model family (conventional G-methods, tree ensembles, neural and stacking, SHAP and sensitivity). Each kernel reads the Kaggle dataset, writes metrics, predictions and seeds to `/kaggle/working`, and prints environment versions.
3. Add a `kernel-metadata.json` per kernel (dataset source, language, private visibility, accelerator setting, internet off unless needed).
4. Push and run: `kaggle kernels push -p <folder>`; poll `kaggle kernels status <user>/<slug>`; fetch results with `kaggle kernels output <user>/<slug> -p outputs/kaggle/<slug>`.
5. Make runs reproducible: fixed seeds, pinned package versions (or the Kaggle image version recorded), the dataset version number recorded in the run log, and the same code run locally on a small subset to confirm identical metrics.
6. Respect Kaggle session and quota limits (check the current numbers on the site): split long jobs by origin, horizon or model and save intermediate results so a stopped session can resume.
**Check:** a smoke test kernel (one origin, one model) completes, its output downloads, and its metrics equal the local run for the same data and seed.

## Phase 7. Tree-based machine-learning models (2 to 3 days)

0. Run on Kaggle through the kernels prepared in Phase 6b; download outputs to `outputs/kaggle/`.
1. Random Forest, Gradient Boosting, XGBoost and LightGBM for regression, classification and ranking views (family F of Phase 6, evaluated with the same folds as the conventional methods), plus Extra Trees, CatBoost, the GRU and the stacked ensemble (G1, G2, G5, G6).
2. Inner time-ordered tuning; 5 seeds per learner.
3. Metrics: MAE, RMSE, Spearman, precision, recall, PR-AUC, Brier, precision@K, NDCG@K.
4. Diebold-Mariano tests with small-sample correction; block-bootstrap intervals; false-discovery control.
**Check:** results are identical when the run is repeated with the same seed; every model in the comparison table has an interval.

## Phase 8. Robustness and explanation (2 days)

1. Sensitivity grid over g*, q, B_min, c*, h; HS-4 and HS-8 versions; with and without FY2022-23; constant-dollar variant if a deflator is available.
2. TreeSHAP on the final model; stability of top features across origins and seeds.
3. Ranked list of emerging products and chapters with stability across thresholds; qualitative screens listed for each shortlisted product.
**Output:** Tables 4 to 7 and Figures 4 to 7.

## Phase 9. Novelty definition and manuscript drafting (5 to 7 days)

1. Build the novelty matrix and ablations (skill 24): closest papers by dimension (target, data level, country, label design, baselines, validation, explanation); run the ablations (for example without the minimum-base rule, without market-breadth features). Write 4 contributions in measured wording tied to results and to the search log.
2. Fill the brief in `Q1_journal_prompt.md` with the final results. Choose the target journal; if it is an IEEE journal, follow skill 23 (template, abstract limits, index terms, IEEE reference style, page limit).
3. Draft in this order: methods, data, results, robustness, related work, introduction, discussion, conclusion, abstract, title. Write from the results files and my own notes, in my own words.
4. Apply the skills: 04 to 08 for drafting, 09 for clear and specific prose in my own voice, 10 for claim-evidence audit, 12 for exhibits.
5. Compile references from the verified library.
**Output:** `manuscript/paper3.tex` (and PDF), `references.bib`, appendix, novelty matrix.

## Phase 9b. Research ethics and IEEE compliance review (1 day)

1. Complete `docs/ethics_checklist.md` (skill 22): data use and terms, no human subjects statement, authorship and contribution roles, conflicts, funding, originality, no duplicate submission, reproducibility.
2. Tool-use disclosure: before submission I read the target journal's current policy on generated text, figures, code and analysis, list every tool used and for which sections, and write the disclosure in the acknowledgments as the policy requires. IEEE journals require this disclosure; I do not use any technique to conceal assistance from a journal's checks.
3. Similarity check: run a similarity report through the institution's tool if available (journals also screen); fix any unintended overlaps and cite reused material.
4. Go through the IEEE checklist in skill 23, section 7, item by item.
5. Rejection-risk review: score the draft against the table of common rejection reasons in skill 23, section 6, and fix anything rated weak.
**Output:** signed ethics checklist, disclosure text, similarity report, IEEE compliance checklist.

## Phase 10. Verification and internal review (2 days)

1. Reference verification pass (skill 03): resolve every DOI, check metadata and support.
2. Regenerate every table and figure from raw files with one run; compare with the manuscript.
3. Claim-evidence audit; prose pass; consistency of terms and numbers.
4. Internal review using the referee questions in skill 15; fix and log.
**Check:** no grade-C claims; zero unresolved references; numbers table matches.

## Phase 11. Release, final manuscript document and submission package (2 days)

1. Tag and archive the repository (code, configs, derived tables; raw files documented, not necessarily redistributed, subject to the publisher's terms).
2. Write the data and code availability statements, declarations, highlights and cover letter.
3. Format for the target journal (skill 18; for an IEEE journal, the official Word or `IEEEtran` template, skill 23).
4. **Final deliverable: the complete research paper as a Word document (`manuscript/Paper3_Final.docx`).** It contains title, authors and affiliations, abstract, index terms, all sections in order, every figure and table embedded and numbered, equations, acknowledgments with the disclosure statement, declarations, data and code availability, IEEE-style numbered references, and appendices. It is built from the same source and results files as the PDF, so numbers match. A PDF copy is produced alongside.
5. Open the .docx and check it: heading order, figure and table numbering, equation rendering, reference numbers all resolve, page count against the journal limit, no leftover placeholders or bracketed notes.
6. Final compliance sweep: every gate in the table above is re-checked against the finished document, and `ACTIVITY_LOG.md` is brought fully up to date with the status and remark of every task.
**Output:** `manuscript/Paper3_Final.docx` (the complete paper), `manuscript/Paper3_Final.pdf`, `ACTIVITY_LOG.md` (final), submission folder with all files.

## Phase 12. Review and revision (after decision)

Triage reports, run new analyses, write the response letter (skill 16), rerun the audit, resubmit.

## Timeline summary

| Phase | Days |
|---|---|
| 0 to 2 | 2 |
| 3 | 3 |
| 4 to 5 | 2.5 |
| 6 to 8 (including 6b) | 8 to 9 |
| 9 and 9b | 6 to 8 |
| 10 to 11 | 4 |
| Total (excluding revision) | about 20 to 23 working days |

## Open items to settle during processing

1. Meaning of release and part numbers in the file names.
2. Whether FY2022-23 and FY2025-26 have a full-year release.
3. HS edition by fiscal year and concordance source.
4. Independent total for the external check.
5. EPB's compiled-from statement (customs or bank records) and revision policy, to be confirmed from EPB documentation.
6. Target journal and its length and style limits.

## Rules followed throughout

| Rule set | Where |
|---|---|
| Research ethics and publication integrity | `skills/22_research_ethics.md` |
| IEEE journal rules book (format, content, policies, submission, rejection risks) | `skills/23_ieee_journal_rules_book.md` |
| Novelty and original contribution | `skills/24_novelty_and_original_contribution.md` |
| Clear, specific prose in the author's own voice | `skills/09_academic_voice_and_natural_prose.md` |
| Claim-evidence audit and reference verification | `skills/10`, `skills/03` |

Note on writing skills: the voice and editing skills aim at clarity, specificity and an authentic scholarly voice. They are not designed to defeat AI-text detectors, and nothing in this plan hides assistance from a journal; IEEE and most publishers require disclosure of generated content, and the plan handles that in Phase 9b.

## Definition of done

All four HS-level tables built and reconciled; every research question answered by an exhibit; all numbers regenerate from raw data in one run; references verified; every compliance gate passed; `ACTIVITY_LOG.md` shows all tasks DONE or each exception explained; novelty matrix and ablations complete; ethics checklist and IEEE checklist signed off; `Paper3_Final.docx` (and PDF) produced and checked; submission package complete.

---
Scope update (2026-12-10): the study uses HS-8 data only (no 2/4/6-digit tables or hierarchical reconciliation), a single pre-specified label (horizon 2, 20% a year, base at least US$100,000, never below base) with a label grid as robustness, seven test origins (2017 to 2023), target journal IEEE Access. What was actually run and found is recorded in `outputs/final_*.md` and `ACTIVITY_LOG.md`; where this plan differs from those files, the result files and the log are correct.
