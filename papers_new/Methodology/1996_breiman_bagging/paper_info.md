# Bagging predictors

- **Authors:** Leo Breiman
- **Year:** 1996
- **Venue:** Machine Learning, vol. 24, pp. 123-140
- **Publisher:** Springer
- **DOI:** [10.1007/BF00058655](https://doi.org/10.1007/BF00058655)
- **Peer-reviewed:** Yes (journal).
- **Relevance:** Topic 1 and 3 (bootstrap aggregation; the basis of random forests, which the plan uses).
- **Access level:** Metadata from Springer and search results; full text not read in this round.
- **Summary:** Averages predictors trained on bootstrap replicates; improves accuracy when small changes in the training set change the predictor substantially; tested on trees and subset selection.
- **Research gap contribution:** Justifies ensemble averaging for unstable export models with few observations per product.

## Full-text attempt (round 15)
- **Result:** Berkeley PDF returned binary (scanned page); not readable.


## Full-text notes (round 16, from the PDF; supersedes the round-15 attempt)
- **Method:** bootstrap aggregation of CART (vote for classification, average for regression) and forward subset selection; 50 replicates for classification, 25 for regression; 100 random splits.
- **Data:** classification sets (waveform, heart, breast cancer, ionosphere, diabetes, glass, soybean); regression sets (Boston, Ozone, Friedman 1-3).
- **Results:** misclassification single tree to bagged: waveform 29.0% to 19.4%; heart 10.0% to 5.3%; glass 32.0% to 24.9%. Boston MSE 19.1 to 11.7.
- **Limitations (stated):** bagging can slightly degrade stable procedures; it adds little when the single predictor is near attainable accuracy; bagged trees lose interpretable structure.
