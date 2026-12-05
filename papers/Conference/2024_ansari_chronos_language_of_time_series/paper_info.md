# Chronos: Learning the Language of Time Series

## Title
Chronos: Learning the Language of Time Series

## Authors
Abdul Fatir Ansari, Lorenzo Stella, Caner Turkmen, Xiyuan Zhang, Pedro Mercado, Huibin Shen, Oleksandr Shchur, Syama Sundar Rangapuram, Sebastian Pineda Arango, Shubham Kapoor, Jasper Zschiegner, Danielle C. Maddix, Hao Wang, Michael W. Mahoney, Kari Torkkola, Andrew Gordon Wilson, Michael Bohlke-Schneider, Yuyang Wang

## Year
2024

## Venue
arXiv preprint 2403.07815 (v3, Nov 2024); peer-reviewed venue Not accessed / not stated (arXiv page lists none)

## Venue quality
Preprint; no venue verified, so no rank. CORE: unranked/unknown.

## Paper type
Preprint (foundation model); filed under Conference folder as a benchmark-method paper

## Link
[arXiv 2403.07815](https://arxiv.org/abs/2403.07815)

## Access level
Abstract only; full text not read

## Abstract (paraphrased)
Chronos tokenizes series values via scaling and quantization into a fixed vocabulary and trains T5-family language models on them with cross-entropy loss. Models of 20M to 710M parameters are pretrained on public data plus Gaussian-process synthetic series. On a 42-dataset benchmark it beats others on in-corpus data and matches or sometimes beats dataset-specific methods zero-shot.

## Methodology
Value tokenization, T5 language-model training, data augmentation (TSMix, KernelSynth per search summary), probabilistic forecasts.

## Models used
Chronos (T5-based, 20M-710M)

## Dataset
42-dataset benchmark (dataset names Not accessed / not stated)

## Results
Outperforms on in-domain datasets; comparable/sometimes better zero-shot; numbers Not accessed / not stated

## Research gap
Univariate, no covariates; trade/export panels not studied.

## Our possible contribution
- Apply this work's ideas (probabilistic zero-shot baseline for export series) to the Bangladesh EPB country-wise and HS-level export data, FY2010-2026.
- Benchmark against classical baselines (naive, seasonal naive, ETS, ARIMA) on a short, shock-prone export panel.
- Report accuracy by country and by HS chapter, including sparse or intermittent series.

## Novelty angles for our paper
- Application to Bangladesh EPB country x HS export data (novelty relative to this collection only; not exhaustively verified).
- Handling of structural breaks (RMG dominance, COVID-19 FY2020-21, LDC graduation, market access changes).
- Comparison of global versus per-series models on heterogeneous country/product series.

## Future scope of the paper
Covariate-aware and hierarchical extensions.

## How to apply it in our paper
- Use as: probabilistic zero-shot baseline for export series.
- Rolling-origin evaluation with FY holdouts (e.g., last 2-3 fiscal years).
- Cite for methodology justification and in the related-work section.
- Extend with exogenous covariates (exchange rate, partner GDP) where the method allows.
