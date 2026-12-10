# Complete Paper Plan

**Working title:** Predicting High-Growth Export Products from Product-Level Trade Data: Evidence from Bangladesh

## 1. Positioning

| Item | Decision |
|---|---|
| Paper type | Empirical forecasting and applied development economics |
| Problem | Identify, from past product-level exports, which products will be high-growth in the next period |
| Why now | Bangladesh's export basket is concentrated in garments and the country is preparing for graduation from least-developed-country status; diversification evidence is needed |
| Gap | No product-level predictive study of Bangladeshi exports; high-growth identification is not framed as a supervised task in the reviewed literature; short panels and small-base growth artefacts are rarely handled explicitly |
| Contribution | (1) a documented pipeline from EPB releases to a product-by-year panel; (2) a high-growth label with a minimum-base rule and a sensitivity grid; (3) a leakage-free comparison of four tree-based learners against statistical baselines; (4) a ranked, stability-checked list of emerging products |
| Target outlets | Q1 journals in forecasting, development and trade economics, or applied machine learning in economics (shortlist and verify in skill 17) |

### Novelty (to be proven by the novelty matrix and ablations, skill 24)

1. Supervised framing of high-growth product identification on official Bangladeshi product-level data.
2. A high-growth label with a minimum-base and consistency rule, with a published sensitivity grid and ablation.
3. A fair comparison ladder (rule-based, classical time series, econometric, regularised linear, standard machine learning, tree ensembles, six further methods) under forecast-origin-safe evaluation, with a value-of-complexity table.
4. A stability-checked ranked list of emerging products and chapters, with SHAP-based explanation.

### Ethics and journal standard

Research ethics follow skill 22 and, for an IEEE journal, the rules book in skill 23, including disclosure of any generated content in the acknowledgments. The final deliverable is a complete manuscript in Word format (`Paper3_Final.docx`) plus PDF.

## 2. Research questions

- RQ1. Which products show consistent export growth?
- RQ2. Can historical trade patterns predict future high-growth products?
- RQ3. Which product categories show emerging export opportunities?
- RQ4. How do models compare under blocked, forecast-origin-safe evaluation?

## 3. Section-by-section outline (with target length for about 9,000 words)

| Section | Content | Words | Exhibits |
|---|---|---|---|
| Abstract | Problem, gap, data, design, results, implication | 200 | |
| 1 Introduction | Concentration and graduation context; gap; RQs; contributions | 900 | |
| 2 Related work | Export forecasting; ML for export opportunities; product space and diversification; evaluation practice; Bangladesh context | 1,300 | Literature positioning table |
| 3 Data | EPB source, structure, coverage, cleaning, reconciliation, descriptive facts | 1,100 | Coverage figure, concentration figure, data table |
| 4 Methods | Label, features, models, validation, metrics, tests, explanation | 1,800 | Pipeline diagram, label table |
| 5 Results | RQ1 growth patterns; RQ2 prediction; RQ4 comparison; RQ3 ranking | 2,000 | Main results table, per-origin plot, ranking figure, SHAP plot |
| 6 Robustness | Thresholds, horizon, HS level, partial-year treatment, constant dollars | 700 | Sensitivity table |
| 7 Discussion | Findings, comparison with prior work, policy use, limits | 900 | |
| 8 Conclusion | Answers to RQs, practical takeaway | 300 | |
| Appendices | Data dictionary, hyperparameters, extra tables, reproducibility | not counted | |

## 4. Analytical design in brief

- Panel: HS-6 products by fiscal year (main), HS-4 and HS-8 (robustness), HS-2 for context.
- Label: high-growth if CAGR over the label window exceeds a threshold g*, with minimum base B_min at the origin, consistency c* (share of years with positive growth), or top-share q in the cross-section. A grid over (g*, q, B_min, c*) is reported.
- Features at origin t: lagged values and growth rates, volatility, trend slope, share in total exports, market count and concentration, chapter indicators, age in the panel.
- Models: Random Forest, Gradient Boosting, XGBoost, LightGBM.
- Conventional comparison methods (a ladder from simple to complex, same folds and metrics for all):
  - A. Rule-based: last-value persistence, historical mean growth, drift, trailing-CAGR rank rule, label persistence.
  - B. Classical time series: simple exponential smoothing, Holt, damped trend, ETS, ARIMA, Theta, and an average of ETS, ARIMA and Theta.
  - C. Econometric panel: pooled AR(1) growth persistence, chapter fixed-effects regression, OLS, logit and probit.
  - D. Regularised linear: Ridge, Lasso, Elastic Net, penalised logistic regression.
  - E. Other machine learning: single decision tree, k-nearest neighbours, SVM, shallow neural network.
  - G. Six additional methods: Extra Trees, CatBoost, multilevel mixed-effects model (chapter and heading levels), hierarchical forecast reconciliation across HS levels (bottom-up, top-down, MinT), a global GRU network, and a stacked ensemble. The list is closed at six.
- Compute: heavy model runs execute in Kaggle notebooks, driven by the Kaggle command-line tool, with derived tables in a private Kaggle dataset; code, seeds, package versions and dataset version are logged for reproducibility.
- Comparison design: common covered set plus each method's own set, a value-of-complexity table (gain of each rung over the previous one), and a model confidence set across all methods. The purpose is to show where any improvement comes from and to make the accuracy claim hold against fair, well-tuned alternatives.
- Validation: expanding window by forecast origin with an embargo gap; inner time-ordered tuning.
- Metrics: MAE, RMSE, Spearman; precision, recall, PR-AUC, Brier; precision@K, NDCG@K.
- Tests: Diebold-Mariano with small-sample correction; block bootstrap intervals; false-discovery control.
- Explanation: TreeSHAP on the final model, with stability across origins.

## 5. Evidence required before writing

1. Data profile and reconciliation report (Phase 3 of the implementation plan).
2. Final panel with the number of usable products per origin.
3. Main result tables and per-origin plots.
4. Sensitivity grid.
5. Verified references (top 30 list).

## 6. Risks and fallbacks

| Risk | Fallback |
|---|---|
| Too few origins for stable evaluation | Pool horizons, report per-origin, state limits, emphasise ranking evidence |
| Conventional methods match the tree ensembles | Report it as a finding (simple methods suffice for short panels), emphasise ranking and stability evidence; the ladder makes this result informative rather than disappointing |
| No model beats baselines | Reframe as an evaluation paper on how hard short-panel growth prediction is, with a strong benchmark |
| Parsing of old `.xls` layouts fails | Use LibreOffice conversion to `.xlsx` and re-parse |
| Missing FY2022-23 full year | Treat as missing, test imputation and exclusion, report both |
| Reclassification breaks | Use HS-6 concordance, flag and test exclusion |

## 7. Deliverables

Cleaned data tables, code repository, figures and tables, full manuscript, supplementary appendix, cover letter, response-ready review log.

---
Scope update (2026-12-10): the study uses HS-8 data only (no 2/4/6-digit tables or hierarchical reconciliation), a single pre-specified label (horizon 2, 20% a year, base at least US$100,000, never below base) with a label grid as robustness, seven test origins (2017 to 2023), target journal IEEE Access. What was actually run and found is recorded in `outputs/final_*.md` and `ACTIVITY_LOG.md`; where this plan differs from those files, the result files and the log are correct.
