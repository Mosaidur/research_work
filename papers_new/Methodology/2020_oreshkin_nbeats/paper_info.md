# N-BEATS: Neural basis expansion analysis for interpretable time series forecasting

- **Authors:** Boris N. Oreshkin, Dmitri Carpov, Nicolas Chapados, Yoshua Bengio
- **Year:** 2020 (ICLR 2020; arXiv 2019)
- **Venue:** International Conference on Learning Representations (ICLR 2020)
- **Publisher:** OpenReview / ICLR
- **DOI:** arXiv-issued 10.48550/arXiv.1905.10437
- **Link:** [arXiv 1905.10437](https://arxiv.org/abs/1905.10437) · [ICLR 2020 poster](https://iclr.cc/virtual_2020/poster_r1ecqn4YwB.html)
- **Peer-reviewed:** Yes (conference).
- **Relevance:** Topic 1 (deep forecasting with interpretable basis outputs; M3/M4 benchmarks).
- **Access level:** Abstract and search summary read; full text not read.
- **Abstract summary:** Deep stack of fully connected blocks with backward and forward residual links; the interpretable variant uses trend and seasonality bases. Reports state-of-the-art results on M3, M4 and tourism data.
- **Research gap contribution:** Benchmark deep model with interpretable outputs; not tested on trade data.

## Full-text notes (round 13)
- **Version read:** arXiv HTML v4; Sections 1-5.2 and Tables 1-10 verbatim; Appendix C from a summary.
- **Architecture:** fully connected blocks with backcast and forecast outputs and doubly residual stacking; generic (N-BEATS-G) and interpretable (N-BEATS-I, trend and seasonality stacks). Headline results use an ensemble of 180 models with median aggregation.
- **Data:** M4 (100,000 series), M3 (3,003 series), tourism (1,311 series). Time spans not shown.
- **Results:** M4 average sMAPE I+G 11.135 vs the M4 winner 11.374; M3 I+G 12.37 vs Theta 13.01; interpretable variant without a performance drop.
- **Limitations (authors):** no dedicated section; the meta-learning explanation is conjecture; headline results rely on large ensembles.
