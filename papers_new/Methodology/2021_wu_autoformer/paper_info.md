# Autoformer: Decomposition Transformers with Auto-Correlation for Long-Term Series Forecasting

- **Authors:** Haixu Wu, Jiehui Xu, Jianmin Wang, Mingsheng Long
- **Year:** 2021
- **Venue:** Advances in Neural Information Processing Systems 34 (NeurIPS 2021)
- **Publisher:** NeurIPS
- **DOI:** arXiv-issued 10.48550/arXiv.2106.13008
- **Links:** [arXiv 2106.13008](https://arxiv.org/abs/2106.13008) · [NeurIPS poster](https://neurips.cc/virtual/2021/poster/28217) · [code](https://github.com/thuml/Autoformer)
- **Peer-reviewed:** Yes (conference).
- **Relevance:** Topic 1 (transformer forecasting with built-in trend decomposition; interpretable components).
- **Access level:** Abstract and project pages read via search results; full text not read.
- **Summary:** Treats series decomposition as an internal block and replaces self-attention with an auto-correlation mechanism at sub-series level, with reported gains across six benchmarks including economics.
- **Research gap contribution:** Transformer baseline to compare with TFT and N-BEATS on annual or monthly HS series.

## Full-text notes (round 14)
- **Version read:** arXiv HTML v5; about 35% verbatim; the rest from a summary.
- **Method:** Auto-Correlation (FFT-based, O(L log L)) replaces self-attention; series decomposition inside encoder and decoder; 2 encoder and 1 decoder layers; input length 96.
- **Data:** ETT, electricity (321 customers), exchange rates, traffic, weather, ILI; splits 6:2:2 (ETT) and 7:1:2 (others).
- **Results (summary):** horizon-336 MSE: ETT 0.339, electricity 0.231, exchange 0.509, traffic 0.622, weather 0.359; authors report a 38% relative improvement; one univariate ETT figure differs between table and text (0.154 vs 0.145).
- **Limitations (summary):** models may degenerate on random or weakly coherent data; best input length is dataset-specific.
