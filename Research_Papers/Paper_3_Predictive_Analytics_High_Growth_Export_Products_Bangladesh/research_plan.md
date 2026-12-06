# Research Plan: A Predictive Analytics Framework for Identifying High-Growth Export Products in Bangladesh Using Product-Level Trade Data

Bracketed numbers such as [22] refer to the reference list in Literature_Review.docx (same folder). Nothing in this plan is a result; all outcomes are expectations to be tested.

## 1. Title

A Predictive Analytics Framework for Identifying High-Growth Export Products in Bangladesh Using Product-Level Trade Data

## 2. IEEE track

Track 6: Computational Intelligence for Industry and Society.

## 3. Motivation

Bangladesh's export basket is concentrated in garments, and policy papers in our collection stress the need for diversification and note LDC-graduation implications [32][33][34]. Policy teams and exporters need a short, defensible list of products whose exports are likely to keep growing, and the Export Promotion Bureau (EPB) publishes country-wise export files with HS-coded product values. Existing Bangladesh studies in the collection forecast aggregate or RMG-level exports [4][5], describe sector growth [12] or discuss policy [32][33]; none of the 40 reviewed papers uses product-level data to predict which products will be high-growth. A transparent, reproducible framework that combines simple growth statistics (CAGR, YoY, consistency) with predictive models fills this practical need.

## 4. Problem statement

Given historical product-level export values for Bangladesh by fiscal year, (a) identify products that have shown consistent, non-trivial export growth, and (b) predict which products will be high-growth in the next period, using only information available at the forecast origin. The task is difficult because panels are short (at most about 14 complete fiscal years, to be verified), growth rates are unstable for small-value products, and new products enter and exit.

## 5. Objectives

1. Build a clean product x fiscal-year export panel from the EPB country-wise files (HS-6 and HS-8).
2. Define growth indicators (CAGR, year-over-year growth, trend slope, consistency) and a high-growth label that guards against small-base artifacts.
3. Identify and rank products with historically consistent growth.
4. Train and compare Random Forest, Gradient Boosting, XGBoost and LightGBM, against naive, linear and ARIMA/ETS baselines, for regression (growth or value), classification (high-growth yes/no) and ranking.
5. Produce a ranked list of emerging export opportunities by HS chapter and product, with uncertainty and sensitivity checks.
6. Release a reproducible pipeline (code layout and documentation).

## 6. Research questions

- RQ1. Which products have shown consistent export growth?
- RQ2. Can historical trade patterns predict future high-growth products?
- RQ3. Which product categories have emerging export opportunities?
- RQ4. How do different predictive models compare?

## 7. Research gap (evidence-linked)

- G1. High-growth identification as a supervised prediction task is not defined in any of the 40 selected papers; related work predicts export values ([1]-[9]) or RCA-based activation of new products ([22]-[28]). Confirm with the planned Google Scholar queries.
- G2. No Bangladeshi product-level predictive study appears in the collection: [4] and [5] are aggregate or RMG-level, [12] is descriptive, [32] and [33] are policy papers.
- G3. Small-base artifacts in growth labels are not discussed in the abstracts we could read (an observation about what was readable, not proof of absence).
- G4. Evaluation rigor: [2] and [5] use single splits while [35] recommends blocked designs and [36] warns the DM test compares forecasts, not models.
- G5. A head-to-head comparison of RF, GB, XGBoost, LightGBM and time-series baselines on one product-growth task is not shown; [7] is the nearest (abstract only).
- G6. Short panel length is rarely confronted explicitly; it is central here.

## 8. Novelty

- A growth-oriented target (high-growth products) rather than product activation or aggregate value forecasting.
- A label that combines CAGR, consistency and a minimum base value, with a published sensitivity analysis.
- Official Bangladeshi product-level data with an explicit treatment of partial fiscal years and a possible missing year.
- Forecast-origin-safe, expanding-window evaluation with ranking metrics, comparing four tree-based learners against statistical baselines.
- A destination-breadth feature (number of markets per product) derived from the country-level files.

## 9. Our contributions

- A data-preparation pipeline and documented rules that turn EPB country-wise releases into a product x fiscal-year panel.
- A definition of "high-growth product" with formulas, thresholds and a threshold-sensitivity protocol.
- A leakage-free comparison of Random Forest, Gradient Boosting, XGBoost and LightGBM with naive, linear/logistic and ARIMA/ETS baselines, on regression, classification and ranking views.
- A ranked list of emerging export opportunities by HS chapter, with stability checks across thresholds and time windows.
- Optional SHAP-based explanation of why products are ranked high.
- Open, documented code and a reproducibility checklist.

## 10. Hypotheses and expected results (expectations only)

- H1. Products with high past consistency and positive momentum are more likely to remain high-growth than products selected by CAGR alone. Expected: consistency features carry predictive signal; to be tested by ablation.
- H2. Tree-based ensembles will beat naive persistence and linear/logistic baselines on classification and ranking, consistent with the tendency seen in [10], [19], [22], [24]. Expected, not guaranteed: with a short panel the gap may be small or absent, as [5] found ETS strong on annual series.
- H3. No single tree-based model will dominate on every metric; differences between XGBoost, LightGBM and Gradient Boosting are expected to be small and may not be statistically significant (to be tested with DM-style tests, interpreted per [36]).
- H4. High-growth labels will be unstable under low base-value thresholds; imposing a minimum base should reduce the share of small-base products among top-ranked items.
- H5. Emerging categories are expected to include some non-RMG HS chapters, but this is an open question; the data may instead show that growth remains concentrated in a few chapters.
- Outcome format: tables of metrics with confidence intervals, ranked product lists, and sensitivity plots. No numerical expectations are asserted here.

## 11. Proposed IEEE-style paper organization

1. Abstract and keywords.
2. Introduction (motivation, gap, contributions).
3. Related work (forecasting, tree-based ML in economics, opportunity discovery, diversification).
4. Data and preprocessing (EPB files, fiscal-year panel, cleaning, partial-year handling).
5. Methodology (growth metrics, label definition, features, models, baselines).
6. Experimental design (expanding-window splits, metrics, statistical tests).
7. Results (RQ1 to RQ4: consistency analysis, prediction performance, emerging categories, model comparison, sensitivity).
8. Discussion (policy relevance, limitations, threats to validity).
9. Conclusion and future work.
10. References.

## 12. Work plan and timeline

Duration is an assumption (about 14 weeks); adjust to the actual deadline.

| Weeks | Activities | Output |
|---|---|---|
| 1 | Install Python environment, inventory of data/raw, run the planned Google Scholar queries | Environment, inventory table, updated review |
| 2-3 | Parse all files, build panel at HS-6 and HS-8, data audit | Panel files, audit report |
| 4 | Cleaning rules, partial-year and missing-year handling | Cleaning log |
| 5 | Growth metrics, label definition, threshold sensitivity | RQ1 results, label tables |
| 6 | Feature engineering, leakage checks | Feature table |
| 7-8 | Baselines and tree-based models, hyperparameter tuning | Trained models |
| 9 | Evaluation, DM-style tests, ranking metrics | RQ2 and RQ4 results |
| 10 | Opportunity list, category analysis, SHAP (optional) | RQ3 results |
| 11-12 | Writing draft, figures and tables | Full draft |
| 13 | Internal review, replication run | Checked draft |
| 14 | Final revision and submission package | Paper |

## 13. Risks and mitigation

| Risk | Why it matters | Mitigation |
|---|---|---|
| Python missing and pip possibly blocked on the author's machine | Cannot run the pipeline | Use Miniforge or Anaconda, or Google Colab or Kaggle; R with the forecast package [37] is a fallback for baselines |
| Few complete fiscal years | Few training origins, unstable metrics | Report uncertainty, use HS-chapter pooling, use same-period (July to a fixed month) growth as an auxiliary signal, keep models simple |
| FY2022-23 full-year file may be missing (filenames show only part-year releases) | Hole in the series | Verify; mark as missing, use gap-aware growth, run sensitivity excluding it |
| Older .xls layout differs from the .xlsx inspected | Parser failures | Inspect samples from each era first, write per-layout parsers with tests |
| HS code revisions | Product identity changes over time | Use HS-6 as main level; build concordance for HS-8 where needed; flag unmatched codes |
| Small-base artifacts | Misleading growth rankings | Minimum base value and percentile thresholds, sensitivity analysis |
| Class imbalance | Few high-growth products | Class weights, PR-AUC, ranking metrics |
| Overfitting on short panels | Over-optimistic results | Expanding-window evaluation, regularisation, simple baselines |
| Nominal US$ growth reflects price changes | Growth may not reflect volume | Deflated sensitivity run; quantities were not verified in the files |

## 14. Future scope

- Add quantity and unit values if the files are found to contain them (not verified).
- Add destination-level opportunity prediction (country x product), as in [9] and [28].
- Add external covariates such as partner demand, exchange rates and tariff or LDC-graduation variables.
- Add hierarchical reconciliation across HS levels [6].
- Add product-relatedness features following [22]-[25].
- Update with the full FY2025-26 and FY2026-27 data when complete.

## 15. Threats to validity

- **Construct validity.** Growth in nominal US$ conflates price and volume; the high-growth label depends on arbitrary thresholds, so sensitivity analysis is mandatory.
- **Internal validity.** Temporal leakage (using future information in features or tuning) is the main risk; expanding-window splits and origin-only features address it [35].
- **Statistical conclusion validity.** Few origins and correlated products make significance tests approximate; DM-style tests compare forecasts, not models [36].
- **External validity.** Results are specific to Bangladesh's export structure, which is dominated by garments, and may not transfer.
- **Data validity.** Files are cumulative, revised releases; revisions, HS version changes and the missing or partial years may bias growth. Quantity and monthly fields were not verified.
- **Evidence limits.** Most reviewed papers were read at abstract level, so claims about prior performance are "claimed; verify".
