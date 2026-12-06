# Research Plan: A Machine Learning-Based Intelligent Decision Support Framework for Bangladesh's Export Performance Analysis and Strategic Forecasting

**Target venue track:** IEEE Track 6, Computational Intelligence for Industry and Society (specific conference and deadline not yet fixed; confirm the call for papers before scheduling).
**Companion files:** Literature_Review.docx (40 reviewed papers, references cited here as [n]) and implementation_plan.md.
**Status of evidence:** this plan makes no result claims. All numbers quoted from the literature are what the cited authors claim, and most of those papers were read at abstract level only (see Literature_Review.docx, Section 1.2).

## 1 Motivation
- Bangladesh's exports are concentrated: the reviewed policy papers describe a narrow, garment-dominated base [38] and heavy dependence on the EU and UK, about 56% of merchandise exports in FY2023-24 according to a search snippet of [40] (to be verified).
- LDC graduation is due in November 2026 according to the abstract of [39]. Planners and exporters therefore need timely, product-level and market-level forecasts and a way to explore them, not only annual aggregate projections.
- The Export Promotion Bureau (EPB) releases country-wise export data as cumulative July-start fiscal-year files (230 files, FY2010-11 to FY2026-27 in the local collection). Raw spreadsheets are hard to use for planning: hierarchy is encoded in rows, periods are cumulative, labels are in Bengali and English, and files are split into parts.
- Research on forecasting exports is plentiful ([1] to [7]) but, in the 170 papers screened, none presents a decision-support system or tests whether forecasts help users decide.

## 2 Problem statement
Decision-makers (policy analysts, trade promotion officers, exporters' associations, researchers) lack a single, transparent tool that converts raw EPB releases into clean product-by-destination histories, calibrated forecasts with uncertainty, an in-year view of how the current fiscal year is tracking, and explanations of what drives the numbers. Existing Bangladesh studies forecast aggregate or sector series with one or two models ([3], [8], [9]) and report accuracy only. The problem is to design, build and evaluate an end-to-end framework that turns EPB export data into actionable intelligence and to test whether it is usable for product-level export decisions.

## 3 Objectives
1. Build a reproducible pipeline that parses, validates, de-cumulates and organises the EPB country-wise files into a panel at HS2, HS4, HS6 and HS8 by country level.
2. Develop and compare forecasting models (seasonal naive, ETS and ARIMA, gradient boosting, optional deep and foundation models) under rolling-origin evaluation, with a per-series model-selection policy.
3. Provide hierarchically coherent forecasts (country to HS roll-ups) and in-year nowcasts from partial fiscal-year releases.
4. Add clustering-based product and market segments and SHAP-based explanations.
5. Deliver an interactive dashboard (overview, product explorer, forecast viewer with intervals, market view, segment view, explanation view, data-quality view).
6. Evaluate forecast accuracy, interval calibration and dashboard usability (SUS, task completion time) with a small set of target users.

## 4 Research questions
- **RQ1.** How can export data be transformed into actionable business intelligence?
- **RQ2.** Can predictive models improve export planning?
- **RQ3.** How can an intelligent dashboard support product-level export decisions?
- **RQ4.** How can historical export patterns support strategic planning?

Mapping: RQ1 to Steps 2 to 4 and 9 of the implementation plan (pipeline and dashboard); RQ2 to Steps 5 to 8 (models and evaluation); RQ3 to Step 9 and the usability study; RQ4 to the clustering, segment and explanation components.

## 5 Research gap (evidence-linked)
1. **No decision-support system among the 170 papers.** A text search for dashboard, decision support and business intelligence found only relevance remarks in two files (Kleinberg 2015 and Mishra 2021 in papers_new), not systems. Closest: a supply-chain forecasting process framework [11] and an export recommender method [37]. (Limit: the collection was built for forecasting and diversification; the five Google Scholar queries in Literature_Review.docx Section 5.2 must still be run.)
2. **No product-by-destination forecasting benchmark for Bangladesh.** Bangladeshi studies are aggregate or sector level [3], [8], [9], or firm level [10].
3. **Accuracy-only evaluation.** Trade forecasting papers [1] to [6] report error metrics, not user tasks or decision quality.
4. **Point forecasts dominate** in the trade applications as read from abstracts, although probabilistic methods exist [21], [24].
5. **Nowcasting from cumulative partial-year releases is untested at product level**; [12] to [14] use macro or world aggregates.
6. **Reconciliation has an export precedent for Switzerland [15] but none for Bangladesh.**
7. **Explanations are not tested with users** [31] to [35], and the field disputes post-hoc explanation versus interpretable models [34].

## 6 Novelty
- A decision-support framing for Bangladesh export data: pipeline, models, explanations and dashboard evaluated together, rather than one more model comparison.
- In-year nowcasting that exploits the cumulative release structure of the EPB files (a data-specific feature; novelty to be re-checked after the extra literature search).
- Coherent country-to-HS forecasts for an LDC exporter with concentrated, sparse series (combining [15], [16], [24]).
- A small usability evaluation (SUS and task completion time) of a forecasting dashboard for export decisions, which none of the 170 papers reports.

## 7 Our contributions
- A documented, reproducible parsing and cleaning pipeline for the EPB cumulative country-wise files, including de-cumulation, revision handling, Bengali month normalisation and HS-hierarchy validation.
- A benchmarked forecasting module with per-series model selection and hierarchical reconciliation, evaluated with MAE, RMSE, sMAPE, MASE, WAPE, interval coverage and Diebold-Mariano tests.
- An in-year nowcasting component for the current fiscal year.
- Segment and explanation modules (K-Means or hierarchical clustering; SHAP).
- An open-source prototype dashboard, with a data-quality page that exposes provenance and uncertainty.
- A usability study protocol and results (reported honestly whatever they show).

## 8 Hypotheses and expected results (expectations only, no numbers)
- **H1.** Gradient-boosting models, global across series, will match or beat seasonal naive and ETS on many mid-sized series, while ETS or seasonal naive will remain competitive on short or sparse ones; this is consistent with mixed rankings in [8], [23], [27]. Expected outcome: no single model family wins everywhere, so a per-series selection policy is useful.
- **H2.** Reconciliation will improve or at least not worsen accuracy at upper levels and give coherent roll-ups, as claimed for Swiss exports [15] and in the reviews [16], [17]. Expected outcome: gains are larger for aggregate nodes than for sparse bottom series.
- **H3.** In-year nowcasts using the partial fiscal-year cumulative value will be more accurate than a forecast made only from past complete years as the year progresses. Expected outcome: error shrinks as more months are released.
- **H4.** Prediction intervals from quantile or conformal methods will under-cover on shock periods (COVID-19, FY2025 disruptions) unless recalibrated. Expected outcome: coverage reported honestly by horizon.
- **H5.** Users will complete product-level tasks faster and with fewer errors with the dashboard than with raw spreadsheets, with acceptable SUS scores. Expected outcome: effect size unknown; the sample will be small and results will be reported as exploratory.
- **H6.** SHAP will show recent values (lags) and seasonality as the main drivers, as reported in [1], with partner and product attributes adding little at short horizons. This is an expectation to test, not a finding.

## 9 Proposed IEEE-style paper organisation
1. Abstract and Index Terms (decision support, export forecasting, machine learning, dashboard, Bangladesh).
2. I. Introduction: motivation, gap, contributions.
3. II. Related Work: export and trade forecasting, nowcasting, hierarchical forecasting, explainability, decision-support and trade intelligence (to be expanded after the extra searches).
4. III. Data and Preprocessing: EPB files, parsing, de-cumulation, harmonisation.
5. IV. Framework Architecture: layers, model pool, selection policy, reconciliation, nowcasting, segmentation, explanation.
6. V. Dashboard Design: pages, interaction, uncertainty display.
7. VI. Experimental Setup: splits, metrics, baselines, usability protocol.
8. VII. Results and Discussion: accuracy, calibration, nowcast, explanations, usability.
9. VIII. Limitations and Threats to Validity.
10. IX. Conclusion and Future Work.
11. References (IEEE style).
Length target: confirm the page limit in the call for papers (typically a few pages for IEEE conferences; not verified here).

## 10 Work plan and timeline (relative weeks; adjust after the venue deadline is known)
| Weeks | Work | Output |
|---|---|---|
| 1 | Install Python and tools (Python is not installed now); profile all 230 files, including the older .xls | Data inventory table |
| 2-3 | Parser, validation, de-cumulation, cleaning | Long-format parquet, data-quality report |
| 3-4 | Panel construction, aggregation levels, hierarchy, splits | Feature store, split config |
| 4-6 | Baselines, ETS and ARIMA, LightGBM and XGBoost, rolling-origin runs | Baseline accuracy tables |
| 6-7 | Nowcasting, reconciliation, intervals | Coherent forecasts and coverage tables |
| 7-8 | Clustering, SHAP | Segments and explanation plots |
| 8-9 | Optional deep and foundation models (only if time allows) | Extra benchmark rows |
| 9-11 | Dashboard build, tests, packaging | Running prototype |
| 11-12 | Usability study (recruit, run, analyse) | SUS and timing data |
| 12-14 | Writing, figures, internal review | Draft paper |
| 14-15 | Revision, reproducibility check, submission | Submission package |
Parallel task: run the five Google Scholar queries in week 1 to 2 and extend the literature review.

## 11 Risks and mitigation
| Risk | Effect | Mitigation |
|---|---|---|
| Older .xls files have a different layout (not yet inspected) | Parser breaks for early years | Profile all files in week 1; write layout-specific readers; log unparsed files |
| Cumulative releases revise earlier values; differencing gives negatives | Wrong monthly series | Flag negatives; keep release vintages; model on cumulative-consistent values; report share of flagged cells |
| Monthly detail may not exist at HS8 or for all periods (not verified) | Frequency of the panel unclear | Decide frequency after inventory; fall back to annual and partial-year features |
| HS revisions across the period | Broken product histories | HS6 concordance; evaluate at HS4 and HS6 where concordance is reliable |
| Quantity not verified in files | Unit value analysis impossible | Treat value-only; list as a limitation |
| Short histories (about 16 fiscal years) | Overfitting of deep models | Prefer global GBM and statistical models; deep models optional and gated by evidence |
| Many sparse or zero series | Metric instability | MASE and WAPE; intermittent-demand baselines; hierarchy for aggregation |
| Python not installed on the author's machine | Delay | Install in week 1; document versions |
| Small user pool for usability study | Weak statistics | Report as exploratory; use SUS with confidence interval; recruit 8 to 12 if possible |
| Novelty overlap with unseen decision-support literature | Reviewer objection | Complete extra Scholar searches before writing |
| Data licence or redistribution limits (EPB terms not checked) | Cannot publish data | Publish code and derived aggregates only after checking terms |

## 12 Future scope
- Add monthly or quantity fields if verified, and unit-value analysis.
- Add exogenous drivers (exchange rate, partner demand, tariff or LDC scenario variables) and scenario analysis for graduation.
- Add mirror data from UN Comtrade for competitor benchmarking.
- Extend to the import side and to the other four planned papers' outputs (diversification, high-growth products, market concentration).
- Evaluate foundation models and graph methods more fully.
- Longitudinal field deployment with feedback from trade promotion staff.

## 13 Threats to validity
- **Internal:** leakage through random cross-validation (mitigated by rolling origin, per [28]); tuning on test data (nested design); data revisions treated as final.
- **Construct:** de-cumulation artefacts; HS concordance errors; US$ nominal values mixing price and volume effects.
- **External:** one exporter, one source, one decade of data with large shocks; results may not transfer to other countries.
- **Conclusion validity:** multiple comparisons across many series and models (report aggregate and per-level results, use DM tests with caution since the test compares forecasts, not models [29]).
- **Usability study:** small and non-random sample, demand effects, learning effects (mitigated by task order randomisation).

## 14 Stakeholders, users and usability evaluation plan
**Stakeholders:** EPB and Ministry of Commerce analysts; BGMEA and other trade associations; exporters and market-access consultants; academic researchers; development partners.
**User roles and tasks:**
- Policy analyst: view national and chapter trends, compare fiscal years, read the nowcast.
- Exporter or association officer: find a product, see top destinations, see the forecast and interval.
- Researcher: inspect data quality, model comparison, explanations.
**Evaluation design (draft, subject to ethics approval or institutional guidance):**
1. Recruit target users (aim 8 to 12; availability unknown).
2. Define 6 to 8 realistic tasks (for example "which three destinations drive growth in HS chapter X", "is the current fiscal year ahead of last year for product Y", "what is the forecast range for next fiscal year").
3. Compare dashboard against the raw spreadsheet or a simple pivot workflow, within-subject with counterbalanced order.
4. Measure task completion time, task success, errors, and System Usability Scale (SUS) after use; collect open comments.
5. Include an uncertainty-comprehension question per forecast task to check whether intervals are understood.
6. Report descriptive statistics and confidence intervals; state the limitation of small samples.
7. Obtain informed consent, collect no personal data beyond role and experience, and store results anonymised.
