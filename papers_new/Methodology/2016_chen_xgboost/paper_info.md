# XGBoost: A Scalable Tree Boosting System

- **Authors:** Tianqi Chen, Carlos Guestrin
- **Year:** 2016
- **Venue:** Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining (KDD '16)
- **Publisher:** ACM
- **DOI:** [10.1145/2939672.2939785](https://doi.org/10.1145/2939672.2939785)
- **arXiv:** [1603.02754](https://arxiv.org/abs/1603.02754)
- **Peer-reviewed:** Yes (conference). arXiv version is a preprint.
- **Relevance:** Topic 1 (XGBoost export forecasting), Topic 3 (high-growth product prediction). Methodology reference.
- **Access level:** Abstract / metadata only (search results and arXiv abstract page). Methodology section not read.
- **Abstract summary:** Presents XGBoost, a scalable end-to-end tree boosting system, with regularised learning objective, sparsity-aware split finding and weighted quantile sketch for approximate split search.
- **Dataset / evaluation / results / limitations:** Not read from full text. Generic benchmark datasets in the original paper; not trade data.
- **Research gap contribution:** Standard algorithm reference; does not address trade data or explainability by itself.

## Full-text notes (round 14)
- **Version read:** arXiv HTML v3; about 40k of 95k characters verbatim; the rest from a summary.
- **Method:** regularised objective; second-order gradient tree boosting; exact greedy and approximate (weighted quantile sketch) split finding; sparsity-aware default directions; column subsampling; shrinkage.
- **Data (summary):** Allstate, Higgs, Yahoo LTRC, Criteo (up to 1.7 billion rows). Settings (summary): max depth 8, shrinkage 0.1.
- **Results (summary):** Higgs-1M with 500 trees: AUC 0.8304 vs scikit-learn 0.8302; about 0.68 s per tree vs 28.5 s.
- **Limitations:** no dedicated section; column subsampling slightly worse on Higgs; out-of-core time dominated by disk I/O.
