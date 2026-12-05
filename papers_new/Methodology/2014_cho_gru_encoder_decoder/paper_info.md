# Learning Phrase Representations using RNN Encoder-Decoder for Statistical Machine Translation

- **Authors:** Kyunghyun Cho, Bart van Merriënboer, Caglar Gulcehre, Dzmitry Bahdanau, Fethi Bougares, Holger Schwenk, Yoshua Bengio
- **Year:** 2014
- **Venue:** Proceedings of EMNLP 2014, pp. 1724-1734
- **Publisher:** ACL
- **DOI:** [10.3115/v1/D14-1179](https://doi.org/10.3115/v1/D14-1179)
- **arXiv:** [1406.1078](https://arxiv.org/abs/1406.1078)
- **Peer-reviewed:** Yes (conference).
- **Relevance:** Topic 1 (origin of the GRU, a recurrent unit that can replace LSTM in forecasting models).
- **Access level:** Metadata and abstract summary from search results. **The GRU is not named in the search snippets; check the full PDF before attributing the GRU to this paper.**
- **Summary:** Proposes an RNN encoder-decoder for phrase representations in statistical machine translation.
- **Research gap contribution:** Recurrent baseline in addition to LSTM for HS-8 series.

## Full-text attempt (round 15)
- **Result:** ACL PDF returned unreadable binary; whether the GRU is introduced in this paper remains unconfirmed.


## Full-text notes (round 16, from the PDF; corrects the earlier open question)
- **Gated unit:** the paper introduces the gated hidden unit with reset and update gates (Section 2.3, Equations 5-8), motivated by the LSTM. The name "GRU" does not appear in the text. The gated unit is therefore attributed to this paper, but the name is a later usage.
- **Method:** RNN encoder-decoder (1,000 hidden units, rank-100 embeddings, maxout output); Adadelta with SGD; scores added as a feature to a Moses phrase table; continuous-space LM baseline.
- **Data:** WMT'14 English-French (Europarl, news commentary, UN and crawled corpora); newstest2012-2013 for tuning, newstest2014 for testing.
- **Results:** test BLEU baseline 33.30; RNN 33.87; CSLM+RNN 34.64.
- **Limitations (stated):** replacing the phrase table would need costly sampling, so only rescoring was tested; tested only on written text.
