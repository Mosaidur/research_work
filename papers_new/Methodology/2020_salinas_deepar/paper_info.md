# DeepAR: Probabilistic forecasting with autoregressive recurrent networks

- **Authors:** David Salinas, Valentin Flunkert, Jan Gasthaus, Tim Januschowski
- **Year:** 2020
- **Venue:** International Journal of Forecasting, vol. 36(3), pp. 1181-1191
- **Publisher:** Elsevier
- **DOI:** [10.1016/j.ijforecast.2019.07.001](https://doi.org/10.1016/j.ijforecast.2019.07.001)
- **arXiv:** [1704.04110](https://arxiv.org/abs/1704.04110)
- **Peer-reviewed:** Yes (journal).
- **Relevance:** Topic 1 and 3 (probabilistic forecasts of many related series, such as HS-8 product series).
- **Access level:** Metadata and abstract summary from search results; full text not read.
- **Abstract summary:** Trains an autoregressive recurrent network on many related series to produce probabilistic forecasts of future distributions.
- **Research gap contribution:** Suits panel of HS-8 product series; uncertainty bands are useful for policy forecasts.

## Full-text notes (round 13)
- **Version read:** arXiv HTML v3, main text and supplement verbatim (Table 1 garbled in extraction).
- **Architecture:** three-layer autoregressive LSTM that outputs likelihood parameters; Gaussian likelihood for real data and negative binomial for counts; scaling by item mean; 200 sample paths at prediction time.
- **Data:** parts (1,046 monthly series), electricity (370 hourly series), traffic (963 hourly series), Amazon ec (534,884 weekly series).
- **Results:** normalised rho-risk and ND; on electricity DeepAR ND 0.07 vs MatFact 0.16; traffic 0.17 vs 0.20.
- **Limitations (authors):** tuning could overfit the hyperparameters; missing-data evaluation omitted; rolling-window results reuse one model without retraining.
- **Use for us:** the probabilistic output suits HS-8 forecasts with uncertainty bands; grid-search tuning on a small validation split needs care.
