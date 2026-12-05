# Paper info

## Title
AI-Powered Trade Forecasting: A Data-Driven Approach to Saudi Arabia's Non-Oil Exports

## Authors
Musab Aloudah, Mahdi Alajmi, Alaa Sagheer, Abdulelah Algosaibi, Badr Almarri, Eid Albelwi

## Year
2025 (vol. 9, issue 4, article 94)

## Journal/Venue
Big Data and Cognitive Computing (MDPI)

## Journal type & category
Q1 (claimed; verify on Scimago). Computer science / AI-oriented open-access journal, MDPI. Quartile not verified.

## Paper type
Research article (applied forecasting)

## Link
[https://doi.org/10.3390/bdcc9040094](https://doi.org/10.3390/bdcc9040094)

## Access level
Abstract only (Crossref metadata and search snippets); publisher full text returned 403.

## Abstract (paraphrased)
The paper forecasts Saudi non-oil exports to support Vision 2030 diversification. It compares LSTM, several Transformer variants, stacking/blending ensembles, XGBoost and Random Forest on historical export and GDP data. A tuned Transformer was the most accurate, and a blending ensemble also did well. SHAP and partial dependence plots showed recent export lags were the key predictors.

## Methodology
Time-series ML/DL benchmarking with lag features, ensemble blending (XGBoost meta-learner), Temporal Fusion Transformer with GDP, and explainability (SHAP, PDP).

## Models used
LSTM; Transformer (advanced variant with more attention heads); Temporal Fusion Transformer; Random Forest; XGBoost; AdaBoost; stacking/blending ensembles with XGBoost meta-learner.

## Dataset
Historical Saudi non-oil export values plus GDP (exact source, size and period Not accessed / not stated).

## Results
Advanced Transformer MAPE 0.73%; non-linear blending ensemble (RF + XGBRegressor + AdaBoost) MAPE 1.23%; Temporal Fusion Transformer with GDP MAPE 5.48%. Lags 1, 2, 3 and 10 were most influential (from abstract).

## Research gap
Works at aggregate non-oil export level only; no destination-country or HS-product disaggregation; adding aggregate macro indicators did not help.

## Our possible contribution
- Apply the same model family to Bangladesh at country x HS level, where data volume supports Transformers.
- Test whether partner-country macro variables help at disaggregated level (contrast with the TFT-GDP finding).
- Add probabilistic forecasts and hierarchical reconciliation.

## Novelty angles for our paper
- Disaggregated (destination x HS) rather than a single aggregate series.
- RMG-dominated, concentrated export basket in a developing economy vs Saudi diversification setting.
- Global models trained across thousands of series with embeddings for country and HS code.
- Rolling-origin evaluation to avoid the optimistic single-split risk common in this literature.

## Future scope of the paper
Not stated in the abstract; likely richer features and other economies (not confirmed).

## How to apply it in our paper
- Reuse the model line-up (LSTM, Transformer, XGBoost, blending ensemble) as our benchmark set.
- Use SHAP/PDP the same way to show lag importance for Bangladesh exports.
- Compare our MAPE on aggregate series with their 0.73%-1.23% range, noting differences in series length and volatility.
