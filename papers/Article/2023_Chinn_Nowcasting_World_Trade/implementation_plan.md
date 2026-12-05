# Implementation plan: Chinn, Meunier, Stumpner (2023), Nowcasting World Trade with ML: a three-step approach (NBER WP 31419)

**Basis: ABSTRACT ONLY** (via search results). Known: three steps (predictor pre-selection, factor extraction, ML regression), about 600 variables, best combination clearly beats benchmarks; about 26% lower RMSE than a diffusion-index benchmark (per Banque de France version); models listed: LARS, PCA, macroeconomic random forest, diffusion index, dynamic factor model, elastic net, OLS, Markov-switching. Exact data and tuning unseen; flagged [FULL-TEXT].

## 1. Goal of using this item in our study
- Template for nowcasting Bangladesh exports from many early indicators: pre-select, extract factors, regress with ML.
- Apply to in-year nowcasting of EPB figures (partial-fiscal-year cumulative releases) and to monthly aggregate and country series.
- Adopt the diffusion-index benchmark as the reference model.

## 2. Data required & mapping to EPB fields
- Target: monthly export value USD (total, then top countries, then RMG/non-RMG), de-cumulated from EPB.
- Predictors: (a) internal: lags of EPB series by country/HS2 and partial-month cumulative values as they arrive; (b) external, monthly: partner industrial production/PMI, global trade indicators (e.g. CPB world trade, container throughput), BDT/USD, oil price, commodity prices, Google-type indicators optional. Collect about 50-100 variables (not 600; limited by accessible sources).
- Release-timing metadata: when each EPB cumulative file is published (to build pseudo-real-time vintages).

## 3. Preprocessing specific to the method
- Make predictors stationary (log-differences, year-on-year growth), standardise, align to fiscal-month calendar; handle ragged edge (missing latest observations) by vintage-aware panels.
- Pre-selection requires training-window-only computation to avoid leakage.
- Target treatment: use log growth; flag negative de-cumulation artefacts and revised releases.

## 4. Implementation steps
1. Read the paper [FULL-TEXT]; extract the exact pre-selection rule (LARS / correlation-type), factor count selection, ML regressors, evaluation windows.
2. Assemble the indicator panel and EPB target; document sources and release lags.
3. Implement benchmark: diffusion index (PCA factors then OLS), plus AR benchmark.
4. Step 1: pre-selection (LARS/Lasso path or t-stat screening) inside each training window.
5. Step 2: PCA (or dynamic factors) on selected variables.
6. Step 3: regressors: elastic net, random forest/GBM, (macroeconomic random forest if implementation available) with factors plus lags.
7. Pseudo-real-time nowcast: re-estimate each month using data available at that point; evaluate 0-, 1- and 2-month-ahead nowcast horizons.
8. Replicate on aggregate first, then country and HS2 series.
9. Add Markov-switching or regime indicator as check for COVID period.

## 5. Validation design
- Pseudo-out-of-sample, expanding window with the last 2-3 FYs as test; vintage-aware.
- Metrics: RMSE and MAE (log growth), relative RMSE vs diffusion-index and AR benchmark, DM test; sign accuracy of growth.
- Stability across subperiods (pre/post COVID); per-country results.
- Variable-importance and selection frequency report.

## 6. Libraries/tools
Python: scikit-learn (LassoLars, ElasticNet, RandomForest, PCA), statsmodels (DynamicFactor, MarkovRegression), lightgbm; R `MRF` for macroeconomic random forest (check availability); pandas-datareader/FRED/IMF/World Bank APIs for indicators (verify licences).

## 7. Risks & data limitations
- The paper nowcasts a world aggregate with about 600 indicators; for one country with a short sample (about 190 months) factor and ML estimation are noisy.
- Real-time vintages for external indicators are hard to reconstruct; approximations may inflate accuracy.
- Revisions and de-cumulation noise in EPB target.
- Country-level and HS-level series are sparse and volatile.
- Generalisation of the 26% gain to our setting is not assured.

## 8. Effort estimate & deliverables
- Reading: 1 day. Data collection: 4 days. Benchmarks: 1.5 days. Three-step pipeline: 4 days. Pseudo-real-time evaluation: 3 days. Country/HS extension: 2 days. Write-up: 1 day. Total about 16-17 days.
- Deliverables: indicator dataset with dictionary, nowcast pipeline code, accuracy tables vs benchmarks, variable-selection analysis, methods text.

## 9. What to confirm in the full text
- Exact pre-selection algorithms and factor extraction details; number of factors.
- Variable list and publication-lag treatment.
- Evaluation window, horizons, RMSE gains per model, and crisis-period behaviour.
- Whether code or data are shared.
- Final publication status beyond working paper.
