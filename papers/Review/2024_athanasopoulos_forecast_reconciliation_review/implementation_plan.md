# Implementation plan: Athanasopoulos et al. (2024), Forecast reconciliation: A review (IJF)

**Basis: ABSTRACT ONLY** (RePEc). Known: reconciliation of hierarchical/grouped series from cross-sectional or temporal aggregation or general linear constraints; coherence and often accuracy gains; ML, Bayesian and probabilistic perspectives; applications in economics, energy, tourism, retail, demography. Specific methods (e.g. which weighting schemes) are unseen; flagged [FULL-TEXT].

## 1. Goal of using this item in our study
- Make country x HS forecasts coherent with totals (total exports, per-country totals, per-HS2 totals) via reconciliation.
- Use the review's method family to choose reconciliation approaches to implement and compare, including a probabilistic extension.
- Cite for the methodological justification of the hierarchical-forecasting contribution listed in IMPLEMENTATION_PLAN.md.

## 2. Data required & mapping to EPB fields
- Hierarchy (grouped, not purely nested): Total -> Country (about 200) and Total -> HS2 chapter -> HS4 -> HS6, with Country x HS cross-product as bottom level. EPB provides country-level and HS rows with USD values, so a summing matrix S can be built exactly.
- Temporal hierarchy: monthly -> quarterly -> fiscal year (from de-cumulated monthly values).
- Need coherent historical data: check that bottom values sum to published totals (EPB totals vs sum of lines); document discrepancies.

## 3. Preprocessing specific to the method
- Build a consistent bottom-level matrix (months x bottom series); fill missing as zero only where verified absent.
- Limit the bottom level for tractability: country x HS2 first (about 200 x 97), then top-K country x HS4; aggregate remainder into an "other" node so sums stay exact.
- Level-scale handling: use log or scaled errors for base forecasts but reconcile on original (USD) scale; handle non-negativity (reconciled forecasts can go negative; apply non-negative reconciliation or truncate with note).
- Keep de-cumulation consistent across levels (differencing at bottom, then sum).

## 4. Implementation steps
1. Read the review [FULL-TEXT]; list reconciliation methods, weighting options, and guidance on large hierarchies and non-negativity.
2. Build the summing matrix S for the grouped structure; unit-test that S times bottom equals every aggregate.
3. Generate base forecasts at all levels with ETS/ARIMA and a global ML model (shared protocol).
4. Apply bottom-up, top-down (proportions), OLS, WLS (structural/variance), MinT (shrinkage) reconciliation.
5. Optionally add temporal and cross-temporal reconciliation (monthly/quarterly/annual).
6. Optionally evaluate probabilistic reconciliation (bootstrapped or Gaussian) for interval coherence.
7. Compare accuracy base vs reconciled by level; analyse where aggregation helps sparse series.
8. Write method paragraph and results with figures by level.

## 5. Validation design
- Rolling-origin; last 2-3 FYs held out; horizons 1, 3, 6, 12 months; covariance estimated only from training residuals.
- Metrics: MASE and RMSE per level, plus average relative MAE vs base forecasts; CRPS/energy score if probabilistic.
- Report improvements by country and HS chapter; check coherence residuals equal zero.
- Test sensitivity to the covariance estimator and to the choice of bottom level.

## 6. Libraries/tools
Python: statsforecast (HierarchicalReconciliation), hierarchicalforecast (Nixtla), scikit-learn, scipy sparse for S. R fallback: fable / FoReco for cross-temporal checks. (Tool choice ours, not from abstract.)

## 7. Risks & data limitations
- Very large, sparse bottom level makes MinT covariance estimates unstable; need shrinkage or structural scaling.
- Negative reconciled values in intermittent series.
- Short monthly history (about 190 points) for covariance estimation.
- Trade-specific hierarchy is not discussed in the abstract; adapting is our responsibility.
- HS changes across years can break the hierarchy.

## 8. Effort estimate & deliverables
- Reading: 1 day. Hierarchy build and tests: 2 days. Base forecasts: 2 days. Reconciliation experiments: 3 days. Temporal/probabilistic extension: 2-3 days. Write-up: 1 day. Total about 11-12 days.
- Deliverables: S-matrix builder, base and reconciled forecast tables, accuracy-by-level tables, coherence checks, methods text.

## 9. What to confirm in the full text
- Complete list and notation of reconciliation methods; recommended defaults.
- Advice on large/sparse hierarchies, non-negativity, and grouped structures.
- Probabilistic and cross-temporal sections and software references.
- Any empirical evidence in economics applications.
- Journal quartile.
