# Economic Nowcasting with Long Short-Term Memory Artificial Neural Networks (LSTM)

- **Authors:** Daniel Hopp
- **Year:** 2021
- **Venue:** arXiv preprint (econ.EM, cross-listed cs.LG); journal not shown
- **Publisher:** arXiv
- **DOI:** arXiv-issued 10.48550/arXiv.2106.08901
- **Link:** [arXiv 2106.08901](https://arxiv.org/abs/2106.08901)
- **Peer-reviewed:** No (preprint at time of reading).
- **Relevance:** Topic 1 and Topic 5 (LSTM for trade-value forecasting).
- **Access level:** Abstract only.
- **Abstract summary:** Compares LSTM with a dynamic factor model (DFM) for nowcasting global merchandise export values and volumes and global services exports; reports LSTM superiority without numbers in the abstract; releases the nowcast-lstm library.
- **Limitations (stated):** ANN input contributions to outputs cannot be attributed; motivates interpretability work.
- **Research gap contribution:** Shows LSTM vs DFM for trade aggregates; no HS-8 product-level comparison.

## Full-text notes (round 13)
- **Version read:** abstract only. arXiv HTML returned 404; the PDF could not be read.
- **Stated:** LSTM produces superior results to dynamic factor models for global merchandise export values and volumes and global services exports.
- **Limitation (abstract):** the inability to attribute input contributions to outputs.
- **Use for us:** the nowcast setting is a useful analogy; the settings and metrics are not available.

## Full-text notes (round 16, from the PDF; UNCTAD Research Paper 74)
- **Method:** LSTM (nowcast_lstm, average of 10 networks) vs a dynamic factor model (Kalman filter, maximum likelihood); feature sets of 5-20 variables.
- **Data:** global merchandise export values and volumes and services exports, quarterly growth; training Q2 2005 to Q4 2019; actual vintages March 2020 to October 2021; evaluation Q2 2020 to Q2 2021.
- **Results:** LSTM lower MAE and RMSE in 10 of 15 target-quarter combinations (significant in 6 for MAE and 7 for RMSE); LSTM revisions smaller, about a third of the DFM's on average. The DFM is better in Q2 2020 per-period tables.
- **Limitations (stated):** only five quarters and three targets; the LSTM is slow to reflect the sharp Q2 2020 fall; the interpretability method is experimental.
