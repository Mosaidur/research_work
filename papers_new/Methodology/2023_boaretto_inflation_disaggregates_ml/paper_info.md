# Forecasting inflation using disaggregates and machine learning

- **Authors:** Gilberto Boaretto, Marcelo C. Medeiros
- **Year:** 2023
- **Venue:** arXiv preprint (econ.EM, cross-listed stat.ML)
- **Publisher:** arXiv
- **DOI:** arXiv-issued 10.48550/arXiv.2308.11173
- **Link:** [arXiv 2308.11173](https://arxiv.org/abs/2308.11173)
- **Peer-reviewed:** No (preprint).
- **Relevance:** Topic 1 and 2 (bottom-up forecasts from disaggregated series; aggregating product-level forecasts is the same idea as HS-8 to HS-2 aggregation).
- **Access level:** Abstract page read.
- **Summary:** Compares time-series and linear and nonlinear ML models for Brazilian inflation at several disaggregation levels; aggregating disaggregated forecasts performs about as well as survey expectations; ML generally beats traditional models; a random forest performs well at longer horizons.
- **Research gap contribution:** Evidence that aggregating disaggregated ML forecasts is competitive, which supports an HS-8 bottom-up design.

## Full-text notes (round 14)
- **Version read:** arXiv HTML v1; most text verbatim; about 20k characters from a summary.
- **Methods:** direct forecasts for horizons 0-11 with an expanding window; models include random walk, AR, hybrid New Keynesian Phillips curve, ridge, adaptive lasso, factor models, and random forest (500 bootstrap trees); simple averages across methods per level.
- **Data:** IPCA inflation (9 groups, 19 subgroups), monthly January 2004 to June 2022; 89 other predictors; Focus survey.
- **Results:** random forest best at horizons 8 and above; 7-10% RMSE reductions against the survey; post-COVID up to about 30% lower at longer horizons; before COVID models rarely beat the survey.
- **Limitations (authors):** no first-release data for activity variables; small pre-pandemic sample; Diebold-Mariano normality is an approximation.
