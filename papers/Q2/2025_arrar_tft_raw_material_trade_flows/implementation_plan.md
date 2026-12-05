# Implementation plan: Arrar et al. (2025), Temporal Fusion Transformer for raw-material trade flows

**Evidence status: ABSTRACT-ONLY access** (abstract fragments/bibliographic record; publisher page inaccessible). Known: TFT multi-horizon forecasting on enriched UN Comtrade bilateral raw-material flows, claimed to beat conventional ML; keywords bilateral trade, time series, TFT. COVID/Ukraine robustness only from a secondary summary (unverified). Unknown: enrichment variables, horizons, baselines, hyperparameters, metrics, data frequency. Items marked [FULL-TEXT] need confirmation.

## 1. Goal of adapting this paper
- Build a TFT forecaster for Bangladesh country x HS exports with static covariates (country, HS chapter), observed time-varying covariates and known-future covariates (fiscal month, LDC status, tariff regime), as a deep-learning benchmark against ETS/ARIMA/GBM.
- Use attention/variable-selection weights for interpretability and test shock robustness (FY2020, FY2025).

## 2. Data required and mapping to EPB fields
- Target: value_usd per (country_iso2, hs2/hs4, fiscal-month) after de-cumulation; series id = country x HS.
- Static categoricals: country_iso2, region/income group, HS chapter, section; static reals: distance, mean log value (optional).
- Time-varying known: fiscal-month, FY index, LDC-graduation/pref flag, Ramadan/Eid months, tariff regime dummy.
- Time-varying observed: USD/BDT, partner GDP/IPI (annual interpolated), oil price, COVID stringency index.

## 3. Preprocessing specific to this method
1. Build a regular monthly panel (time_idx integer) with no gaps; fill unobserved months only if truly zero, else mark missing.
2. Series selection for pooling: keep series with >=48 months and >=50% nonzero; group the rest into "other" aggregate to avoid thousands of near-zero series.
3. Target transform: log1p, then per-series standardisation (GroupNormalizer/softplus) inside the model.
4. Encoder length 24-36 months, decoder (prediction) length 12 months; min encoder 12.
5. Assemble known-future covariates through horizon (calendar and policy flags).

## 4. Method/model implementation steps
1. Baselines for comparison: seasonal naive, ETS, SARIMA, LightGBM global (lags+calendar), DeepAR/N-BEATS optionally.
2. TFT: hidden size 32-64, attention heads 2-4, dropout 0.1-0.3, LSTM layers 1, gradient clip 0.1, lr 1e-3 (tune with Optuna), quantile loss at {0.1,0.5,0.9}; max epochs 30-60 with early stopping.
3. Train one global model on all pooled series (addresses short history, per the novelty angle), with static embeddings for country and HS; optionally separate models for RMG and non-RMG.
4. Produce probabilistic multi-horizon forecasts (1-12 months); report median and 80% interval.
5. Interpretation: variable-selection importances, attention across encoder time steps, by country group.
6. Shock tests: train excluding FY2020/FY2025 vs including, and evaluate errors on shock windows.
7. Hierarchy: optional reconciliation (MinT) on TFT outputs, see other plans.

## 5. Validation design
- Rolling-origin: train to Jun FY t-1, validation FY t, test FY t+1 (e.g. test FY2022-23, FY2023-24, FY2024-25 separately); no future covariates beyond what is knowable.
- Metrics: WAPE, MASE, sMAPE (zeros careful), quantile loss/pinball, 80% interval coverage; compare via DM test and Model Confidence Set.
- Report by segment (RMG vs non-RMG, top vs tail countries, horizon).

## 6. Libraries/tools
- Python: pytorch-forecasting + pytorch-lightning (TemporalFusionTransformer), or darts (TFTModel), Optuna, statsforecast and lightgbm for baselines, captum optional. GPU recommended (single consumer GPU is adequate).

## 7. Risks and data limitations
- Short history (about 15 FYs) vs large Comtrade panel; overfitting risk, hence pooling and strong regularisation.
- Sparse/intermittent HS-country series degrade transformer training; handle with aggregation or hurdle model.
- Known-future covariates for LDC/tariff are scenario assumptions.
- Reproducibility (seeds), compute time; TFT gains over GBM often small on short monthly series.

## 8. Effort estimate and deliverables
- 12 to 15 days: panel/covariates 3d; baselines 2d; TFT build/tuning 4-5d; interpretation and shock tests 2d; write-up 1-2d.
- Deliverables: training script/config, forecast tables with quantiles, importance/attention figures, benchmark table.

## 9. What to confirm in the full text
- Exact enrichment variables added to Comtrade and which are known-future vs observed.
- Frequency (annual vs monthly) and horizons; train/test split and baselines used (names).
- TFT hyperparameters and metrics; magnitude of gain over baselines.
- Whether COVID/Ukraine robustness analysis exists and how it was conducted.
- Author list and quartile verification.
