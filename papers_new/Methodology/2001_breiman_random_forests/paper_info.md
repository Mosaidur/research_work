# Random Forests

- **Authors:** Leo Breiman
- **Year:** 2001
- **Venue:** Machine Learning, vol. 45(1), pp. 5-32
- **Publisher:** Springer
- **DOI:** [10.1023/A:1010933404324](https://doi.org/10.1023/A:1010933404324) (matched in search snippets from Springer citation and Wikipedia; publisher page not opened)
- **Link:** [Berkeley PDF](https://www.stat.berkeley.edu/~breiman/randomforest2001.pdf)
- **Peer-reviewed:** Yes (journal).
- **Relevance:** Topic 1, 2 and 3 (Random Forest is a named method; feature importance).
- **Access level:** Metadata from search results; full text not read.
- **Abstract summary:** Ensemble of randomised decision trees; introduces out-of-bag error and variable importance measures.
- **Research gap contribution:** Method reference; not evaluated on product-level trade data.

## Full-text attempt (round 15)
- **Result:** Berkeley PDF returned binary; not readable.


## Full-text notes (round 16, from the PDF; supersedes the round-15 attempt)
- **Method:** Forest-RI (random feature subset at each split) and Forest-RC (random linear combinations); bagged unpruned CART; out-of-bag error, strength, correlation and permutation importance; 100 trees.
- **Data:** 13 small UCI sets; large sets (letters, satellite images, zip codes); four synthetic sets; regression sets (Boston, Ozone, Servo, Abalone and others).
- **Results:** test error Forest-RI vs AdaBoost: zip 6.3% vs 6.2%; letters 3.5% vs 3.4%; ringnorm 4.9% vs 6.9%. Boston regression MSE: forest 10.2 vs bagging 11.4.
- **Limitations (stated):** the generalisation bound is likely loose; the bias-reduction mechanism is not obvious; random inputs work less well in regression; variable importance is only a beginning; out-of-bag error overestimates with few trees.
