# SHAP for additively modeled features in a boosted trees model

- **Authors:** Michael Mayer
- **Year:** 2022
- **Venue:** arXiv preprint (stat.ML, cross-listed cs.LG)
- **Publisher:** arXiv
- **DOI:** arXiv-issued 10.48550/arXiv.2207.14490
- **Link:** [arXiv 2207.14490](https://arxiv.org/abs/2207.14490)
- **Peer-reviewed:** No (preprint).
- **Relevance:** Topic 1 and 5 (links SHAP dependence plots to partial dependence plots for boosted trees, which the plan uses).
- **Access level:** Abstract page read.
- **Summary:** For boosted trees with additively modelled features, the SHAP dependence plot equals the partial dependence plot up to a vertical shift; illustrated with XGBoost.
- **Research gap contribution:** Justifies reporting SHAP and PDP together for the product-level models without contradiction.

## Full-text notes (round 12)
- **Version read:** arXiv HTML, full text.
- **Result:** for a boosted-trees model additive in feature x_j, the SHAP dependence plot equals the partial dependence plot up to a constant (Proposition 1).
- **Illustration:** XGBoost with max_depth=1 (additive model) and max_depth=2 with interaction constraints; OpenML 42876 synthetic workers-compensation claims, 82,017 observations, 10 features; 80/20 split. No predictive metrics are reported.
- **Limitations:** no limitations section; for interacting features the SHAP dependence plot shows vertical scatter, so only additive features give parallel plots.
- **Use for us:** justifies reporting SHAP dependence and PDP together for additive HS-8 features, and warns against reading them as one curve when features interact.
