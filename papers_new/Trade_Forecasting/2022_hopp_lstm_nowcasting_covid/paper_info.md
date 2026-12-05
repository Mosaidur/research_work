# Performance of long short-term memory artificial neural networks in nowcasting during the COVID-19 crisis

- **Authors:** Daniel Hopp
- **Year:** 2022
- **Venue:** arXiv preprint (stat.ML, cross-listed cs.LG, econ.EM); report no. 74
- **Publisher:** arXiv
- **DOI:** arXiv-issued 10.48550/arXiv.2203.11872 (related DOI 10.13140/RG.2.2.34063.92324 also listed)
- **Link:** [arXiv 2203.11872](https://arxiv.org/abs/2203.11872)
- **Peer-reviewed:** No (preprint).
- **Relevance:** Topic 1 (LSTM export forecasting under shocks), Topic 5 (interpretability in library).
- **Access level:** Abstract read; metrics from abstract summary.
- **Abstract summary:** Compares LSTM with DFM for global merchandise export values and volumes and services exports across Q2-Q4 2020 and Q1-Q2 2021; evaluated with MAE and RMSE; LSTM better in two-thirds of variable/quarter combinations, with smaller revisions; introduces an interpretability method.
- **Dataset:** Global merchandise trade and services export series with real-time data vintages (source not shown).
- **Research gap contribution:** Evaluation under COVID shocks is directly relevant to 2020 Bangladesh export disruption; product-level equivalent not tested.

## Full-text notes (round 13)
- **Version read:** abstract only (same access limits as the 2021 Hopp paper).
- **Stated:** LSTM vs DFM with actual data vintages, Q2-Q4 2020 and Q1-Q2 2021; MAE and RMSE; LSTM better in two-thirds of variable-quarter combinations. Numbers and settings not shown.

## Full-text notes (round 16, from the PDF; UNCTAD Research Paper 62)
- **Method:** LSTM (tuned epochs, batch size, hidden states, layers; average of 10 networks) vs DFM; 100 random feature draws of 5-20 variables per target from a 116-series pool; five data vintages.
- **Data:** the same three targets; hyperparameter training Q2 2005 to Q3 2016; test Q4 2016 to Q4 2019.
- **Results:** LSTM lower average MAE and RMSE across vintages and targets, with one exception (RMSE two months before services). A single LSTM is faster than the DFM in 97% of runs; the 10-network LSTM is faster in only 46%.
- **Limitations (stated):** stochastic outputs need averaging; no feature-contribution interpretability; tuning was scaled back for 300 runs; the DFM was capped at 20 features, which biases the timing comparison.
