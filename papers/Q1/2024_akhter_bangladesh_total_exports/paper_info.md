# Paper info

## Title
Forecasting and unveiling the impeded factors of total export of Bangladesh using nonlinear autoregressive distributed lag and machine learning algorithms

## Authors
Tanzin Akhter, Tamanna Siddiqua Ratna, Ferdous Ahmed, Md. Ashraful Babu, Syed Far Abid Hossain

## Year
2024 (Sep 2024; vol. 10, issue 17, e36274)

## Journal/Venue
Heliyon

## Journal type & category
Q1 (claimed; verify on Scimago). Multidisciplinary, open-access journal (Cell Press / Elsevier). Quartile not verified (Scimago was not reachable).

## Paper type
Research article (econometric + forecasting)

## Link
[https://doi.org/10.1016/j.heliyon.2024.e36274](https://doi.org/10.1016/j.heliyon.2024.e36274)

## Access level
Abstract only (via DOAJ/PubMed-index snippets and Crossref metadata); full text not read.

## Abstract (paraphrased)
The study examines how oil-price movements and inflation affect Bangladesh's total export volume, using a nonlinear ARDL (NARDL) model to capture asymmetry. It then compares Prophet and LSTM for forecasting export volume. LSTM was reported as more accurate than Prophet. The authors conclude that the export sector needs diversification to reduce exposure to oil-price shocks.

## Methodology
NARDL (asymmetric/partial-sum decomposition of oil price) with symmetry tests for long- and short-run effects; then forecasting comparison of Prophet vs LSTM on the export series.

## Models used
NARDL; Prophet; LSTM.

## Dataset
Bangladesh total export volume with oil price and inflation, annual, about 1991-2021 (period from search summaries; source and exact size Not accessed / not stated).

## Results
LSTM beat Prophet with RMSE of 1.88 (as reported in the abstract). Positive and negative oil shocks both raised export earnings in the long run, and both reduced them in the short run. Inflation had a negative short-run and positive long-run effect.

## Research gap
Forecasting is limited to the aggregate export series; no country-wise or HS-product-level forecasting; very short annual series; only two forecasting models.

## Our possible contribution
- Move from aggregate annual exports to monthly/annual country x HS-level series from EPB (2010-2026).
- Compare many more models (ARIMA/ETS, Prophet, XGBoost/LightGBM, LSTM/GRU, Transformer) with rolling-origin validation.
- Add exogenous drivers (oil price, exchange rate, partner GDP) at partner-country level.
- Link forecasts to diversification (Herfindahl/market concentration) policy questions.

## Novelty angles for our paper
- First country-wise HS-level forecasting benchmark for Bangladesh with a public pipeline.
- Hierarchical forecast reconciliation (HS -> country -> total) that this paper does not do.
- Show that asymmetric exogenous effects (NARDL-style features) improve ML forecasts at disaggregated level.
- Much larger sample, so DL is better justified than with ~30 annual points.

## Future scope of the paper
Include more macro variables and sectoral (RMG vs non-RMG) breakdowns; test other DL models; extend to export destinations (suggested by the diversification conclusion; the full text was not read, so this is inferred).

## How to apply it in our paper
- Use it as the main Bangladesh-specific ML export forecasting baseline in the literature review.
- Replicate Prophet vs LSTM on the total-export series as a sanity baseline, then show disaggregated gains.
- Reuse oil price and inflation as exogenous regressors (with positive/negative change decomposition).
- Cite its diversification conclusion to motivate the country/product-level analysis.
