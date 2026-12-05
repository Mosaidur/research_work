# Paper info

## Title
Comparative analysis of modern machine learning models for retail sales forecasting

## Authors
Luka Hobor; Mario Brcic; Lidija Polutnik; Ante Kapetanovic

## Year
2026 (published 2026-07-08 per journal page)

## Journal/Venue
Croatian Operational Research Review (CRORR), Vol. 17, No. 2

## Journal type & category
Peer-reviewed journal, operational research / applied forecasting. Quartile: Q3 claimed; verify on Scimago.

## Paper type
Empirical comparative study (journal article)

## Link
[CRORR article page](https://ojs.srce.hr/crorr/article/view/39789) (DOI: Not accessed / not stated). A related arXiv version is reported in search results: [arXiv 2506.05941](https://arxiv.org/abs/2506.05941) (match to the journal version not verified).

## Access level
Abstract / journal landing page only. Full text not read.

## Abstract (paraphrased)
The study addresses demand forecasting for brick-and-mortar retail, where accuracy drives inventory cost. It benchmarks statistical baselines, tree ensembles (XGBoost, LightGBM) and deep models (N-BEATS, N-HiTS, Temporal Fusion Transformer) under four setups that differ in aggregation level and imputation. Localized tree-based models did best; neural models improved with SAITS imputation in aggregated settings but still trailed. The authors argue model choice should match data characteristics rather than architectural complexity.

## Methodology
Four configurations varying aggregation level and imputation strategy; evaluation protocols matched to each model class's typical deployment; SAITS imputation for missing values.

## Models used
Statistical baselines (specific ones Not accessed / not stated); XGBoost; LightGBM; N-BEATS; N-HiTS; Temporal Fusion Transformer; SAITS (imputation).

## Dataset
Brick-and-mortar retail sales with intermittent demand, many missing values and frequent product turnover. Size, period and source: Not accessed / not stated.

## Results
Localized tree-based methods performed best; XGBoost reached the lowest RMSE reported (4.833). SAITS helped neural nets in aggregated settings but they remained behind ensembles.

## Research gap
Not accessed / not stated in the abstract. Implied gap: unclear which model families suit intermittent, sparse, high-turnover product-level data.

## Our possible contribution
- Apply the same tree-vs-deep comparison to HS-product by country export series, which are also sparse and intermittent.
- Test local (per series) vs global/aggregated training at HS2/HS4/HS6 levels.
- Evaluate imputation of missing months/zero flows.

## Novelty angles for our paper
- First (to our knowledge within our index) tree-vs-deep benchmark on Bangladesh HS-level exports.
- Aggregation-level analysis (total, country, HS chapter, HS6) with forecast reconciliation.
- Handling product turnover (new/discontinued HS lines) explicitly.

## Future scope of the paper
Not accessed / not stated.

## How to apply it in our paper
- Use XGBoost/LightGBM as primary strong baselines with lag, calendar and rolling features.
- Include N-BEATS/N-HiTS/TFT as deep comparators.
- Adopt its idea of reporting results per aggregation/imputation configuration.
- Justify "model choice should fit data characteristics" in the discussion.
