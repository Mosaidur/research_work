# Temporal Fusion Transformers for Interpretable Multi-horizon Time Series Forecasting

- **Authors:** Bryan Lim, Sercan Ö. Arık, Nicolas Loeff, Tomas Pfister
- **Year:** 2021
- **Venue:** International Journal of Forecasting, vol. 37(4), pp. 1748-1764
- **Publisher:** Elsevier
- **DOI:** [10.1016/j.ijforecast.2021.03.012](https://doi.org/10.1016/j.ijforecast.2021.03.012)
- **arXiv:** [1912.09363](https://arxiv.org/abs/1912.09363)
- **Peer-reviewed:** Yes (journal).
- **Relevance:** Topic 1 (interpretable deep forecasting with feature importance), Topic 3. Note: the 70-paper list contains Arrar et al. (2025), which applies TFT to raw-material trade. This paper is the method source, not an application, so it is not a duplicate.
- **Access level:** Abstract and summary read (search results and arXiv abstract). Full methodology not read.
- **Abstract summary:** Attention-based architecture combining gating layers, variable selection, sequence-to-sequence local processing and interpretable multi-head attention for multi-horizon forecasts; shows three interpretability use cases.
- **Research gap contribution:** Reference for interpretable deep forecasting; not evaluated on HS-level trade data here.

## Full-text notes (round 13)
- **Version read:** arXiv HTML v3; main text verbatim; dataset details (Appendix A) from a summary.
- **Architecture:** gated residual networks, variable selection, static covariate encoders, LSTM local layer, one interpretable multi-head attention layer; quantile outputs P10/P50/P90.
- **Data:** electricity (370 customers, hourly), traffic (440 freeways, hourly), retail (Favorita, daily), volatility (41 indices, daily); about 100k to 500k samples each.
- **Results:** normalised q-risk at P50/P90: electricity 0.055/0.027; traffic 0.095/0.070; retail 0.354/0.147; volatility 0.039/0.020. DeepAR P50 on electricity 0.075.
- **Limitations (authors):** baselines imputed unknown future inputs with the last value; local processing hurts electricity; no strong persistent attention pattern on volatility; about 6 GPU-hours per electricity model.
