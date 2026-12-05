# An Empirical Evaluation of Generic Convolutional and Recurrent Networks for Sequence Modeling

- **Authors:** Shaojie Bai, J. Zico Kolter, Vladlen Koltun
- **Year:** 2018
- **Venue:** arXiv preprint (cs.LG)
- **Publisher:** arXiv
- **DOI:** arXiv-issued 10.48550/arXiv.1803.01271
- **Links:** [arXiv 1803.01271](https://arxiv.org/abs/1803.01271) · [code](https://github.com/locuslab/TCN)
- **Peer-reviewed:** No (preprint).
- **Relevance:** Topic 1 (temporal convolutional networks as an alternative to LSTM for sequence forecasting).
- **Access level:** Abstract read via search results.
- **Summary:** Reports that a simple convolutional sequence model often beats standard recurrent networks such as LSTM, with longer effective memory.
- **Research gap contribution:** Convolutional baseline for HS-8 monthly series, in addition to LSTM and GRU.

## Full-text notes (round 14)
- **Version read:** arXiv HTML v2 (supplementary material); about 40k of 77k characters verbatim; the rest from a summary.
- **Method:** causal dilated 1D convolutions with residual blocks; LSTM, GRU and RNN baselines grid-searched at matched size.
- **Data:** adding problem, copy memory, sequential MNIST, JSB Chorales, Nottingham, word and character PTB, WikiText-103, LAMBADA, text8.
- **Results:** sequential MNIST 99.0 (TCN) vs 87.2 and 96.2 for LSTM and GRU; word PTB perplexity 88.68 (TCN) vs 78.93 (LSTM), so LSTM is better there.
- **Limitations (authors):** evaluation must keep the raw sequence up to the effective history length; transfer to longer-memory domains may need larger kernels or depth.
