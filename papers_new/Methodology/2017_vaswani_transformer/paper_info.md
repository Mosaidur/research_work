# Attention Is All You Need

- **Authors:** Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N. Gomez, Lukasz Kaiser, Illia Polosukhin
- **Year:** 2017
- **Venue:** Advances in Neural Information Processing Systems 30 (NIPS 2017, now NeurIPS)
- **Publisher:** NeurIPS
- **DOI:** arXiv-issued 10.48550/arXiv.1706.03762
- **Links:** [arXiv 1706.03762](https://arxiv.org/abs/1706.03762) · [NeurIPS proceedings](https://papers.neurips.cc/paper/7181-attention-is-all-you-need)
- **Peer-reviewed:** Yes (conference).
- **Relevance:** Topic 1 (the Transformer architecture behind TFT, Informer, Autoformer and other forecasting models in the list).
- **Access level:** Metadata and abstract summary from search results; full text not read. Reported BLEU figures differ between versions of the paper, so do not quote numbers without checking.
- **Summary:** Proposes the Transformer, which uses attention only and drops recurrence and convolutions.
- **Research gap contribution:** Architecture reference for any transformer-based forecasting baseline.

## Full-text notes (round 14)
- **Version read:** arXiv HTML v7; full text verbatim except the reference tail.
- **Architecture:** 6-layer encoder and decoder, d_model 512, 8 heads; sinusoidal positions; Adam with 4,000 warm-up steps; dropout 0.1; label smoothing 0.1; beam search.
- **Data:** WMT 2014 English-German (about 4.5M pairs) and English-French (36M); newstest2014; WSJ parsing.
- **Results:** BLEU 27.3 (base) and 28.4 (big) on English-German; the English-French big-model score differs between table (41.8) and text (41.0); training cost 3.3e18 FLOPs (base), 2.3e19 (big).
- **Limitations (authors):** self-attention cost grows as n squared for long sequences; future work on local attention and other modalities.
