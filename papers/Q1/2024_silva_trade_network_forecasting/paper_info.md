# Paper info

## Title
Machine learning and economic forecasting: The role of international trade networks

## Authors
Thiago Christiano Silva, Paulo Victor Berri Wilhelm, Diego R. Amancio

## Year
2024 (Sep 2024; vol. 649, article 129977)

## Journal/Venue
Physica A: Statistical Mechanics and its Applications (Elsevier). Preprint: arXiv:2404.08712; Banco Central do Brasil WP 597.

## Journal type & category
Q1 (claimed; verify on Scimago). Physics / statistical mechanics. Quartile not verified and may differ by year.

## Paper type
Research article (methodology/application)

## Link
[https://doi.org/10.1016/j.physa.2024.129977](https://doi.org/10.1016/j.physa.2024.129977)

## Access level
Abstract/summary only (search snippets and Crossref metadata); full text not read.

## Abstract (paraphrased)
The study adds network-topology measures from the international trade network to supervised regressors for forecasting GDP growth. Using section-level HS trade data for nearly 200 countries, it finds that network features improve forecasts and that non-linear models (random forest, boosting) beat linear ones.

## Methodology
Trade network built from HS-section bilateral flows; centrality/topology features extracted; supervised regression with and without network features.

## Models used
Random Forest and boosting models versus linear models (exact list Not accessed / not stated).

## Dataset
Section-level HS trade data, nearly 200 countries (period Not accessed / not stated).

## Results
Network features improve GDP-growth forecasts; non-linear models outperform linear ones (numbers Not accessed / not stated).

## Research gap
Trade-network information was not routinely used in ML macro forecasting.

## Our possible contribution
- Use network features (partner centrality, product complexity) as predictors of Bangladesh export values.
- Reverse the direction: forecast exports rather than GDP.

## Novelty angles for our paper
- Network features at country-HS level for export forecasting rather than GDP.
- Add Bangladesh's own position (diversification, partner concentration) as features.

## Future scope of the paper
Not accessed / not stated.

## How to apply it in our paper
- Compute partner-country centrality from Comtrade networks per year and add as exogenous covariates.
- Test improvement over models without network features (ablation).
