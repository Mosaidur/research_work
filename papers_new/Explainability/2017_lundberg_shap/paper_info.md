# A Unified Approach to Interpreting Model Predictions

- **Authors:** Scott M. Lundberg, Su-In Lee
- **Year:** 2017
- **Venue:** Advances in Neural Information Processing Systems 30, pp. 4765-4774 (NIPS 2017)
- **Publisher:** NeurIPS
- **DOI:** arXiv-issued 10.48550/arXiv.1705.07874 (no journal DOI)
- **Links:** [arXiv 1705.07874](https://arxiv.org/abs/1705.07874) · [NeurIPS record](https://papers.nips.cc/paper/7062-a)
- **Peer-reviewed:** Yes (conference).
- **Relevance:** Core explainability method for Topics 1, 2, 4 and 5 (SHAP, SHAP summary plots).
- **Access level:** Abstract read; methodology not read in full.
- **Abstract summary:** Defines SHAP (SHapley Additive exPlanations), which assigns each feature an importance value for a single prediction; unifies six earlier attribution methods and proposes faster estimators (KernelSHAP, TreeSHAP in the wider literature).
- **Limitations:** Not stated in the abstract.
- **Research gap contribution:** Used in finance and economics forecasting; the 70-paper list contains SHAP-based trade papers only in part (Fessina et al.), so SHAP on HS-8 export forecasting is a gap to test rather than a settled claim.

## Full-text notes (round 13)
- **Version read:** arXiv HTML v2, full text.
- **Methods:** additive feature attribution unifying six earlier methods; a unique solution under local accuracy, missingness and consistency (Theorem 1). Estimators: Kernel SHAP, Linear SHAP, Low-order SHAP, Max SHAP, Deep SHAP.
- **Data:** MNIST with a small CNN; synthetic decision trees; two Mechanical Turk studies (30 and 52 participants). Dataset sizes not shown.
- **Results:** figures only, no numeric tables. Human agreement stronger for SHAP; the masking test is shown in a figure.
- **Limitations:** no dedicated section; the authors list faster model-specific estimators that make fewer assumptions, interaction effects, and new explanation classes as future work.
