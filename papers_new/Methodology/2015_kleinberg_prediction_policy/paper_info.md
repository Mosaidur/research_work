# Prediction Policy Problems

- **Authors:** Jon Kleinberg, Jens Ludwig, Sendhil Mullainathan, Ziad Obermeyer
- **Year:** 2015
- **Venue:** American Economic Review: Papers & Proceedings, vol. 105(5), pp. 491-495
- **Publisher:** American Economic Association
- **DOI:** [10.1257/aer.p20151023](https://doi.org/10.1257/aer.p20151023)
- **Peer-reviewed:** Yes (conference proceedings issue of AER).
- **Relevance:** Topic 5 (policy decisions that need prediction, not causal inference; supports a decision-support framing).
- **Access level:** Metadata from search results; full text not read. A longer version exists.
- **Summary:** Argues that some policy problems are prediction problems, where machine learning is the right tool.
- **Research gap contribution:** Frames the decision-support contribution in Topic 5.

## Full-text notes (round 15)
- **Version read:** PMC author manuscript (PMC4869349); full text read.
- **Method:** L1-regularised logistic regression with lambda chosen by 10-fold CV in the training set (the text says LASSO); compares unbiased OLS with regularised prediction for the bias-variance trade-off.
- **Data:** 20% sample of Medicare beneficiaries; 98,090 hip or knee replacements in 2010; training 65,395, holdout 32,695; 3,305 claims variables plus state indicators.
- **Results:** holdout mortality by predicted-risk percentile: top 1% 0.435, top 10% 0.242, top 20% 0.152 (Table 1). Futile-spending savings come from a simulation.
- **Discrepancy to check:** the text says the riskiest 1% have 56% mortality, but Table 1 shows 0.435.
- **Limitations (authors):** ML gives no guarantees for coefficient estimates without further assumptions; savings rely on a substitution simulation.
