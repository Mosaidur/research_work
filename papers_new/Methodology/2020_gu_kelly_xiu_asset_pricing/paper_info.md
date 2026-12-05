# Empirical Asset Pricing via Machine Learning

- **Authors:** Shihao Gu, Bryan Kelly, Dacheng Xiu
- **Year:** 2020
- **Venue:** The Review of Financial Studies, vol. 33(5), pp. 2223-2273
- **Publisher:** Oxford University Press
- **DOI:** [10.1093/rfs/hhaa009](https://doi.org/10.1093/rfs/hhaa009)
- **Working paper:** NBER w25398
- **Peer-reviewed:** Yes (journal).
- **Relevance:** Topic 1 and 3 (comparison of regression trees, boosting and neural networks on panel data, with variable importance). Finance domain, so use for methods, not for trade.
- **Access level:** Metadata from search results and RePEc; full text not read.
- **Summary:** Compares ML methods for return prediction on a large panel; reports tree ensembles and neural networks outperform linear models; uses variable importance to interpret them.
- **Research gap contribution:** Benchmark design for comparing boosting and neural models on panel economic data.

## Full-text attempt (round 15)
- **Result:** AQR PDF returned binary; not readable.


## Full-text notes (round 16, from the PDF)
- **Method:** OLS on three characteristics and on 900+ predictors; elastic net, PCR, PLS, splined GLM, boosted trees, random forest and neural nets with 1-5 hidden layers; mean squared error objective; training 1957-1974, validation 1975-1986, test 1987-2016.
- **Data:** individual US stocks, monthly, 1957-2016, about 30,000 stocks; 94 characteristics, 8 macro interactions, 74 industry dummies.
- **Results:** out-of-sample monthly R²: OLS-3 0.16%, PCR 0.26%, PLS 0.27%, trees and neural nets 0.33-0.40%. Value-weighted decile long-short Sharpe 1.35 (neural net) vs 0.61 (OLS-3).
- **Limitations (stated):** ML provides measurements, not economic mechanisms; nonlinear mechanisms are hard to uncover; low signal-to-noise limits the gains.
