# Deep Learning for Time Series Forecasting: Tutorial and Literature Survey

## Title
Deep Learning for Time Series Forecasting: Tutorial and Literature Survey

## Authors
Konstantinos Benidis, Syama Sundar Rangapuram, Valentin Flunkert, Yuyang Wang, Danielle Maddix, Caner Turkmen, Jan Gasthaus, Michael Bohlke-Schneider, David Salinas, Lorenzo Stella, Francois-Xavier Aubet, Laurent Callot, Tim Januschowski

## Year
2022

## Venue
ACM Computing Surveys 55(6), 1-36 (online 2022; print issue dated 2023 per DBLP)

## Venue quality
Quartile: claimed; verify (not verified here).

## Paper type
Review / tutorial survey

## Link
[DOI 10.1145/3533382](https://doi.org/10.1145/3533382) | [arXiv 2004.10240](https://arxiv.org/abs/2004.10240)

## Access level
Abstract only; full text not read

## Abstract (paraphrased)
The survey states that deep learning forecasters are now often the methods of choice, including in competitions such as M4 and M5. It introduces the field, explains the building blocks of deep forecasting models in depth and surveys recent literature.

## Methodology
Tutorial plus literature survey; taxonomy details Not accessed / not stated

## Models used
Specific models Not accessed / not stated in abstract (building-block level coverage)

## Dataset
Not applicable (survey)

## Results
Qualitative: deep methods are often top performers (per abstract).

## Research gap
General-purpose; no trade/export-specific guidance (based on abstract).

## Our possible contribution
- Apply this work's ideas (justification for deep global models and choice of building blocks) to the Bangladesh EPB country-wise and HS-level export data, FY2010-2026.
- Benchmark against classical baselines (naive, seasonal naive, ETS, ARIMA) on a short, shock-prone export panel.
- Report accuracy by country and by HS chapter, including sparse or intermittent series.

## Novelty angles for our paper
- Application to Bangladesh EPB country x HS export data (novelty relative to this collection only; not exhaustively verified).
- Handling of structural breaks (RMG dominance, COVID-19 FY2020-21, LDC graduation, market access changes).
- Comparison of global versus per-series models on heterogeneous country/product series.

## Future scope of the paper
Probabilistic and hierarchical forecasting integration.

## How to apply it in our paper
- Use as: justification for deep global models and choice of building blocks.
- Rolling-origin evaluation with FY holdouts (e.g., last 2-3 fiscal years).
- Cite for methodology justification and in the related-work section.
- Extend with exogenous covariates (exchange rate, partner GDP) where the method allows.
