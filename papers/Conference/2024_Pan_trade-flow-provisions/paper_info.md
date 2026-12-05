# Paper info

## Title
International Trade Flow Prediction with Bilateral Trade Provisions

## Authors
Zijie Pan, Stepan Gordeev, Jiahui Zhao, Ziyi Meng, Caiwen Ding, Sandro Steinbach, Dongjin Song

## Year
2024 (arXiv v1, 23 June 2024)

## Conference name & location
NOT CONFIRMED. The PDF carries an AAAI-style copyright line (AAAI 2024 template), but no accepted venue was found. Treat as an arXiv preprint, not a verified conference paper.

## Conference quality (CORE rank / indexing / publisher)
Not accessed / not stated (venue unverified). Quality verified: NO.

## Paper type
arXiv preprint (venue unconfirmed).

## Link
[arXiv:2407.13698](https://arxiv.org/abs/2407.13698)

## Access level
Abstract only.

## Abstract (paraphrased)
Predicts bilateral trade flows with a focus on preferential trade agreement (PTA) provisions, arguing the gravity model has limits. A two-stage approach uses explainable ML for variable selection and factorization models for pairwise interactions among provisions; the authors claim better accuracy and insight.

## Methodology
Stage 1: SHAP-based variable selection among PTA provisions. Stage 2: factorization machines for pairwise interaction effects.

## Models used (specific named models only)
SHAP explainer, Factorization Machine; gravity model as the reference framework.

## Dataset
Not accessed / not stated ("comprehensive datasets" in the abstract).

## Results
Improved predictive accuracy claimed; numbers: Not accessed / not stated.

## Research gap
Many PTA provisions and multicollinearity make isolating provision effects difficult in gravity models.

## Our possible contribution (Bangladesh country-wise HS export forecasting)
- Add trade-agreement/preferential-access features (EU EBA, GSP, SAFTA, APTA) to country-wise forecasts.
- Use SHAP for driver interpretation.

## Novelty angles for our paper
- ML-gravity hybrid for Bangladesh with LDC-graduation (2026) preference-loss scenarios.
- Factorization/interaction modelling of country x product effects.

## Future scope of the paper
Not stated in accessed text.

## How to apply it in our paper
- Build gravity-style features (GDP, distance, agreements) alongside time-series features.
- Use SHAP-based feature selection then a flexible model; compare with PPML gravity.
