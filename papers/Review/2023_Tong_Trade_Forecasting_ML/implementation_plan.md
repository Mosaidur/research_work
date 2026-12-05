# Implementation plan: Tong (2023), Literature review in international trade forecasting based on ML

**Basis: ABSTRACT/SUMMARY ONLY** (publisher site returned 403). Known: narrative review grouped by ML method; grey prediction, SVM and deep learning named; mainly China's trade. The paper's reference list and findings are unseen; flagged [FULL-TEXT].

## 1. Goal of using this item in our study
- Cite as the closest ML-in-trade-forecasting review and use its method grouping as the starting taxonomy for our trade-forecasting literature review.
- Derive three baseline model families to implement: grey prediction (GM(1,1)), SVM/SVR, and deep learning.
- Support the claim that Bangladesh and HS-level coverage is absent (to be verified by our own search, not by this paper alone).

## 2. Data required & mapping to EPB fields
- Same panel as other models: monthly de-cumulated USD export value by country, HS2/HS4, and aggregates (total, top-10 countries, RMG chapters 61/62).
- Grey models and SVR are suited to short series, so use fiscal-year or monthly series at aggregate and country level first.
- No additional external data needed for the baselines.

## 3. Preprocessing specific to the method
- Grey GM(1,1): needs positive, short series; apply accumulated generating operation; use last 4-8 observations (annual) or rolling 12-24 months; log values not needed but ensure positivity (add small offset for zeros).
- SVR: lag features (1-12), fiscal-month dummies, standardised inputs, log1p target.
- DL baseline: windowed log-scaled series as in the main DL arm.
- Remove or flag series with fewer than a minimum number of non-zero months.

## 4. Implementation steps
1. Read the paper [FULL-TEXT]; extract table of studies (country, data, method, horizon, metrics) into a CSV for our review.
2. Code GM(1,1) (and optionally a rolling-grey variant) as a function with unit tests on a toy series.
3. Fit SVR (RBF kernel) with grid search over C, epsilon, gamma inside a time-series CV.
4. Fit an LSTM/MLP baseline using the shared DL pipeline.
5. Run the three plus naive, seasonal naive, ETS and ARIMA across aggregate, country and HS2 series.
6. Compare across levels, summarise which family wins where.
7. Extend the review: search Scopus/WoS for Bangladesh + export forecasting + HS to test the "absence" claim; log counts.
8. Write the taxonomy paragraph in related work.

## 5. Validation design
- Rolling-origin with last 2-3 FY holdouts; horizons 1, 3, 6, 12 months; for grey models annual horizon 1-2 years as well.
- Metrics: MASE, RMSE (log scale), MAPE only where values are non-zero; per-level reporting.
- Diebold-Mariano versus seasonal naive. Hyperparameters tuned only on training folds.

## 6. Libraries/tools
Python: pandas, numpy, scikit-learn (SVR, GridSearch with TimeSeriesSplit), statsmodels/statsforecast, PyTorch or Keras; custom GM(1,1) (or a grey-model package after checking its maintenance). Zotero for the review table.

## 7. Risks & data limitations
- Review is short, China-centred and non-quantitative (inferred from summary); limited as a methodological source.
- Grey models assume smooth exponential trends and may fail under shocks (COVID).
- SVR scales poorly to many series if fitted per series.
- Review's coverage of date range and databases unknown; may be outdated.

## 8. Effort estimate & deliverables
- Reading and extraction: 1 day. GM(1,1) and SVR: 2.5 days. DL baseline reuse: 1 day. Experiments: 2 days. Review search check: 1.5 days. Total about 8 days.
- Deliverables: study-extraction CSV, three baseline implementations, results tables by level, 1 related-work paragraph.

## 9. What to confirm in the full text
- Full list of reviewed studies and their datasets, horizons and metrics.
- Whether hybrid methods or other families (random forest, boosting) are covered.
- Exact classification scheme and any stated recommendations.
- Publication details and proceedings peer-review status (conference, so no quartile).
