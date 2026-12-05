# CatBoost: unbiased boosting with categorical features

- **Authors:** Liudmila Prokhorenkova, Gleb Gusev, Aleksandr Vorobev, Anna Veronika Dorogush, Andrey Gulin
- **Year:** 2018
- **Venue:** Advances in Neural Information Processing Systems 31 (NeurIPS 2018)
- **Publisher:** NeurIPS
- **DOI:** arXiv-issued 10.48550/arXiv.1706.09516 (NeurIPS record: [proceedings.neurips.cc](https://papers.nips.cc/paper/2018/hash/14491b756b3a51daac41c24863285549-Abstract.html))
- **arXiv:** [1706.09516](https://arxiv.org/abs/1706.09516)
- **Peer-reviewed:** Yes (conference).
- **Relevance:** Topic 1 and 3 (gradient boosting with native categorical features, such as HS chapter or destination country).
- **Access level:** Metadata from search results; full text not read.
- **Summary:** Proposes ordered boosting to reduce prediction shift from target leakage, and a method for handling categorical features in gradient boosting.
- **Research gap contribution:** Alternative to XGBoost and LightGBM when the EPB data has many categorical fields.

## Full-text notes (round 14)
- **Version read:** arXiv HTML returned 404; ar5iv read to about 40k of 110k characters verbatim; the rest from a summary.
- **Method:** ordered boosting (permutation-based residuals) to avoid prediction shift; ordered target statistics for categorical features; oblivious (symmetric) trees.
- **Data (summary):** nine public datasets (Adult, Amazon, Click, Epsilon, KDD 2009, and others); spans not shown.
- **Results (summary):** CatBoost logloss on Adult 0.270, Amazon 0.139, Click 0.392, Epsilon 0.265; competitors shown as relative increases.
- **Limitations (summary):** subsampling cannot fully avoid prediction shift; Ordered mode about 1.7 times slower than Plain on Epsilon.
- **Use for us:** native categorical handling suits HS chapter and destination fields.
