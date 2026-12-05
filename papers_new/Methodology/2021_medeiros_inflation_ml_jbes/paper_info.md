# Forecasting Inflation in a Data-Rich Environment: The Benefits of Machine Learning Methods

- **Authors:** Marcelo C. Medeiros, Gabriel F. R. Vasconcelos, Álvaro Veiga, Eduardo Zilberman
- **Year:** 2021
- **Venue:** Journal of Business & Economic Statistics, vol. 39(1), pp. 98-119
- **Publisher:** Taylor & Francis
- **DOI:** [10.1080/07350015.2019.1637745](https://doi.org/10.1080/07350015.2019.1637745)
- **Working paper:** Banco Central de Chile WP 834 (2019)
- **Peer-reviewed:** Yes (journal).
- **Relevance:** Topic 1 and 3 (ML with many predictors; random forests perform best in the abstract's summary).
- **Access level:** Metadata from RePEc and EconPapers; full text paywalled and not read.
- **Summary:** ML models with many covariates are systematically more accurate than benchmarks; random forests perform best.
- **Research gap contribution:** Supports random forest as a strong benchmark for economic forecasting; test on HS-8 product series.

## Full-text attempt (round 15)
- **Result:** Banco Central de Chile PDF returned binary; not readable.


## Full-text notes (round 16, from the PDF; Banco Central de Chile WP 834)
- **Method:** random walk, AR and UCSV benchmarks; ridge, LASSO, adaLASSO, elastic net, BVAR, PCA and target factors, bagging, complete subset regressions and random forest (500 trees, block bootstrap); robustness with boosted trees, a deep neural net, polynomial LASSO and SCAD; RMSE, MAE, MAD, SPA and MCS tests.
- **Data:** FRED-MD monthly US data, 122 variables (508 predictors with lags), January 1960 to December 2015; out-of-sample January 1990 to December 2015 (312 months); CPI inflation at horizons 1-12 and accumulated 3, 6 and 12 months.
- **Results:** random forest has the lowest RMSE, MAE and MAD across horizons, almost 30% below the random walk; it is best in 11 of 15 horizons on RMSE in the robustness tables.
- **Limitations (stated):** the nonlinear mechanism behind the forest is hard to uncover; interpretation is limited to variable groups.
