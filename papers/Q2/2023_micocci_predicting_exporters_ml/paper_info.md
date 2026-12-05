# Paper information

## Title
Predicting exporters with machine learning

## Authors
Francesca Micocci, Armando Rungi

## Year
2023

## Journal/Venue
World Trade Review, vol. 22(5), pp. 584-607 (Cambridge University Press)

## Journal type & category
Trade/economics journal; Q2 (claimed; verify on Scimago - not checked); Cambridge University Press.

## Paper type
Applied ML research article (firm level)

## Link
[Cambridge Core page](https://cambridge.org/core/journals/world-trade-review/article/predicting-exporters-with-machine-learning/6C2FE8A65C9C0E9560D14687FF1EBC98) (preprint arXiv 2107.02512)

## Access level
Abstract / search summary only

## Abstract (paraphrased)
The authors train several algorithms on financial data of exporting and non-exporting French firms (2010-2018) to estimate how far non-exporters are from export status. A Bayesian additive regression tree variant handling missing attributes performed best (accuracy up to about 0.90, per the arXiv version). Predictions were robust to alternative exporter definitions, and the scores could support trade promotion and trade-potential assessment.

## Methodology
Binary classification with several ML algorithms; robustness to exporter definitions.

## Models used
BART-MIA (Bayesian Additive Regression Trees with Missingness In Attributes); other algorithms not named in what was seen

## Dataset
French firm financial data, exporters and non-exporters, 2010-2018; size not seen

## Results
BART-MIA best, accuracy up to 0.90 (arXiv version).

## Research gap
Firm-level, one developed country; no product-destination forecasting or developing-country setting.

## Our possible contribution
- Classify which country-HS pairs are likely to become active exports (new-market/new-product prediction).
- Compute export-potential scores per HS chapter and destination.

## Novelty angles for our paper
- Extensive-margin prediction (new export links) for Bangladesh.
- Combine with intensive-margin value forecasting.

## Future scope of the paper
Extend from firm to product-destination level and include policy shocks.

## How to apply it in our paper
- Add a classification module: probability that an HS-country pair exports above a threshold next year.
- Use tree-based ensembles (RF, XGBoost, BART) with missingness handling.
