# Automatic Time Series Forecasting: The forecast Package for R

- **Authors:** Rob J. Hyndman, Yeasmin Khandakar
- **Year:** 2008
- **Venue:** Journal of Statistical Software, vol. 27(3), pp. 1-22
- **Publisher:** Foundation for Open Access Statistics
- **DOI:** [10.18637/jss.v027.i03](https://doi.org/10.18637/jss.v027.i03)
- **Peer-reviewed:** Yes (software journal).
- **Relevance:** Topic 1 and 3 (statistical baselines: automatic ETS and stepwise ARIMA; the ARIMA and ETS comparisons in the first 70 use these families).
- **Access level:** Metadata and abstract summary from search results; full text not read.
- **Summary:** Describes automatic forecasting with innovations state-space models for exponential smoothing and a stepwise ARIMA algorithm, for seasonal and non-seasonal data.
- **Research gap contribution:** Strong, reproducible statistical baseline for HS-8 series before ML models are compared.

## Full-text notes (round 15)
- **Version read:** JSS landing page (abstract) only. The PDF returned unreadable binary.
- **Stated (abstract):** automatic ETS (innovations state-space models) and stepwise ARIMA for seasonal and non-seasonal data; tested on four real series. Sources, sizes and metrics not readable.

## Full-text notes (round 16, from the PDF; supersedes the abstract-only note)
- **Method:** ETS over 15 exponential smoothing methods and 30 innovations state-space models, estimated by maximum likelihood and selected by AIC; auto.arima with KPSS unit-root tests, a Canova-Hansen seasonal test and a stepwise AIC search.
- **Data:** four illustrative series: US 10-year bond yields (125 monthly obs), US net electricity (55 annual), UK car production (113 quarterly), Australian overseas visitors (240 monthly).
- **Results:** in-sample only, with no out-of-sample test: ETS(M,Md,N) MAPE 1.81%, MASE 0.479; ARIMA(2,1,2) with drift MAPE 2.10%, MASE 0.458.
- **Limitations (stated):** multiplicative-error models are unstable with zeros or negatives; some trend-seasonal combinations can divide by zero; a larger ARIMA space adds uncertainty.
