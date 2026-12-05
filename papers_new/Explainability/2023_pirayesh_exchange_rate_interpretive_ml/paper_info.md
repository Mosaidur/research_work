# Explaining Exchange Rate Forecasts with Macroeconomic Fundamentals Using Interpretive Machine Learning

- **Authors:** Davood Pirayesh Neghab, Mucahit Cevik, M. I. M. Wahab
- **Year:** 2023
- **Venue:** arXiv preprint
- **Publisher:** arXiv
- **DOI:** arXiv-issued 10.48550/arXiv.2303.16149
- **Link:** [arXiv 2303.16149](https://arxiv.org/abs/2303.16149)
- **Peer-reviewed:** No (preprint at time of reading).
- **Relevance:** Topic 1 and 5 (interpretable ML for economic forecasting). Exchange rate, not trade.
- **Access level:** Abstract page read.
- **Abstract summary:** Builds a fundamentals-based ML model for the CAD/USD exchange rate with interpretability methods and an ablation study; reports crude oil as the leading factor, then gold and the TSX index.
- **Limitations:** Algorithm not named in the abstract.
- **Research gap contribution:** Example of explanation of macro drivers; not product-level trade.

## Full-text notes (round 13)
- **Version read:** arXiv HTML v1; text to Section 4.6.1 verbatim; Section 4.6.2 and the Conclusion from a summary.
- **Methods:** LASSO, Ridge, extra-trees, XGBoost, LightGBM and GRU; grid search; rolling evaluation (30-month window, 80:20 split, rolled every 6 months, 22 test windows); feature importance and SHAP on the best models.
- **Data:** CAD/USD daily plus 10 macro variables (WTI, gold, TSX, S&P 500, LIBOR, short rate, PPI, M1, unemployment, industrial production); Jan 2009 to Dec 2021; 3,252 daily observations.
- **Results:** NRMSE; LASSO best at 1-day horizon over the full period (0.0283); tree-based models better on average; lagged exchange-rate inputs cut 1-day LASSO NRMSE by about 85%; daily SHAP top features: PPI, crude oil, and the exchange-rate lag.
- **Limitations:** no limitations section; the authors attribute weaker lag gains on weekly data to overfitting from fewer observations.

## Full-text notes (round 16, from the PDF)
- **Method:** LASSO, Ridge, extra trees, XGBoost, LightGBM and GRU, with grid search; 22 rolling 30-month windows; feature importance, SHAP and a lag ablation.
- **Data:** CAD/USD daily (Bank of Canada) plus 10 macro series; January 2009 to December 2021; 3,252 daily and 156 monthly observations.
- **Results:** 1-day NRMSE over the full period: LASSO 0.0283, LightGBM 0.0285, extra trees 0.0292, GRU 0.0363. Crude oil, S&P 500, TSX and gold rank highest by importance. (This supersedes the earlier summary-based figures in this file.)
- **Limitations (stated):** results depend on the exchange rate, sample and horizon; GRU is weak throughout; weekly lag models overfit. The conclusion was only partly read.
