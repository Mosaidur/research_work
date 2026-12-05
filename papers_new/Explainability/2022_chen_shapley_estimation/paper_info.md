# Algorithms to estimate Shapley value feature attributions

- **Authors:** Hugh Chen, Ian C. Covert, Scott M. Lundberg, Su-In Lee
- **Year:** 2022 (arXiv submitted July 2022; later published in Nature Machine Intelligence, not verified here)
- **Venue:** arXiv preprint
- **Publisher:** arXiv
- **DOI:** arXiv-issued 10.48550/arXiv.2207.07605
- **Link:** [arXiv 2207.07605](https://arxiv.org/abs/2207.07605)
- **Peer-reviewed:** No at time of reading. Check the journal version before citing as peer-reviewed.
- **Relevance:** Topic 1, 4 and 5 (guide to choosing a SHAP estimator).
- **Access level:** Abstract page read.
- **Abstract summary:** Organises 24 Shapley-value estimation algorithms by feature-removal approach and estimation strategy; benchmarks model-agnostic approximations; clarifies assumptions for linear, tree and deep models.
- **Research gap contribution:** Method selection reference for SHAP on a tabular trade dataset.

## Full-text notes (round 12)
- **Version read:** arXiv HTML to Section 5.2.2 (verbatim); later sections from a summary.
- **Methods:** survey and benchmark of 24 Shapley estimators, including KernelSHAP (antithetic), ApproShapley, IME, multilinear sampling, SGD-Shapley, FastSHAP, LinearSHAP, Interventional and Path-dependent TreeSHAP, DeepSHAP. Benchmark model: XGBoost with 100 trees.
- **Data:** Diabetes (n=442, 10 features); NHANES (n=14,264, 79 features, 5-year mortality); Blog (n=52,397, 280 features). Sources and time spans not shown.
- **Metric and results:** MSE of estimated vs ground-truth baseline Shapley values over 100 estimates per sample budget. Antithetic KernelSHAP converged fastest on Diabetes and NHANES; IME and multilinear sampling fastest on Blog. SGD-Shapley showed high bias.
- **Limitations (authors):** conditional Shapley values are hard to estimate; stochastic estimators have variance at finite budgets; FastSHAP needs large upfront training; convergence stopping rules are open.
- **Use for us:** choose a KernelSHAP variant or TreeSHAP with an explicit sample budget, and report the estimator's error.

## Full-text notes (round 16, from the PDF)
- **Method:** survey and benchmark of 24 Shapley estimators (model-agnostic and model-specific); XGBoost with 100 trees as the benchmark model.
- **Data:** public Diabetes (10 features), NHANES (79) and BlogFeedback (280) datasets.
- **Results:** antithetic KernelSHAP converges fastest on Diabetes and NHANES; IME and multilinear sampling are fastest on Blog. Interventional TreeSHAP is exact. No headline accuracy numbers in the text.
- **Gaps (stated):** conditional Shapley values are hard to estimate with low bias and variance; model-specific deep methods are biased; sampling estimators need convergence detection.
