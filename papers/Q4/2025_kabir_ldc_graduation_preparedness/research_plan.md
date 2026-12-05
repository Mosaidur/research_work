# Research plan (adapting Kabir 2025 to the EPB dataset)

1. Obtain the full PDF and record its method, data window and destination/product split (currently abstract-level only).
2. Aggregate EPB FY2010-FY2026 exports into apparel (HS 61-62, 63 as needed) versus non-apparel, and by destination blocs (EU, UK, USA, others).
3. Reproduce its descriptive shares (e.g. EU+UK share in FY2023-24) from EPB as a data-consistency check.
4. Produce baseline forecasts per bloc and product group (ETS, ARIMA, LightGBM) with prediction intervals through FY2030.
5. Define graduation scenarios (loss of preference after the transition, GSP+ retention, rules-of-origin tightening) as multiplicative shocks on destination/product forecasts.
6. Compare scenario export losses against baseline uncertainty to show where graduation risk exceeds forecast noise.
7. Validate baselines by rolling-origin tests, reporting by bloc.
8. Discuss policy implications consistent with the paper's preparedness theme.
