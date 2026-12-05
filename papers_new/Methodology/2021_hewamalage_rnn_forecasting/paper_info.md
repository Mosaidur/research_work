# Recurrent Neural Networks for Time Series Forecasting: Current status and future directions

- **Authors:** Hansika Hewamalage, Christoph Bergmeir, Kasun Bandara
- **Year:** 2021
- **Venue:** International Journal of Forecasting, vol. 37(1), pp. 388-427
- **Publisher:** Elsevier
- **DOI:** [10.1016/j.ijforecast.2020.06.008](https://doi.org/10.1016/j.ijforecast.2020.06.008)
- **arXiv:** [1909.00590](https://arxiv.org/abs/1909.00590)
- **Peer-reviewed:** Yes (journal).
- **Relevance:** Topic 1 (review of RNN and LSTM forecasting practice; guidance on data preparation and evaluation).
- **Access level:** Metadata from search results and EconPapers; full text not read.
- **Summary:** Reviews the status of RNN forecasting and open directions, including practical choices for training and evaluation.
- **Research gap contribution:** Guides design of LSTM baselines for HS-8 series; the first 70 include a deep-learning survey (Benidis et al.), which covers different ground.

## Full-text notes (round 14)
- **Version read:** arXiv HTML v5; about 35% verbatim plus a second chunk to about 70%; the final 21% not read.
- **Methods:** Elman RNN, LSTM with peepholes, GRU; stacked and sequence-to-sequence architectures; Adam, Adagrad and COCOB; hyperparameter tuning with SMAC; median over 10 seeds; benchmarks ETS and auto.arima.
- **Data:** CIF 2016 (72 monthly), NN5 (111 daily), M3 monthly (1,428), M4 monthly (48,000), Wikipedia traffic (997 daily), tourism monthly (366).
- **Results (summary, Table 5 partly misaligned):** on CIF, auto.arima mean SMAPE 11.70, ETS 11.88, stacked LSTM 10.4; no model significantly better than benchmarks on CIF, M3, tourism or M4; on M4 ARIMA beats all RNNs.
- **Limitations (authors):** univariate, single-seasonality, fixed-origin validation; RNNs work well only for related series; SMAPE is unstable near zero.
