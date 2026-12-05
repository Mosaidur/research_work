# Implementation plan: Eckert, Hyndman, Panagiotelis (2021) - Bayesian forecast reconciliation of Swiss exports

**Access basis: ABSTRACT-ONLY** (working-paper abstract + RePEc citation). Base models, named reconciliation variants, priors, frequency, period and metrics are NOT known. Steps marked [FT] need full-text confirmation; where unknown we use standard MinT/ETS/ARIMA choices as stated assumptions, not as the paper's method.

## 1. Goal
Reproduce the idea of coherent forecasts over a destination x product hierarchy (13,118 Swiss series) on EPB data: country x HS series that sum to HS totals, country totals and the national total. Test whether reconciliation (incl. Bayesian variant with bias terms and non-negativity) improves accuracy for a garment-concentrated, zero-heavy developing-country export basket.

## 2. Data required and EPB mapping
- Bottom level: monthly US$ value per (country_iso2, HS6) from de-cumulated EPB reports (fiscal-month 1 = July). Upper levels by aggregation: HS4, HS2, HS section; country; region (continent/bloc); total.
- Grouped (cross-classified) structure: country x HS is not a tree, so use a grouped summing matrix S (country, HS, region, and country x HS2 intermediate nodes).
- Fields: fiscal_year, fiscal_month, country_iso2, hs_code, hs_level, value_usd. Optional: region lookup table (own build).
- Scale control: restrict bottom level to e.g. top 50 countries x HS6 with >= N non-zero months; remainder aggregated into "Other" nodes so S stays tractable.

## 3. Preprocessing specific to this method
1. Build monthly bottom series; verify HS2 sum = country total (parser validation) so hierarchy is additive by construction.
2. Fix negatives from de-cumulation (set to 0 or flag); non-negativity constraint depends on this.
3. Keep levels in US$ (reconciliation needs additivity; do NOT log-transform before reconciling; if base models use logs, back-transform first).
4. Construct summing matrix S (n_all x n_bottom) with sparse scipy matrices; save node-name index.
5. Drop series with long all-zero spans or aggregate them; record the count.

## 4. Method implementation steps
1. Generate base forecasts for all nodes (h = 1..12 months): seasonal-naive, ETS, ARIMA (statsforecast); optionally LightGBM global model as ML base. [FT: which base models the paper used]
2. Implement reconciliation baselines: bottom-up, top-down (proportions), OLS, WLS (structural/variance scaling), MinT-shrink (shrinkage covariance of in-sample one-step residuals).
3. Implement non-negative reconciliation (constrained QP, e.g., cvxpy/osqp) on the reconciled bottom-level vector.
4. Implement Bayesian reconciliation: treat base forecasts as noisy observations of coherent mean with prior on bottom-level mean; allow bias parameter for base forecast errors (estimated from past forecast errors) and informative prior (e.g., from seasonal naive or last-year values). Posterior mean = reconciled forecast. [FT: exact likelihood, prior form, bias estimation, covariance estimator - do not finalise until read]
5. Covariance handling: with thousands of bottom series use diagonal/shrunk covariance; test full vs shrunk on a small subset (top 20 countries x top 20 HS4).
6. Outputs: reconciled forecasts at all levels, coherence check (S b = y), accuracy by level.
7. Hyperparameters: shrinkage intensity, prior variance scale, bias window length, base-model family, aggregation threshold for "Other".
8. Baselines for comparison: base (unreconciled) forecasts and each reconciliation variant above; direct ML models.

## 5. Training/validation design
- Rolling origin, expanding window: first origin ~FY2015-16 (need >= 5 years), step 6 or 12 months, horizons 1-12; final holdout latest complete fiscal year.
- Residuals for covariance computed only from data before each origin (no leakage).
- Metrics: MASE/RMSSE (scaled, zero-safe), RMSE, WAPE; report per level (total, country, HS2, HS6) and skill vs base; Diebold-Mariano / MCB test on reconciled vs base.

## 6. Libraries
pandas, numpy, scipy.sparse, statsforecast, hierarchicalforecast (MinT, ERM, BottomUp, TopDown), statsmodels, cvxpy or osqp, lightgbm, PyMC/numpyro only if full posterior sampling is attempted, scikit-learn, matplotlib.

## 7. Risks and limitations
- Abstract-only: Bayesian variant may not be reproducible exactly; we may implement a MinT-with-prior approximation and must label it so.
- Dimensionality: tens of thousands of country x HS6 nodes; covariance estimation unstable with many zero/intermittent series.
- Intermittent bottom series violate Gaussian assumptions; non-negativity helps but not probabilistic coherence.
- Length: ~15 fiscal years of monthly data (~180 points) is short; HS revisions break HS6 continuity.
- Cumulative-release revisions inject noise into bottom series.

## 8. Effort and deliverables
- ~12-15 days: S-matrix and hierarchy (2), base forecasts (3), reconciliation variants (3), Bayesian/constrained version (3), evaluation and tables (2), buffer (2).
- Deliverables: hierarchy builder module, reconciliation notebook/scripts, accuracy-by-level table, coherence/negativity diagnostics, short methods note.

## 9. Confirm in full text
- Exact Bayesian model: priors, bias estimation, treatment of covariance and non-negativity.
- Data frequency, sample period, forecast horizons, evaluation protocol, metrics.
- Base forecasting models and which reconciliation methods were benchmarks.
- Computation strategy for 13,118 series (sampling vs closed form) and runtime.
- Reported accuracy gains by level, to set expectations.
