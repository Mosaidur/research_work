# Research Plan: Explainable Machine Learning-Based Forecasting of Bangladesh's Product-Level Export Performance Using 8-Digit HS Code Data

Status: planning document, prepared 2026-12-06. Reference tags [R1]-[R40] point to the reference list in `Literature_Review.docx` (same folder). Nothing in this plan reports a result; all outcomes are expectations to be tested.

## 1. Title

**Explainable Machine Learning-Based Forecasting of Bangladesh's Product-Level Export Performance Using 8-Digit HS Code Data**

## 2. IEEE track

Track 1: Computational Intelligence and Optimization. The paper fits this track because it compares computational-intelligence forecasters (gradient boosting, random forest, recurrent neural networks) with statistical baselines, and includes a model-selection and hyperparameter-optimisation component (search ranges, early stopping, rolling-origin validation) together with explainability of the fitted models.

## 3. Motivation

- Bangladesh's exports are reported by the Export Promotion Bureau (EPB) at a very fine product level (HS-8 tariff lines) and by country, but the Bangladeshi forecasting studies in the reviewed set work on aggregate annual exports [R1][R2], monthly RMG exports [R3] or HS two-digit totals summed over the top ten destinations [R4]. A line-level view is needed to see which products carry growth.
- ML and deep models are reported to be accurate on export series elsewhere [R6][R7], but their evaluation is often under-specified (single split, no split described, unclear in-sample or out-of-sample reporting [R14][R18][R2]).
- Policy users need to know why a forecast is high or low. Explainability tools for tree models (TreeSHAP [R26]) are mature and have been used in export-related forecasting [R7][R18], but not, in the reviewed set, for HS-8 export values.
- Policy context cited in the collection (diversification, LDC graduation) is the reason a product-level, explainable forecast is useful, but this paper does not model policy scenarios; those belong to later work.

## 4. Problem statement

Given the EPB country-wise export archive (fiscal years FY2010-11 to FY2026-27, with partial recent years, released as cumulative July-start periods), how accurately can ML models forecast Bangladesh's export value for individual HS-8 products over future periods, which products show consistently growing exports, and which economic and trade variables explain model predictions in a way that can be checked and trusted?

The difficulty is threefold: (a) the raw files are cumulative and must be de-cumulated into period values; (b) many HS-8 lines are short, sparse or intermittent; and (c) explanations of correlated lag features can be unstable [R27][R30].

## 5. Objectives

1. Build a reproducible, documented HS-8 export panel from the 230 EPB country-wise raw files (parsing, de-cumulation, validation, HS-revision handling).
2. Define forecasting tasks (target, horizon, aggregation level) and a rolling-origin evaluation protocol that avoids leakage.
3. Benchmark statistical baselines (naive, seasonal naive, ETS, ARIMA/SARIMA, optionally Prophet) against ML models (Random Forest, XGBoost, LightGBM) and a recurrent network (LSTM or GRU), with optional N-BEATS or TFT.
4. Identify HS-8 products with consistent export growth using a transparent criterion, and compare that list with model forecasts.
5. Quantify which variables (own lags, seasonality, product and destination structure, and external economic variables if obtained) drive predictions, using TreeSHAP, SHAP summary and dependence plots, feature importance, PDP and ICE.
6. Test how stable the explanations are (across seeds, folds, model types and correlated-feature handling).
7. Release the code, data dictionary and processed (non-sensitive) tables so that the study can be reproduced.

## 6. Research questions

- **RQ1.** How accurately can ML models forecast product-level (HS-8) export values compared with statistical baselines?
- **RQ2.** Which HS-8 products show consistent export growth?
- **RQ3.** Which economic and trade variables influence export performance?
- **RQ4.** Can explainable AI improve the interpretability of export forecasting?

## 7. Research gap (evidence-linked to the review)

All gaps are limited to the 40 papers reviewed (mostly abstract-level reading) and must be re-checked with the six intended Google Scholar queries before they are claimed. See Section 5 of `Literature_Review.docx`.

| Gap | Evidence in the reviewed papers |
|---|---|
| G1. No HS-8 export forecasting for Bangladesh | Bangladesh studies use aggregate annual exports [R1], annual RMG [R2], monthly RMG [R3], HS2 totals over top-ten destinations [R4] |
| G2. Explainability not combined with disaggregated export value forecasting | SHAP/PDP used for aggregate Saudi exports [R7], shrimp price [R18], trade-provision selection [R17]; RF importance for product activation [R16] |
| G3. Weak evaluation designs | Single 75/25 split [R18]; single hold-out [R2]; unclear in-sample vs out-of-sample [R14]; blocked CV recommended in [R40] |
| G4. Sparse and intermittent series not handled in trade forecasting | Methods exist [R20][R21]; ETS unstable with zeros [R37] |
| G5. Unknown best model class for short national-archive series | Evidence from retail and benchmark data [R21][R22], not trade |
| G6. Mixed evidence on exogenous variables | Partner GDP strongest in [R6]; EPU matters in [R5]; GDP did not help the TFT in [R7] |
| G7. Explanation stability rarely tested in trade papers | Caveats in [R11][R27][R30][R32] |
| G8. Cumulative-release de-cumulation not discussed | Not mentioned in any reviewed file; weak claim (abstract-level reading) |
| G9. Consistent growth not tied to forecasts and explanations | Growth discussed at aggregate level [R2][R4] |

## 8. Novelty (how to defend it against the reviewed work)

- **Versus Bangladesh forecasting [R1][R2][R3][R4]:** these are aggregate or HS2-level and mostly classical or two-model comparisons. The paper works at HS-8 with many models and a rolling-origin design. Defence: show line-level counts of series and report accuracy by product group, not only in aggregate.
- **Versus SHAP in export or trade forecasting [R7][R17][R18]:** those papers explain aggregate exports, trade-provision selection or the price of one product to one destination. This paper explains HS-8 value forecasts and tests explanation stability. Defence: report the stability checks (seed, fold, model, correlated-feature groups) that the cited method papers call for [R27][R30].
- **Versus product-activation work [R15][R16]:** those papers classify whether a country starts exporting a product. This paper forecasts values of products already exported. Defence: state the difference in task and data explicitly, and do not claim to improve activation prediction.
- **Versus generic forecasting benchmarks [R21][R22]:** those are retail and benchmark datasets. This paper gives evidence on a national export archive with short, sparse series. Defence: the contribution is the evidence on this data type, not a new algorithm.
- **Do not claim:** a new algorithm, causal effects, or that this is the first study of its kind in any absolute sense. Claims are conditioned on the Google Scholar re-check.
- **Possible additional angle (design choice, not from the files):** handling of cumulative-release de-cumulation as a documented data contribution (gap G8, weak).

## 9. Our contributions (bullets)

- A reproducible pipeline from the raw EPB country-wise workbooks to a validated HS-8 panel, with documented rules for de-cumulation, revisions, negatives and zero-versus-missing.
- A rolling-origin benchmark of statistical, tree-ensemble and recurrent models at HS-8 level, with multiple error metrics (MAE, RMSE, sMAPE, MASE, WAPE) and Diebold-Mariano comparisons.
- A consistent-growth screen for HS-8 products and a comparison of that screen with model forecasts.
- An explainability analysis using TreeSHAP, SHAP summary and dependence plots, feature importance, PDP and ICE, with explicit stability and correlation checks.
- An ablation study of which feature groups matter (lags and seasonality, product and destination structure, external variables where obtained).
- Open code and a data dictionary.

## 10. Hypotheses and expected results

These are expectations to be tested. No numbers are claimed; the study may refute any of them.

- **H1 (accuracy).** Global tree-ensemble models (LightGBM, XGBoost, Random Forest) will be at least competitive with ETS and ARIMA at HS-8 level and are expected to do better on products with enough history, based on evidence from product-level, sparse and small-sample settings [R11][R15][R21]. They may not beat a seasonal naive baseline on very sparse lines [R20][R37].
- **H2 (deep models).** LSTM/GRU will not clearly outperform ETS and tree models given the small number of points per series [R22]; it may help only when trained as a global model across many series (to be tested).
- **H3 (growth).** A small subset of HS-8 lines will meet a strict consistent-growth criterion; the share is unknown and depends on the criterion chosen. Forecast and criterion are expected to agree more for high-value, long-history lines.
- **H4 (drivers).** Recent lags and seasonal position will dominate SHAP importance, as in other export and macro forecasts [R7][R31]; external variables (for example exchange rate or partner demand) are expected to add value for some product groups and not others, given the mixed evidence [R5][R6][R7].
- **H5 (explanation stability).** SHAP rankings of the top features are expected to be stable across seeds for tree models, but groups of correlated lag features will trade importance among themselves [R27][R30]; grouping them is expected to improve stability.
- **H6 (agreement of tools).** TreeSHAP, permutation importance and Random Forest importance [R35] are expected to agree on the leading features and to differ on correlated ones.

Expected outcomes: a ranked benchmark with confidence statements from Diebold-Mariano tests (small-sample caveat [R11][R39]); a list of consistently growing HS-8 products with their data support; a set of explanation figures; and a clearly stated list of limits.

## 11. Proposed paper organization (IEEE-style, about 6-8 pages, double column)

| Section | Content | Approx. length |
|---|---|---|
| Abstract and keywords | Problem, data, models, evaluation, explainability, main findings (filled after experiments) | 150-200 words |
| I. Introduction | Motivation, gap, RQs, contributions | 0.75 page |
| II. Related work | Bangladesh export forecasting; ML export/trade forecasting; explainability in economic forecasting; sparse series and hierarchies | 1 page |
| III. Data | EPB archive, fields, cumulative structure, de-cumulation, HS-revision handling, panel construction, filters | 1 page |
| IV. Methodology | Forecasting task, features, models, training and tuning, rolling-origin design, metrics, Diebold-Mariano | 1.5 pages |
| V. Explainability framework | TreeSHAP, summary and dependence plots, PDP/ICE, stability protocol, correlated-feature handling | 0.75 page |
| VI. Results and discussion | RQ1 to RQ4 results, ablations, robustness, product-group analysis | 1.5-2 pages |
| VII. Limitations and threats to validity | See Section 16 | 0.25 page |
| VIII. Conclusion and future work | Findings, implications, future scope | 0.25 page |
| References | About 30-40 references | 0.5 page |

## 12. Work plan / timeline (weeks; an assumption to be adjusted)

| Weeks | Activity | Output |
|---|---|---|
| 1 | Install Python and tools; re-run the six Google Scholar queries and update the literature review | Working environment; updated gap check |
| 2-3 | Inventory the 230 files; parse filenames; inspect the older xls layout | File inventory table; parser v0 |
| 3-5 | Full parsing; validation against the Country Summary sheet and parent-child sums; de-cumulation; HS-revision decisions | Clean long table and data dictionary |
| 5-6 | Panel construction, filters, EDA, growth-criterion definition | EDA figures; panel files |
| 6-8 | Baselines (naive, ETS, ARIMA/SARIMA, optional Prophet) with rolling-origin evaluation | Baseline results |
| 8-10 | Feature engineering; Random Forest, XGBoost, LightGBM; tuning | ML results |
| 10-11 | LSTM/GRU (and optional N-BEATS or TFT) | Deep-model results |
| 11-12 | Statistical comparison (Diebold-Mariano), error analysis by product group | Comparison tables |
| 12-14 | Explainability: TreeSHAP, summary and dependence plots, PDP/ICE, stability checks | Explanation figures |
| 14-15 | External variables (obtain, validate, ablate) | Ablation results (if data are obtainable) |
| 15-18 | Writing, figures, internal review | Draft paper |
| 18-19 | Reproducibility check on a clean machine; submission package | Final paper and repository |

## 13. Risks and mitigation

| Risk | Mitigation |
|---|---|
| Older .xls files have a different layout from the inspected .xlsx | Profile every file in week 2; write format-specific readers; keep a parse log and fail loudly on unknown layouts |
| Cumulative releases and revisions produce negative period values | Flag and report negatives; rule-based correction or exclusion documented; sensitivity analysis |
| HS code revisions break series continuity | Concordance at a coarser level or restrict to codes stable over the window; report coverage lost |
| Many HS-8 series are short or sparse | Minimum-history filter; intermittent baselines [R20]; report results by sparsity class |
| Deep models overfit short series | Global models, early stopping, simple baselines retained [R22] |
| External variables are not verified data and may not be obtainable at the needed frequency | Treat as optional ablation; document sources and licences; main results do not depend on them |
| SHAP values unstable with correlated lags | Grouped features, stability protocol, report as model explanation not causal [R11][R27][R30] |
| No Python on the author's machine, blocked pip noted elsewhere in the project | Install a distribution early; use a virtual environment; verify package installation in week 1 |
| Novelty claim overturned by an unseen paper | Re-run the six Scholar queries; adjust claims to evidence |
| Repository size (about 421 MB raw) | Keep raw data outside git or use Git LFS; commit processed parquet and code |

## 14. Future scope

- Hierarchical forecast reconciliation across HS-2, HS-4, HS-6 and HS-8 and across destinations [R19].
- Destination-level (country by HS) models and market-diversification analysis (other planned papers).
- Probabilistic forecasts and prediction intervals.
- In-year nowcasting from partial-fiscal-year cumulative releases.
- Scenario analysis (for example LDC graduation) using explainable models with policy variables.
- Foundation-model baselines for time series (present in the collection but not reviewed here).
- Causal or counterfactual explanation methods [R32], once suitable identification is available.

## 15. Threats to validity

- **Internal.** Errors in parsing, de-cumulation or code concordance could create artificial patterns; mitigated by validation against totals and a documented parse log. Leakage through lag or rolling features is prevented by constructing features only from data available at the forecast origin.
- **Construct.** "Export performance" is operationalised as export value in US dollars (and possibly growth), which mixes price and quantity; quantity was not verified in the files, so volume effects cannot be separated. Nominal values reflect inflation and exchange-rate effects unless adjusted.
- **External.** Results are for Bangladesh's EPB data and one time window that includes COVID-19 and recent disruptions; they may not generalise to other countries or periods.
- **Statistical.** Few test origins per series and small samples limit the power of Diebold-Mariano tests [R11][R39]; multiple comparisons across many models and products require care. Metrics such as MAPE and sMAPE are unstable near zero [R22], so MASE and WAPE are also reported.
- **Explanation validity.** SHAP describes the model, not the world, and is not causal [R11]; correlated features can distort attributions [R26][R27]; explanations can depend on seeds and the validation scheme [R30].
- **Literature.** Most reviewed papers were read at abstract level, and quartiles are claimed, not verified; the gap statements need a Google Scholar re-check.
- **Data availability.** The EPB archive's licence and redistribution terms were not checked; releasing processed tables may need permission.
