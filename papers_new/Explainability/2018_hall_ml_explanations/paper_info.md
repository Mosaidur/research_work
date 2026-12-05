# On the Art and Science of Machine Learning Explanations

- **Authors:** Patrick Hall
- **Year:** 2018 (arXiv v4 revised 2020)
- **Venue:** arXiv preprint; invited talk at the 2019 KDD XAI workshop
- **Publisher:** arXiv
- **DOI:** arXiv-issued 10.48550/arXiv.1810.02909
- **Link:** [arXiv 1810.02909](https://arxiv.org/abs/1810.02909)
- **Peer-reviewed:** No (preprint).
- **Relevance:** Topic 1 and 4 (practical guidance on partial dependence plots, ICE, LIME and Shapley explanations; your plan lists PDPs and SHAP).
- **Access level:** Abstract page read.
- **Abstract summary:** Reviews explanation methods that go beyond error metrics, with usage recommendations and public software examples.
- **Limitations:** Recommendations only; no quantitative result shown in abstract.
- **Research gap contribution:** Practitioner guidance for choosing explanation methods; use alongside peer-reviewed SHAP sources.

## Full-text notes (round 13)
- **Version read:** arXiv HTML v4, full text.
- **Content:** tutorial on depth-3 global surrogate trees, partial dependence and ICE, LIME, and Tree SHAP.
- **Use case:** monotonically constrained XGBoost on the UCI credit-card default data (30% held out); validation AUC 0.781; global Tree SHAP top features: PAY_0, LIMIT_BAL, BILL_AMT1.
- **Limitations (authors):** LIME is not necessarily locally accurate; surrogate trees have few guarantees of fidelity; treeinterpreter is inconsistent for some XGBoost models; real-time deployment is not straightforward; LIMIT_BAL could cause target leakage.

## Full-text notes (round 16, from the PDF)
- **Method:** depth-3 and depth-5 surrogate trees, ICE and partial dependence, LIME (LASSO on discretised features) and TreeSHAP; monotone-constrained XGBoost (eta 0.08, maximum depth 15, early stopping after 50 rounds).
- **Data:** a simulated binary task with about 15% label noise (4 signal and 8 noise features); the UCI credit-card default data (30% validation).
- **Results:** validation AUC 0.781 at 100 rounds; depth-3 surrogate R² 0.86 (SD 0.0011), RMSE 0.08; LIME local R² 0.72, 0.57 and 0.40 at the 10th, median and 90th percentiles.
- **Limitations (stated):** surrogate trees have no theoretical fidelity guarantee; LIME is not necessarily locally accurate; some tools are hard to deploy in real time.
