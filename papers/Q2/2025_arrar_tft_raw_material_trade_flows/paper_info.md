# High-accuracy prediction of international raw material trade flows using temporal fusion transformer

## Title
High-accuracy prediction of international raw material trade flows using temporal fusion transformer

## Authors
Djihad Arrar and co-authors (Ounoughi, Kamel, Kalvet, Tiits, Ben Yahia per search record; first names and author order not verified)

## Year
2025

## Journal/Venue
International Journal of Data Science and Analytics, vol. 20, pp. 5631-5651

## Journal type & category
Peer-reviewed journal; data science / analytics; Springer. Quartile: Q2 (claimed; verify on Scimago)

## Paper type
Empirical forecasting study (deep learning)

## Link
[DOI 10.1007/s41060-025-00781-4](https://doi.org/10.1007/s41060-025-00781-4)

## Access level
Abstract fragments / bibliographic record only (publisher page not accessible); full text not accessed

## Abstract (paraphrased)
The study applies a temporal fusion transformer to forecast international raw-material trade flows using an enriched UN Comtrade dataset, aiming to beat conventional machine-learning methods in accuracy and robustness. It presents itself as the first use of transformer-based multi-horizon forecasting for raw-material trade. Keywords include bilateral trade, time series analysis and TFT.

## Methodology
Multi-horizon forecasting with TFT on bilateral trade series; enrichment features and evaluation protocol not accessed.

## Models used
Temporal Fusion Transformer (TFT); conventional ML baselines (specific names not accessed).

## Dataset
UN Comtrade, enriched with additional variables (details not accessed). Raw-material bilateral flows.

## Results
Claimed to outperform conventional ML baselines; a secondary search summary mentions robustness during COVID-19 and the Ukraine conflict - not verified from the paper. Numbers not accessed.

## Research gap
Abstract-level: scarcity of transformer-based multi-horizon models for bilateral commodity trade.

## Our possible contribution
- Adapt TFT to Bangladesh EPB country x HS monthly/annual exports
- Use known-future covariates (tariff regime, LDC status, exchange rate) in TFT
- Use TFT attention for interpretability of drivers

## Novelty angles for our paper
- TFT on a single exporter with country and HS static covariates
- Shock-robustness test on FY2020 and FY2025
- Short history (FY2010-2026) vs the large Comtrade panel: pooling strategy

## Future scope of the paper
Not accessed / not stated

## How to apply it in our paper
- Use TFT as a deep-learning benchmark vs ETS/ARIMA/GBM
- Static covariates: country, HS chapter; time-varying: exchange rate, partner GDP
- Report variable-importance outputs
