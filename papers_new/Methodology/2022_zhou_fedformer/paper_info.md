# FEDformer: Frequency Enhanced Decomposed Transformer for Long-term Series Forecasting

- **Authors:** Tian Zhou, Ziqing Ma, Qingsong Wen, Xue Wang, Liang Sun, Rong Jin
- **Year:** 2022
- **Venue:** Proceedings of the 39th International Conference on Machine Learning (ICML 2022), PMLR vol. 162, pp. 27268-27286
- **Publisher:** PMLR
- **DOI:** not shown for the ICML paper. Crossref lists a 2026 reprint at [10.1201/9781003612742-2](https://doi.org/10.1201/9781003612742-2) (book *AI for Time Series*); cite the ICML version (PMLR record: [proceedings.mlr.press/v162/zhou22g](https://proceedings.mlr.press/v162/zhou22g.html))
- **arXiv:** [2201.12740](https://arxiv.org/abs/2201.12740)
- **Peer-reviewed:** Yes (conference).
- **Relevance:** Topic 1 (transformer forecasting with seasonal-trend decomposition and frequency processing; a baseline next to Informer and Autoformer).
- **Access level:** Abstract and proceedings metadata read via search results; full text not read.
- **Summary:** Combines seasonal-trend decomposition with a Transformer that works in the Fourier domain, with linear-complexity attention; reports error reductions over state-of-the-art methods on six benchmarks.
- **Research gap contribution:** Transformer baseline for long-horizon HS-8 forecasts; check the benchmark claims on trade data.

## Full-text notes (round 13)
- **Version read:** arXiv HTML v3; abstract and Sections 1-4.5 verbatim; dataset statistics and training details from a summary.
- **Architecture:** Transformer with seasonal-trend decomposition and Fourier-domain blocks that keep 64 randomly selected modes; a wavelet variant.
- **Data:** six public benchmarks (ETT, electricity, exchange, traffic, weather, ILI); horizons 96-720.
- **Results:** multivariate MSE reduction of 14.8% vs Autoformer overall (over 20% on exchange and ILI); univariate 22.6%.
- **Limitations (authors):** no dedicated section; the two variants perform well on different datasets; more modes do not always help.
