# How is Machine Learning Useful for Macroeconomic Forecasting?

- **Authors:** Philippe Goulet Coulombe, Maxime Leroux, Dalibor Stevanovic, Stéphane Surprenant
- **Year:** 2020 (arXiv); a 2022 journal version is listed in RePEc, not confirmed
- **Venue:** arXiv preprint (econ.EM)
- **Publisher:** arXiv
- **DOI:** arXiv-issued 10.48550/arXiv.2008.12477
- **Link:** [arXiv 2008.12477](https://arxiv.org/abs/2008.12477)
- **Peer-reviewed:** No at time of reading. Journal (possibly *Journal of Applied Econometrics*) not confirmed.
- **Relevance:** Topic 1 and 5 (which ML features help forecasting: nonlinearities, regularisation, cross-validation, loss functions).
- **Access level:** Abstract and summary read.
- **Summary:** Isolates four ML features and tests them on monthly macro series over five horizons; nonlinearities matter most.
- **Research gap contribution:** Gives a checklist of ML features to report when comparing models on HS-8 series.

## Full-text notes (round 12)
- **Version read:** arXiv HTML; Introduction, Sections 2-4 and most of 5.2 verbatim; the rest from a summary.
- **Models:** kernel ridge regression (RBF), random forests (500 trees), epsilon-SVR, elastic net, lasso, ridge, plus AR and ARDI benchmarks. Model selection by AIC, BIC, pseudo out-of-sample CV, and 5-fold CV. Hyperparameters re-optimised every two years; expanding-window estimation.
- **Data:** FRED-MD, 134 monthly US series, 1960-2017; five targets (INDPRO, UNRATE, INF, SPREAD, HOUST); horizons 1, 3, 9, 12, 24 months; evaluation 1980-2017.
- **Metrics and results:** relative RMSPE vs AR, Diebold-Mariano tests, Model Confidence Set, pseudo out-of-sample R². Nonlinearity matters most; RF-ARDI beats the benchmark by about 11% at h=24 for INDPRO.
- **Limitations (authors):** pseudo out-of-sample CV may be inefficient; K-fold CV is valid only without residual autocorrelation; external validity beyond this model class is assumed.
- **Use for us:** a checklist of ML features (nonlinearity, regularisation, CV choice, loss) to report for the HS-8 models.
