# Accurate Shapley Values for explaining tree-based models

- **Authors:** Salim I. Amoukou, Nicolas J-B. Brunel, Tangi Salaün
- **Year:** 2021 (arXiv v3 revised 2023)
- **Venue:** AISTATS 2022
- **Publisher:** PMLR
- **DOI:** arXiv-issued 10.48550/arXiv.2106.03820
- **Link:** [arXiv 2106.03820](https://arxiv.org/abs/2106.03820)
- **Peer-reviewed:** Yes (conference, AISTATS 2022).
- **Relevance:** Topic 1, 4 and 5 (correct SHAP for tree models, including categorical features such as HS codes or destination country).
- **Access level:** Abstract page read.
- **Abstract summary:** Shows the correct way to compute Shapley values for categorical variables and proposes two tree-based estimators that the authors report are more accurate than state-of-the-art methods; releases a Python package.
- **Limitations:** Not stated in abstract. Results are simulation-based; no named dataset.
- **Research gap contribution:** Directly relevant if the EPB dataset has categorical fields (HS chapter, destination country).

## Full-text notes (round 14)
- **Version read:** arXiv HTML v3; about 45% verbatim; the rest from a summary.
- **Method:** two tree-based estimators (leaf-based and discrete) compared with path-dependent TreeSHAP; Multi-Games algorithm.
- **Data:** synthetic linear Gaussian data (n=10,000, p=5) with correlation swept from 0 to 0.99; runtime tests on Boston, Adult and a 10,000 by 500 toy set.
- **Results (summary):** relative absolute error TreeSHAP 3.31 vs leaf estimator 0.90; leaf estimator slower on runtime (Adult 64 s vs 3.3 s).
- **Limitations (summary):** the leaf estimator is slower than TreeSHAP; quality depends on the data distribution; values remain global.

## Full-text notes (round 16, from the PDF)
- **Method:** Shapley values for one-hot categorical features; a Leaf estimator and a discrete quantile (q=10) estimator; a Multi-Games algorithm; compared with path-dependent TreeSHAP on RandomForest and XGBoost.
- **Data:** simulated Gaussian linear model (p=5, n=10,000, rho=0.7, 1,000 explained points) with a correlation sweep; Adult (32,561 rows); Boston (506 rows); a 10,000 by 500 toy set.
- **Results:** relative absolute error TreeSHAP 3.31 (TPR 86%) vs Leaf 0.90 (TPR 94%). Runtime: Adult 1 min 4 s (Leaf) vs 3.3 s (TreeSHAP); Boston 8.8 s vs 129 ms.
- **Limitations (stated):** the Leaf estimator is biased by design; Multi-Games costs more than TreeSHAP's O(MD^2); the values are not truly local; explanation quality is hard to evaluate.
