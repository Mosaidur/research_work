# A Comprehensive Survey of Deep Learning for Time Series Forecasting: Architectural Diversity and Open Challenges

## Title
A Comprehensive Survey of Deep Learning for Time Series Forecasting: Architectural Diversity and Open Challenges

## Authors
Jongseon Kim, Hyungjoon Kim, HyunGi Kim, Dongjun Lee, Sungroh Yoon

## Year
2025

## Venue
Artificial Intelligence Review (Springer); arXiv 2411.05793. DOI per arXiv comments: 10.1007/s10462-025-11223-9

## Venue quality
Quartile: claimed; verify.

## Paper type
Survey

## Link
[DOI 10.1007/s10462-025-11223-9](https://doi.org/10.1007/s10462-025-11223-9) | [arXiv 2411.05793](https://arxiv.org/abs/2411.05793)

## Access level
Abstract (arXiv) only; full text not read

## Abstract (paraphrased)
The survey traces forecasting from statistical and machine learning methods to MLP, CNN, RNN, GNN and Transformer architectures, noting that simple linear layers sometimes beat Transformers. It also covers hybrid, diffusion, Mamba and foundation-model approaches and open challenges: channel dependency, distribution shift, causality and feature extraction.

## Methodology
Architecture-centric literature survey.

## Models used
Families: MLP, CNN, RNN, GNN, Transformer, Mamba, diffusion, foundation models (specific named models Not accessed / not stated)

## Dataset
Not applicable (survey)

## Results
Qualitative.

## Research gap
Generic benchmarks; no trade/export evaluation.

## Our possible contribution
- Apply this work's ideas (architecture checklist and distribution-shift framing) to the Bangladesh EPB country-wise and HS-level export data, FY2010-2026.
- Benchmark against classical baselines (naive, seasonal naive, ETS, ARIMA) on a short, shock-prone export panel.
- Report accuracy by country and by HS chapter, including sparse or intermittent series.

## Novelty angles for our paper
- Application to Bangladesh EPB country x HS export data (novelty relative to this collection only; not exhaustively verified).
- Handling of structural breaks (RMG dominance, COVID-19 FY2020-21, LDC graduation, market access changes).
- Comparison of global versus per-series models on heterogeneous country/product series.

## Future scope of the paper
Authors list channel dependency, distribution shift and causality as open challenges.

## How to apply it in our paper
- Use as: architecture checklist and distribution-shift framing.
- Rolling-origin evaluation with FY holdouts (e.g., last 2-3 fiscal years).
- Cite for methodology justification and in the related-work section.
- Extend with exogenous covariates (exchange rate, partner GDP) where the method allows.
