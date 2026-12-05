# Machine learning to assess relatedness: the advantage of using firm-level data

- **Authors:** Giambattista Albora, Andrea Zaccaria
- **Year:** 2022
- **Venue:** arXiv preprint (revised June 2022); journal version not shown
- **Publisher:** arXiv
- **DOI:** arXiv-issued 10.48550/arXiv.2202.00458
- **Link:** [arXiv 2202.00458](https://arxiv.org/abs/2202.00458)
- **Peer-reviewed:** No (preprint at time of reading).
- **Relevance:** Topic 2 and 3 (ML relatedness measures for forecasting exports; firm vs country data).
- **Access level:** Abstract page read.
- **Abstract summary:** Compares network-based and ML measures of product relatedness for forecasting exports at country and firm level; finds relatedness is scale-dependent and that firm-level data are more informative.
- **Research gap contribution:** Suggests relatedness results depend on data level; the EPB data is product-level, so the level choice matters.

## Full-text notes (round 12)
- **Version read:** arXiv HTML, v3, including Conclusions (verbatim).
- **Methods:** one random forest per product (1,233 products) predicting whether a firm or country exports the product after 5 years, using RCA inputs. Hyperparameters tuned on validation F1 (max depth usually below 10). Baselines: Product Space, taxonomy network, RCA.
- **Data:** ISTAT export data for 71,826 Italian firms, 1996-2017, 4-digit HS (1,233 products); UN COMTRADE for 169 countries, 1996-2017, same products. Random split of firms: 20,000 train, 20,000 validation, 31,826 test.
- **Metrics and results (firm-level test):** best F1 RCA 0.050 / RF 0.166 / Product Space 0.110 / taxonomy 0.126; ROC-AUC RF 0.936 vs Product Space 0.919. Firm-trained RF also beats the country-trained Product Space when predicting countries.
- **Limitations (authors):** severe class imbalance (about 0.4% positives), so accuracy and ROC-AUC are misleading; one dataset and one task.
- **Use for us:** a direct template for an HS-8 export-prediction benchmark with imbalance-aware metrics (F1, AUC-PR).
