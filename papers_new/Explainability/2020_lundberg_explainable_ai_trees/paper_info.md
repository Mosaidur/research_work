# From local explanations to global understanding with explainable AI for trees

- **Authors:** Scott M. Lundberg, Gabriel Erion, Hugh Chen, Alex DeGrave, Jordan M. Prutkin, Bala Nair, Ronit Katz, Jonathan Himmelfarb, Nisha Bansal, Su-In Lee
- **Year:** 2020
- **Venue:** Nature Machine Intelligence, vol. 2(1), pp. 56-67
- **Publisher:** Springer Nature
- **DOI:** [10.1038/s42256-019-0138-9](https://doi.org/10.1038/s42256-019-0138-9) (confirmed in PubMed record)
- **Links:** [PubMed 32607472](https://pubmed.ncbi.nlm.nih.gov/32607472/) · [arXiv 1905.04610 (preprint)](https://arxiv.org/abs/1905.04610)
- **Peer-reviewed:** Yes (journal).
- **Relevance:** Topic 1, 4 and 5. TreeSHAP and global summaries (SHAP summary, dependence and interaction plots) for gradient-boosted trees, which is what the plan uses.
- **Access level:** Metadata from PubMed and search results; full text not read. Author list is partial in the sources consulted; check the full list on the Nature page.
- **Summary:** Presents a polynomial-time exact method for tree-based SHAP and shows how many local explanations can be combined into global views of model behaviour.
- **Research gap contribution:** Method reference for explaining boosted-tree export forecasts at product level.

## Full-text notes (round 14)
- **Version read:** arXiv HTML v1; about 40k of 258k characters verbatim; the last ~118k characters not read.
- **Method:** TreeExplainer: exact SHAP for tree ensembles in polynomial time (Tree SHAP O(TLD²)); SHAP interaction values; Independent Tree SHAP for feature-independence cases.
- **Data (verbatim):** mortality (NHANES I, 14,407 people, 79 features, 20-year follow-up); chronic kidney disease (CRIC, 3,939 patients, 333 features); hospital procedures (147,000 procedures, 2,185 features).
- **Results (summary):** gradient-boosted trees beat lasso and neural nets; sampling-based Shapley on the CKD model would take almost 2 CPU days (verbatim).
- **Limitations (summary):** Independent Tree SHAP assumes feature independence; gain-based importance is biased for finite ensembles.

## Full-text notes (round 16, from the PDF)
- **Method:** TreeExplainer computes exact path-dependent and interventional Shapley values for tree ensembles in polynomial time (O(TLD^2)); SHAP interaction values; benchmark over 15 metrics.
- **Data:** NHANES I mortality (14,407 people, 79 features, 20-year follow-up); CRIC chronic kidney disease (3,939 patients, 10,745 visits, 333 features); a private hospital dataset (147,000 procedures, 2,185 features).
- **Results:** TreeExplainer best on the CKD benchmark (figure only). Figure 2a values for gradient-boosted trees: mortality AUC 0.821; CRIC 0.890; hospital R² 0.674, against 0.595 for the linear and 0.629 for the neural model.
- **Limitations (stated):** the Saabas heuristic is inconsistent; model-agnostic methods are slow and noisy; the path-dependent variant only approximates interventional expectations; hospital and CKD data are restricted.
