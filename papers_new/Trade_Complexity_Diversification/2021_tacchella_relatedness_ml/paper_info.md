# Relatedness in the Era of Machine Learning

- **Authors:** Andrea Tacchella, Andrea Zaccaria, Marco Miccheli, Luciano Pietronero
- **Year:** 2021
- **Venue:** arXiv preprint (physics.soc-ph, econ.GN)
- **Publisher:** arXiv
- **DOI:** arXiv-issued 10.48550/arXiv.2103.06017
- **Link:** [arXiv 2103.06017](https://arxiv.org/abs/2103.06017)
- **Peer-reviewed:** No (preprint).
- **Relevance:** Topic 2 and 3 (decision-tree and network-embedding predictions of industry relatedness and future exports; Continuous Projection Space).
- **Access level:** Abstract page read.
- **Summary:** Argues that co-location relatedness (Product Space) predicts worse than simple autocorrelation because of noisy trade data; shows many-product correlations via decision trees improve forecasts; proposes Continuous Projection Space, which the authors report outperforms co-location and network methods.
- **Research gap contribution:** Direct comparison target for tree-based relatedness forecasts on HS-8 data.

## Full-text notes (round 12)
- **Version read:** arXiv HTML, full text verbatim.
- **Models:** XGBoost, one boosted forest per product (defaults except n_estimators=30); Continuous Projection Space (random-forest link predictors, VAE then t-SNE, Gaussian kernel). Baselines: Product Space, taxonomy, RCA.
- **Data:** UN COMTRADE; binary link when RCA >= 1; about 169 countries and 5,053 products; scores from 2007-2013, validated on 2012-2018; links predicted 5 years ahead. Leave-13-countries-out validation, repeated 3 times.
- **Metrics and results:** BestF1, precision@1000, mAP@10. Versus Product Space, XGBoost gives +350% precision@1000 and +96% BestF1; CPS +259% and +46%. RCA alone beats Product Space on precision@1000 by more than twice.
- **Limitations (authors):** CPS underperforms the many-to-one tree models; tree models lose interpretability; generalisation to other units is less likely for trees. The denoised dataset relies on an unpublished reference.
- **Use for us:** supports an XGBoost link-prediction benchmark on HS-8 RCA links, with leave-countries-out validation.
