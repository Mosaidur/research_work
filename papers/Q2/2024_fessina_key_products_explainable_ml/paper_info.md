# Paper info

## Title
Identifying key products to trigger new exports: an explainable machine learning approach (journal version; title as given in search results). Earlier arXiv title: "Which products activate a product? An explainable machine learning approach".

## Authors
Massimiliano Fessina; Giambattista Albora; Andrea Tacchella; Andrea Zaccaria

## Year
2024 (vol. 5, no. 2, article 025003); arXiv preprint December 2022

## Journal/Venue
Journal of Physics: Complexity (IOP Publishing)

## Journal type & category
Peer-reviewed complex systems / physics journal, open access. Quartile: Q2 claimed; verify on Scimago.

## Paper type
Methodological empirical study (journal article)

## Link
[https://doi.org/10.1088/2632-072X/ad3604](https://doi.org/10.1088/2632-072X/ad3604) (DOI per search result; not opened) | [arXiv:2212.03094](https://arxiv.org/abs/2212.03094)

## Access level
Abstract only (arXiv abstract page read; journal page not opened; a PDF of the journal version appeared in search results but was not read).

## Abstract (paraphrased)
Tree-based models are the most accurate way to judge whether a country can export a given product, but they are hard to interpret. The authors propose a statistical procedure, based on Random Forest feature importance, to validate which products in a country's export basket ("explainers") significantly raise the chance of exporting a target product soon. These form a low-dimensional "Feature Importance Product Space" and support out-of-sample forecasts of export baskets. Product complexity correlates positively with the complexity of its explainers.

## Methodology
Binary classification of product-country activation using tree-based ML; statistical validation of feature importances; construction of an explainer network.

## Models used
Random Forest (named in abstract/search summary); other tree-based models: Not accessed / not stated.

## Dataset
Country-product export data (specific source and years): Not accessed / not stated.

## Results
Tree-based models best predict future export activation; explainers are statistically validated; explainer complexity correlates with target complexity.

## Research gap
Accurate ML models lack interpretability for policy (which products enable which).

## Our possible contribution
- Apply to Bangladesh to identify which current HS exports enable new HS exports.
- Link explainers to diversification beyond RMG.

## Novelty angles for our paper
- Bangladesh-specific Feature Importance Product Space.
- Combine product-activation classification with value forecasting.
- Use SHAP in addition to RF importance.

## Future scope of the paper
Not accessed / not stated.

## How to apply it in our paper
- Build country x HS4 binary activation matrix from EPB (RCA threshold).
- Train RF/XGBoost per target product; extract explainers.
- Use results to discuss diversification targets and feed features to forecasting models.
