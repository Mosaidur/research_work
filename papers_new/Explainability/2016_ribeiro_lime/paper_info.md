# "Why Should I Trust You?": Explaining the Predictions of Any Classifier

- **Authors:** Marco Tulio Ribeiro, Sameer Singh, Carlos Guestrin
- **Year:** 2016
- **Venue:** Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining (KDD '16)
- **Publisher:** ACM
- **DOI:** [10.1145/2939672.2939778](https://doi.org/10.1145/2939672.2939778) (from search results; publisher page not opened)
- **arXiv:** [1602.04938](https://arxiv.org/abs/1602.04938) (arXiv DOI 10.48550/arXiv.1602.04938)
- **Peer-reviewed:** Yes (conference).
- **Relevance:** Topic 1, 4 and 5 (LIME as a local explanation method, to compare with SHAP).
- **Access level:** Metadata from search results; full text not read.
- **Abstract summary:** Introduces LIME, which explains an individual prediction of any classifier by fitting an interpretable model locally around that prediction.
- **Research gap contribution:** Baseline local explanation method for comparison with SHAP on export forecasts.

## Full-text notes (round 13)
- **Version read:** arXiv HTML v3, full text.
- **Method:** sparse linear surrogate fitted to perturbed samples weighted by an exponential kernel; K-LASSO feature selection (K=10); N=15,000 samples; SP-LIME for a global view.
- **Data and tests:** book and DVD sentiment (2,000 each); 20 Newsgroups; 819-page-per-class religion set; husky vs wolf (20 training images).
- **Results:** faithfulness above 90% on sparse linear and decision-tree models; trust F1 LIME 91.8 to 96.7 vs Parzen 81.7 to 94.3; user study on choosing the better classifier (69.0% vs 57.3% accuracy).
- **Limitations (authors):** the husky sample is small; the pick step for images is not addressed; only sparse linear explanations studied; linear explanations may not be faithful locally for non-linear models.
