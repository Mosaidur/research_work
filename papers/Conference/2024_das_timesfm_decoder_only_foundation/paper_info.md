# A decoder-only foundation model for time-series forecasting

## Title
A decoder-only foundation model for time-series forecasting

## Authors
Abhimanyu Das, Weihao Kong, Rajat Sen, Yichen Zhou

## Year
2024

## Venue
Proceedings of the 41st International Conference on Machine Learning (ICML 2024), PMLR 235, pp. 10148-10167

## Venue quality
CORE rank: unranked/unknown (not verified).

## Paper type
Conference paper (foundation model)

## Link
[PMLR v235 das24c](https://proceedings.mlr.press/v235/das24c.html)

## Access level
Abstract/proceedings page only; full text not read

## Abstract (paraphrased)
The authors build a time-series foundation model inspired by large language models: a patched decoder-style attention network pretrained on a large corpus of real and synthetic series. Without any task-specific training it gets close to the best supervised models tuned per dataset. It gives zero-shot forecasts across domains, horizons and time granularities. Pretraining data reportedly drew heavily on Google Trends and Wikipedia pageviews (per Google Research blog).

## Methodology
Patch-as-token decoder-only transformer, large-scale pretraining, zero-shot evaluation.

## Models used
TimesFM (about 200M parameters per Google Research blog); comparators Not accessed / not stated

## Dataset
Pretraining: about 100B real-world time points (Google blog); evaluation datasets Not accessed / not stated

## Results
Zero-shot accuracy near supervised SOTA and better than ARIMA/ETS per Google blog; exact metrics Not accessed / not stated

## Research gap
Pretraining corpus is not trade-focused; zero-shot behaviour on short monthly/annual export panels untested in the abstract.

## Our possible contribution
- Apply this work's ideas (zero-shot foundation-model benchmark against ARIMA/ETS/ML) to the Bangladesh EPB country-wise and HS-level export data, FY2010-2026.
- Benchmark against classical baselines (naive, seasonal naive, ETS, ARIMA) on a short, shock-prone export panel.
- Report accuracy by country and by HS chapter, including sparse or intermittent series.

## Novelty angles for our paper
- Application to Bangladesh EPB country x HS export data (novelty relative to this collection only; not exhaustively verified).
- Handling of structural breaks (RMG dominance, COVID-19 FY2020-21, LDC graduation, market access changes).
- Comparison of global versus per-series models on heterogeneous country/product series.

## Future scope of the paper
Fine-tuning on trade data and covariate support are natural extensions.

## How to apply it in our paper
- Use as: zero-shot foundation-model benchmark against ARIMA/ETS/ML.
- Rolling-origin evaluation with FY holdouts (e.g., last 2-3 fiscal years).
- Cite for methodology justification and in the related-work section.
- Extend with exogenous covariates (exchange rate, partner GDP) where the method allows.
