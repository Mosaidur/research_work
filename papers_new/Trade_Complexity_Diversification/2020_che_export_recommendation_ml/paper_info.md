# Intelligent Export Diversification: An Export Recommendation System with Machine Learning

- **Authors:** Natasha X. Che (with co-authors on the IMF working paper, not confirmed here)
- **Year:** 2020
- **Venue:** IMF Working Paper (WP/20/175)
- **Publisher:** International Monetary Fund
- **DOI:** [10.5089/9781513555959.001](https://doi.org/10.5089/9781513555959.001)
- **Link:** [IMF landing page](https://www.imf.org/en/publications/wp/issues/2020/08/28/intelligent-export-diversification-an-export-recommendation-system-with-machine-learning-49705)
- **Peer-reviewed:** No (IMF working paper).
- **Relevance:** Topic 2 and 5 (ML export recommendation for diversification; directly relevant to product-level HS data).
- **Access level:** Full-text markdown rendition read.
- **Methods:** Product-based KNN, country-based KNN and SVD (via Python Surprise); cosine similarity; top-N recommendations (N=100); high RCA defined as RCA > 1.
- **Data:** UN Comtrade annual export values; 786 SITC 4-digit categories; about 260 countries; cleaned using the Atlas of Economic Complexity. Test cases: China, India, Chile, Poland.
- **Results (as stated):** Product-KNN hit rate of 17% for China; directional change correct in 9/10 categories for India and 7/10 for Poland.
- **Limitations (stated):** ML recommendations lack explicit economic rationale; KNN scales poorly on sparse data; standard accuracy and MSE metrics are backward-looking.
- **Research gap contribution:** Benchmark for diversification recommendation; uses SITC not HS-8 and does not use explainability.
