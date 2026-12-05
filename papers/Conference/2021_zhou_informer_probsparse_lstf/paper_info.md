# Informer: Beyond Efficient Transformer for Long Sequence Time-Series Forecasting

## Title
Informer: Beyond Efficient Transformer for Long Sequence Time-Series Forecasting

## Authors
Haoyi Zhou, Shanghang Zhang, Jieqi Peng, Shuai Zhang, Jianxin Li, Hui Xiong, Wancai Zhang

## Year
2021

## Venue
Proceedings of the AAAI Conference on Artificial Intelligence, 35(12), 11106-11115 (AAAI-21)

## Venue quality
CORE rank: unranked/unknown (not verified). Reported as AAAI-21 Best Paper (per the official code repository).

## Paper type
Conference paper (full paper, method)

## Link
[AAAI OJS](https://ojs.aaai.org/index.php/AAAI/article/view/17325) | [arXiv 2012.07436](https://arxiv.org/abs/2012.07436)

## Access level
Abstract/metadata only (search snippet); full text not read

## Abstract (paraphrased)
Standard Transformers struggle with long-sequence forecasting because of quadratic attention cost, memory use and step-by-step decoding. Informer addresses this with a sparse attention mechanism of O(L log L) cost, a distilling operation that halves the input at each encoder layer, and a generative decoder that emits the whole long horizon in one pass. On four large datasets the authors report clear gains over existing methods.

## Methodology
ProbSparse self-attention, self-attention distilling, generative-style decoder for long sequence time-series forecasting (LSTF).

## Models used
Informer (ProbSparse attention Transformer); baselines: Not accessed / not stated

## Dataset
Four large-scale datasets (names Not accessed / not stated)

## Results
Reported to significantly outperform existing methods on the four datasets; numeric values Not accessed / not stated

## Research gap
Targets long-horizon forecasting on high-frequency sensor/energy type series; no export, trade or short annual/monthly economic panels evaluated (based on abstract).

## Our possible contribution
- Apply this work's ideas (long-horizon deep baseline for monthly export series) to the Bangladesh EPB country-wise and HS-level export data, FY2010-2026.
- Benchmark against classical baselines (naive, seasonal naive, ETS, ARIMA) on a short, shock-prone export panel.
- Report accuracy by country and by HS chapter, including sparse or intermittent series.

## Novelty angles for our paper
- Application to Bangladesh EPB country x HS export data (novelty relative to this collection only; not exhaustively verified).
- Handling of structural breaks (RMG dominance, COVID-19 FY2020-21, LDC graduation, market access changes).
- Comparison of global versus per-series models on heterogeneous country/product series.

## Future scope of the paper
Later work (e.g., PatchTST) questions whether Transformer attention beats simple linear baselines; our data are short, so test this explicitly.

## How to apply it in our paper
- Use as: long-horizon deep baseline for monthly export series.
- Rolling-origin evaluation with FY holdouts (e.g., last 2-3 fiscal years).
- Cite for methodology justification and in the related-work section.
- Extend with exogenous covariates (exchange rate, partner GDP) where the method allows.
