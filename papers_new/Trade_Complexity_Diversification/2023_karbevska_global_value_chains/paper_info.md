# Mapping Global Value Chains at the Product Level

- **Authors:** Lea Karbevska, César A. Hidalgo
- **Year:** 2023
- **Venue:** arXiv preprint (econ.GN)
- **Publisher:** arXiv
- **DOI:** arXiv-issued 10.48550/arXiv.2308.02491
- **Link:** [arXiv 2308.02491](https://arxiv.org/abs/2308.02491)
- **Peer-reviewed:** No (preprint at time of reading).
- **Relevance:** Topic 2 and Topic 4 (product-level trade linkages; ML plus trade theory).
- **Access level:** Abstract only.
- **Abstract summary:** Infers product-level value-chain links from fine-grained trade data using machine learning and trade theory, with proportional allocation of flows across 300+ regions and 1,200+ products.
- **Limitations (stated):** Described by the authors as an "approximate method".
- **Research gap contribution:** Product-level network inference; relevant for HS-8 linkage analysis of Bangladesh's basket.

## Full-text notes (round 13)
- **Version read:** arXiv HTML v1, full text including appendix (reference list excluded).
- **Method:** a backward-and-forward algorithm using export and import RCA features with proportional allocation of trade flows; four thresholds tuned by grid search on OECD labels; top three input candidates per product.
- **Data:** OEC regional trade data, 2017-2020, 9 countries, 306 regions, 1,220 HS4 and 5,890 HS6 products; OECD ICIO used for tuning. The text and the appendix disagree on the number of industries (45 vs 44).
- **Results:** precision 0.67 on OECD labels (84 true positives, 48 false positives); a manual check of 50 machinery products found at least one correct input for 70%, vs 30% for a random baseline.
- **Limitations (authors):** not perfectly accurate; not a complete input-output network; four-parameter tuning is slow; no benchmark for the trade results.
