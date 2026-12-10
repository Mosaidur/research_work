# Paper 3: novelty statement, ethics and IEEE checklists, claim-evidence audit (draft status, 2026-12-10)

Internal file; not part of the submission. Items marked OPEN need action before submission.

## 1. Novelty statement (for the cover letter and introduction)

What is new: (a) a documented HS-8 export panel for Bangladesh (15 fiscal years, 5,347 codes) with leakage, label-recomputation and code-continuity checks; (b) a pre-specified, time-ordered benchmark of rules, classical time-series models, regularised and tree-based learners, with a shuffled-label no-skill level, chapter-clustered bootstrap, origin-level bootstrap and Holm correction; (c) a measured result for Bangladesh product-level high-growth prediction (lift about 1.16 against 1.03 no-skill; rules and time series at chance); (d) evidence on label strictness, market-structure features and what the models use. What is not new: the model families and the product-level ML approach, which follow prior work [4, 5, 7, 8]. The claim is an evidence-based benchmark and a negative or small-effect finding, not a new algorithm. Prior-work check (OPEN): a final literature search for Bangladesh HS-8 high-growth prediction should be repeated at submission time.

## 2. Ablations and robustness already run

Feature groups (stage 8); rich against base and pruned features (R1, R5); labels: thresholds 20-50%, horizons 1-3 (R4, R4b); base size, never-below rule, filling the FY2017-18 gap, training without 2015-16 (stage 7); Taka label, region and exchange-rate features (stage 4); time-series baselines (R2); ensembling and chapter intercepts (R3). OPEN: final models with base-size variants and with or without FY2022-23; GRU (optional).

## 3. Research-ethics checklist

| Item | Status | Note |
|---|---|---|
| Human participants or personal data | N/A | Aggregate national export statistics by product and country; no individuals or firms |
| Data source and permission | OPEN | EPB tables supplied by the author; terms of use and redistribution rights not confirmed; the EPB page could not be opened (certificate error) |
| Data provenance statement | OPEN | Collection method text from EPB still missing (C4) |
| Data availability | OPEN | Decide what can be released (code yes; derived HS-8 panel subject to EPB terms) |
| Conflicts of interest and funding | OPEN | To be completed by the author |
| Authorship and contributions | OPEN | Author list and roles to be completed |
| Use of writing, coding or analysis tools | OPEN | Disclose according to the target journal's policy (C5); to be stated by the author in the form the journal requires |
| Fabrication and selective reporting | Controlled | Hypotheses pre-specified (plan_final_runs.md); negative results reported; exploratory choices (pruned set) labelled |
| Similarity or plagiarism check | OPEN | Run the journal's or the institution's tool on the final text |
| Policy and harm | Low | Rankings are described as short lists, not forecasts; no firm-level targeting |

## 4. IEEE-style compliance checklist (journal not yet chosen, C1)

| Item | Status |
|---|---|
| Abstract 150-250 words, keywords | Draft meets it; recount for the chosen journal |
| Structure (introduction, related work, data, method, results, discussion, limitations, conclusion) | Done |
| Figures at 300 dpi with captions, tables numbered | Done (5 figures, 3 tables); check readability at column width |
| Equations and notation | OPEN: define lift, PR-AUC, Holm and the label formally in the method section |
| Reference format (IEEE numeric) | OPEN: current list uses the project numbering; reformat in sequential order of citation |
| Reference verification (DOI, authors, year, venue) | OPEN (B10.1); [31] unverified |
| Page and word limit, template (IEEEtran) | OPEN until the journal is chosen |
| Data and code availability statement | OPEN (placeholder) |
| Rejection-risk review | See section 6 |

## 5. Claim-evidence audit (every number in the manuscript and its source)

| Claim in the manuscript | Source file | Status |
|---|---|---|
| 5,347 codes; 9,565 rows; prevalence 0.237; origins 2013-2023 | outputs/final_r0_panel_checks.md | Verified in live run |
| Parsed totals US$24.2bn to 52.1bn | ACTIVITY_LOG B3.4 | FY2022-23 total unverified (OPEN) |
| Edition-change births 10%, prevalence 0.241 to 0.237; 48% gaps; FY2017-18: 888 codes, 1.7%, 69% return | stage5 and stage6 result files | Verified in live runs; cause unconfirmed |
| Lift, AUC and top-50 values in Table 1 | final_r1a/b/c, final_r5, answer tables | Live-session values; rounding as recorded; AUC for ridge 0.544 etc. from the R1 output |
| H1 supported for all 27 rows, Holm p below 0.03 | final_r5_tests_results.md | Verified (0.013 to 0.027) |
| H5: CatBoost +0.153 (0.05 to 0.28), Holm 0.032; others Holm 0.06 to 0.11 | final_r5_tests_results.md | Verified |
| Origin-level bootstrap: +0.153 (0.03 to 0.28) | final_r4b_r5b_results.md | Verified |
| H2 random forest +0.048, Holm 0.007; H3 differences -0.021 to +0.002 | final_r5_tests_results.md | Verified |
| Time-series lifts 0.965 to 1.042, AUC 0.47 to 0.52 | final_r2_timeseries_results.md | Verified |
| Rank average 1.171, stack 1.136, chapter intercepts +0.008 | final_r3_extras_results.md | Means read from screen; per-origin rows not captured |
| Table 3 and Figure 3 values; AUC 0.543 to 0.665 | final_r4_labels_results.md, final_r4b_r5b_results.md | Verified |
| Accuracy 0.67-0.75 vs 0.766; top-50 precision 32-34%; recall 0.074 | final_r4b_r5b_results.md | Verified |
| Brier skill -0.04 to -0.09; top fifth predicted 0.38 vs observed 0.28 | r4b_r5b and r5 files | Verified |
| SHAP shares and features; top-50 track record 1.31; Jaccard 0.22; 21 of 50 stable | final_r6_r7_results.md | Top two SHAP values approximate (screen cut); check in saved run |
| All numbers come from live Kaggle sessions, not a saved version | ACTIVITY_LOG | OPEN: regeneration test (B10.2) |

## 6. Rejection-risk review

| Risk | Reviewer reaction | Handling in the draft |
|---|---|---|
| Small effect | "Not useful" | Framed as benchmark and screening aid; no accuracy claims |
| Test years few (7) | Wide uncertainty | Origin-level bootstrap reported; spread stated |
| Pruned set chosen on test years | Selection on test | Labelled exploratory; not used for hypothesis tests |
| Label is partly rebound | "Not true growth" | Stated in 5.6 and limitations |
| Data provenance not fully documented | Reproducibility | EPB method text and licence OPEN |
| Single country, single source | Generalisation | Stated in limitations |
| Interactive-session results | Reproducibility | OPEN: saved version run |
| Novelty vs product-space ML papers | Incremental | Position as benchmark and Bangladesh evidence |
