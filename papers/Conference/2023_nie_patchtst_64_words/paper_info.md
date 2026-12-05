# A Time Series is Worth 64 Words: Long-term Forecasting with Transformers

## Title
A Time Series is Worth 64 Words: Long-term Forecasting with Transformers

## Authors
Yuqi Nie, Nam H. Nguyen, Phanwadee Sinthong, Jayant Kalagnanam

## Year
2023

## Venue
ICLR 2023 (International Conference on Learning Representations)

## Venue quality
CORE rank: unranked/unknown (not verified). Acceptance at ICLR 2023 confirmed.

## Paper type
Conference paper (method)

## Link
[arXiv 2211.14730](https://arxiv.org/abs/2211.14730) | [ICLR 2023 page](https://iclr.cc/virtual/2023/poster/10876)

## Access level
Abstract only; full text not read

## Abstract (paraphrased)
The paper introduces PatchTST, a Transformer for multivariate forecasting and self-supervised representation learning. It splits each series into subseries-level patches used as tokens and treats each channel independently with shared weights. Patching keeps local semantics, cuts attention cost and allows longer look-back windows. The authors report better long-term accuracy than prior Transformer models and gains from masked pre-training and transfer to other datasets.

## Methodology
Patching; channel-independence; supervised and self-supervised (masked) pretraining.

## Models used
PatchTST; comparison baselines Not accessed / not stated

## Dataset
Datasets Not accessed / not stated (abstract does not name them)

## Results
Reported SOTA long-term forecasting accuracy versus Transformer baselines; numbers Not accessed / not stated

## Research gap
Benchmarks are long-horizon, mostly high-frequency series; short low-frequency economic/trade panels not covered (based on abstract).

## Our possible contribution
- Apply this work's ideas (channel-independent shared model across many country or HS series) to the Bangladesh EPB country-wise and HS-level export data, FY2010-2026.
- Benchmark against classical baselines (naive, seasonal naive, ETS, ARIMA) on a short, shock-prone export panel.
- Report accuracy by country and by HS chapter, including sparse or intermittent series.

## Novelty angles for our paper
- Application to Bangladesh EPB country x HS export data (novelty relative to this collection only; not exhaustively verified).
- Handling of structural breaks (RMG dominance, COVID-19 FY2020-21, LDC graduation, market access changes).
- Comparison of global versus per-series models on heterogeneous country/product series.

## Future scope of the paper
Transfer of pretrained representations suggests pretraining on all countries/HS codes then fine-tuning on sparse ones.

## How to apply it in our paper
- Use as: channel-independent shared model across many country or HS series.
- Rolling-origin evaluation with FY holdouts (e.g., last 2-3 fiscal years).
- Cite for methodology justification and in the related-work section.
- Extend with exogenous covariates (exchange rate, partner GDP) where the method allows.
