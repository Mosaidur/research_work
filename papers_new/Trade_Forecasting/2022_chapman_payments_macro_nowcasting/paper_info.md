# Macroeconomic Predictions using Payments Data and Machine Learning

- **Authors:** James T. E. Chapman, Ajit Desai
- **Year:** 2022 (arXiv); journal version 2023
- **Venue:** Forecasting, 2023 (journal ref via arXiv)
- **Publisher:** MDPI
- **DOI:** [10.3390/forecast5040036](https://doi.org/10.3390/forecast5040036) (related DOI from arXiv page; not opened on publisher site)
- **Link:** [arXiv 2209.00948](https://arxiv.org/abs/2209.00948)
- **Peer-reviewed:** Yes (journal, per arXiv journal reference).
- **Relevance:** Topic 1 and 5 (nonlinear ML nowcasting with tailored cross-validation).
- **Access level:** Abstract page read.
- **Abstract summary:** Uses nonlinear ML on retail and wholesale payments data with econometric tools against overfitting to nowcast macro indicators; reports up to 40% accuracy improvement, larger during COVID-19.
- **Research gap contribution:** Shows ML nowcasting with non-traditional high-frequency data; the EPB dataset has no payments data, so the method transfers only partly.

## Full-text notes (round 13)
- **Version read:** arXiv HTML v1; text to about 80,000 of 152,000 characters verbatim; the rest from a summary (Table 3 and later results are summary-only).
- **Methods:** benchmark OLS; two-factor dynamic factor model; elastic net, SVR, random forest, gradient boosting and feed-forward ANN; expanding-window cross-validation with 5 folds; SHAP for interpretation.
- **Data:** Payments Canada ACSS and LVTS settlement data (18 series), March 2004 to December 2020; training 2005-2018 (N=166); test 2019-2020 (N=24).
- **Results:** gradient boosting cuts out-of-sample RMSE for GDP at t+1 from 3.97 to 2.43 (39%) vs the benchmark; gains larger in the COVID period.
- **Limitations (authors):** small dataset (about 200 points); the Diebold-Mariano test has poor finite-sample properties; SHAP is not causal and should be used with caution.

## Full-text notes (round 16, from the PDF)
- **Method:** OLS benchmark; two-factor dynamic factor model; elastic net, SVR, random forest, gradient boosting and neural net; randomised expanding-window CV (5 folds); SHAP; X-13 seasonal adjustment; RMSE.
- **Data:** Canadian ACSS and LVTS payment settlement data, 18 series, March 2004 to December 2020; training 166 months; test 24 months.
- **Results:** gradient boosting at t+1 cuts RMSE 39% (GDP), 36% (RTS) and 41% (WTS) vs the OLS benchmark; gains larger in the COVID period (up to 35% vs 15-25% in normal times).
- **Limitations (stated):** the Diebold-Mariano test has poor finite-sample properties; SHAP is not causal and can mislead; KernelSHAP is sensitive to collinearity; about 200 points limit deep models.
