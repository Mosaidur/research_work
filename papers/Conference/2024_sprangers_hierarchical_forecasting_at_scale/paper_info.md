# Paper info

## Title
Hierarchical Forecasting at Scale

## Authors
Olivier Sprangers; Wander Wadman; Sebastian Schelter; Maarten de Rijke

## Year
2024 (arXiv Oct 2023, v2 Feb 2024)

## Journal/Venue
International Journal of Forecasting, vol. 40(4), pp. 1689-1700 (a journal article, not a conference paper; placed in the Conference folder per the global/hierarchical forecasting slice).

## Journal or conference type & quality
Elsevier forecasting journal; quartile: claimed high-tier, verify (not checked against Scimago).

## Paper type
Methods paper with M5 benchmark and industry deployment

## Link
[DOI 10.1016/j.ijforecast.2024.02.006](https://doi.org/10.1016/j.ijforecast.2024.02.006) | [arXiv 2310.12809](https://arxiv.org/abs/2310.12809)

## Access level
Abstract / metadata only (arXiv abstract and RePEc record).

## Abstract (paraphrased)
Classic hierarchical forecasting methods struggle when the number of series is very large. The authors train a single bottom-level model with a sparse loss function aligned to the product and/or temporal hierarchy, so outputs are coherent without a separate reconciliation step. On M5 the loss gives up to about 10% better RMSE than the baseline loss; at the e-commerce firm bol product-level forecasts improved by about 2%.

## Methodology
Sparse hierarchical loss that penalises errors at aggregate levels via a sparse aggregation matrix, applied to a bottom-level global model; compared against unreconciled and reconciled baselines on cross-sectional and temporal hierarchies.

## Models used
LightGBM on M5 per the search summary (the abstract cites a bottom-level model with a hierarchical loss); production model at bol: Not accessed / not stated.

## Dataset
M5 (Walmart) public dataset; proprietary bol.com data.

## Results
Up to 10% RMSE improvement on M5; 5-10% gains across defined cross-sectional hierarchies; about 2% in production (as reported in abstract-level sources).

## Research gap
Scalable coherent forecasting for millions of series; no application to trade data.

## Our possible contribution (bullets)
- First application of a sparse hierarchical loss to HS-product x country export hierarchies.
- Compare with MinT reconciliation on the EPB hierarchy (total -> HS chapter -> HS6 -> country).

## Novelty angles for our paper (bullets)
- Coherent forecasts with one global model for thousands of country-HS series.
- Temporal hierarchy (month -> quarter -> FY) matched to fiscal-year reporting.

## Future scope of the paper
Not accessed / not stated.

## How to apply it in our paper (bullets)
- Define hierarchy: total -> section -> HS chapter -> HS4 -> HS6, crossed with region -> country.
- Train one LightGBM/NN with a hierarchy-aware loss and test against reconciliation baselines.
- Report accuracy at every level and coherence.
