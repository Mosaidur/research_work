# Consistent Individualized Feature Attribution for Tree Ensembles

- **Authors:** Scott M. Lundberg, Gabriel G. Erion, Su-In Lee
- **Year:** 2018 (arXiv v3 revised March 2019)
- **Venue:** arXiv preprint (follow-up to ICML 2017 workshop paper arXiv 1706.06060)
- **Publisher:** arXiv
- **DOI:** arXiv-issued 10.48550/arXiv.1802.03888
- **Link:** [arXiv 1802.03888](https://arxiv.org/abs/1802.03888)
- **Peer-reviewed:** No (preprint). Check whether a journal version exists before citing as peer-reviewed.
- **Relevance:** Topic 1, 4 and 5 (exact tree SHAP; SHAP interaction values; implemented in XGBoost and LightGBM).
- **Access level:** Abstract page read via search results.
- **Summary:** Shows that popular attribution methods for trees can be inconsistent, and gives fast exact SHAP values for tree ensembles, plus SHAP interaction values.
- **Research gap contribution:** Implementation reference for SHAP on XGBoost and LightGBM models in the plan.

## Full-text notes (round 14)
- **Version read:** arXiv HTML v3; about 64% verbatim; the rest from a summary.
- **Method:** exact SHAP for tree ensembles, O(TLD²) versus O(TL2^M) for the direct method; SHAP interaction values; compared with Saabas, gain, split count and permutation importance.
- **Data:** UCI census (2,000 people; 500-tree XGBoost); Alzheimer's gene modules (200 features); airline tweet sentiment (11,712 train, 1,686 features); NHANES I.
- **Results:** SHAP beats Saabas on census and Alzheimer's R² (summary); 1,000 depth-10 trees over 100 features explained in 0.08 s (verbatim).
- **Limitations:** no explicit section; global methods are excluded from clustering because they give no per-sample attributions.
