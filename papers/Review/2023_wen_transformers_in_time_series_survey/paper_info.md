# Transformers in Time Series: A Survey

## Title
Transformers in Time Series: A Survey

## Authors
Qingsong Wen, Tian Zhou, Chaoli Zhang, Weiqi Chen, Ziqing Ma, Junchi Yan, Liang Sun

## Year
2023

## Venue
IJCAI 2023, Survey Track, pp. 6778-6786

## Venue quality
Conference survey track; CORE rank unranked/unknown (not verified).

## Paper type
Survey (conference survey track)

## Link
[DOI 10.24963/ijcai.2023/759](https://doi.org/10.24963/ijcai.2023/759) | [arXiv 2202.07125](https://arxiv.org/abs/2202.07125)

## Access level
Abstract/summary only; full text not read

## Abstract (paraphrased)
The survey reviews Transformer adaptations for time series, organized by network modifications and by application (forecasting, anomaly detection, classification). It also reports empirical studies on robustness, model size and seasonal-trend decomposition, and claims to be the first comprehensive review of the topic.

## Methodology
Taxonomy-based literature review plus empirical studies.

## Models used
Transformer variants (individual names Not accessed / not stated)

## Dataset
Datasets Not accessed / not stated

## Results
Qualitative taxonomy and empirical observations; details Not accessed / not stated

## Research gap
No trade/economic panel focus (based on summary).

## Our possible contribution
- Apply this work's ideas (map of Transformer baselines and robustness caveats) to the Bangladesh EPB country-wise and HS-level export data, FY2010-2026.
- Benchmark against classical baselines (naive, seasonal naive, ETS, ARIMA) on a short, shock-prone export panel.
- Report accuracy by country and by HS chapter, including sparse or intermittent series.

## Novelty angles for our paper
- Application to Bangladesh EPB country x HS export data (novelty relative to this collection only; not exhaustively verified).
- Handling of structural breaks (RMG dominance, COVID-19 FY2020-21, LDC graduation, market access changes).
- Comparison of global versus per-series models on heterogeneous country/product series.

## Future scope of the paper
Authors maintain an updated repository; further directions Not accessed / not stated

## How to apply it in our paper
- Use as: map of Transformer baselines and robustness caveats.
- Rolling-origin evaluation with FY holdouts (e.g., last 2-3 fiscal years).
- Cite for methodology justification and in the related-work section.
- Extend with exogenous covariates (exchange rate, partner GDP) where the method allows.
