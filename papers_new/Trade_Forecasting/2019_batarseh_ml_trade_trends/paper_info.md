# Application of Machine Learning in Forecasting International Trade Trends

- **Authors:** Feras Batarseh, Munisamy Gopinath, Ganesh Nalluru, Jayson Beckman
- **Year:** 2019
- **Venue:** arXiv preprint; presented at AAAI Fall Symposium FSS-19 (workshop)
- **Publisher:** arXiv
- **DOI:** arXiv-issued 10.48550/arXiv.1910.03112
- **Link:** [arXiv 1910.03112](https://arxiv.org/abs/1910.03112)
- **Peer-reviewed:** Workshop paper, not a journal. Treat as a preprint.
- **Relevance:** Topic 1 and 3 (ARIMA, gradient boosting, XGBoost, LightGBM applied to commodity-level trade forecasting).
- **Access level:** Abstract page read.
- **Methods:** ARIMA, GBoosting, XGBoosting, LightGBM and K-Means clustering of countries.
- **Data:** Open-government international trade transaction data (source not named).
- **Results:** Not shown quantitatively in the abstract.
- **Research gap contribution:** Closest method match to your plan (tree boosting for commodity trade), but without explainability and without a Bangladesh focus.

## Full-text notes (round 12)
- **Version read:** abstract only. arXiv HTML returned 404; the PDF could not be read.
- **Methods (abstract):** ARIMA, gradient boosting, XGBoost, LightGBM; K-Means clustering of countries. Hyperparameters, validation scheme, metrics and results: not shown.
- **Data (abstract):** open-government international trade transaction data for individual commodities. Source and time span: not shown.
- **Use for us:** cite for the model set only; do not quote results until the full text is read.

## Full-text notes (round 16, from the PDF; supersedes the abstract-only note)
- **Method:** linear regression, K-means, Pearson correlation, ARIMA (beef), gradient boosting, XGBoost and LightGBM (learning rate 0.01, depth 8, feature fraction 0.6, early stopping at 500).
- **Data:** USDA FAS GATS bilateral trade for seven commodities (wheat, milk, rice, corn, beef, soy, sugar), annual; beef 1989-2018 with 2019-2021 forecast; merged with 30+ economic variables from World Bank WITS and the US ITC gravity portal. Sample size not stated.
- **Results:** LightGBM R² 0.88 (beef), 0.73 (sugar), 0.66 (corn); XGBoost quality 69%. The text does not say whether R² is in-sample or out-of-sample.
- **Limitations (stated):** no limitations section; the authors plan more commodities and models and interpretable results for policymakers.
