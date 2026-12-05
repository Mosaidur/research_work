# Implementation plan: Micocci & Rungi (2023), Predicting exporters with machine learning (BART-MIA)

**Evidence status: ABSTRACT-ONLY access** (abstract/search summary; arXiv 2107.02512 noted but not read). Known: binary classification of exporters vs non-exporters, French firms 2010-2018, BART-MIA best (accuracy up to ~0.90), robust to alternative exporter definitions. Unknown: full algorithm list, features, split, tuning. Items marked [FULL-TEXT] need confirmation. Our adaptation moves from firm level to country x HS pair (extensive margin).

## 1. Goal of adapting this paper
- Predict which country-HS pairs will be active (or exceed a threshold) in the next fiscal year: new-market / new-product emergence and export-potential scores per HS chapter and destination.
- Combine with intensive-margin value forecasts (hurdle-style: P(active) x E[value | active]).

## 2. Data required and mapping to EPB fields
- Unit of observation: (country_iso2, hs4 or hs6, fiscal_year t); label y = 1 if exports in t+1 > threshold (e.g. > US$ 10,000; alternatives 0 and > US$ 100,000 for robustness, mirroring exporter-definition robustness).
- Features from EPB: lagged values (t, t-1, t-2), years active, growth, HS-chapter total, country total, country's HS diversity, Bangladesh share in destination imports (needs external), RMG share.
- External (optional): partner GDP, distance, tariffs (see other plan files), RCA/relatedness (product-space proximity from Comtrade/OEC).

## 3. Preprocessing specific to this method
1. Annual (FY) panel from de-cumulated monthly data (use only complete FYs; FY2026-27 partial excluded).
2. Build the full candidate grid country x HS (include zeros: pairs never exported by Bangladesh to that destination) -- requires deciding the candidate universe (partners with any trade; HS lines active by anyone) [needed for negative class].
3. Missingness: keep missing features as NaN (BART-MIA/GBM handle missingness natively); do not impute with zeros where "not reported".
4. Class imbalance check; construct label thresholds; harmonise HS vintages at HS4 to limit concordance noise.

## 4. Method/model implementation steps
1. Baselines: persistence rule (active if active last year), logistic regression with L2.
2. Tree ensembles: random forest, XGBoost/LightGBM (native NaN), plus BART (Bayesian additive regression trees) as closest analogue to BART-MIA; implement missingness-in-attributes either through BART package with NA support or by adding missing-indicator columns.
3. Hyperparameters: RF 500 trees, max_depth tuned; LightGBM num_leaves {15,31,63}, lr 0.05, early stopping; BART 200 trees, 1000 posterior draws (R BART/dbarts).
4. Output calibrated probabilities (Platt/isotonic); export-potential score = predicted probability for pairs currently inactive.
5. Robustness: repeat with the 3 thresholds; compare feature importance (SHAP) across definitions.
6. Link to forecasting: use hurdle combination or feed P(active) as a feature into value models.

## 5. Validation design
- Time-based: train on labels for t<=T, test on T+1 (e.g. train FY12-FY21 pairs, validate FY22-23, test FY24-25); never random k-fold across years.
- Metrics: ROC-AUC, PR-AUC (class imbalance), F1 at tuned cutoff, Brier score, calibration curve; top-k precision for "new link" discovery.
- Check new-pair subset separately (inactive in t -> active in t+1) since persistence inflates accuracy.

## 6. Libraries/tools
- Python: scikit-learn, xgboost/lightgbm, shap, imbalanced-learn (optional), pymc-bart (BART option). R: BART, dbarts, bartMachine.

## 7. Risks and data limitations
- Paper uses rich firm financials; EPB has no firm or cost covariates, so signal is mainly history and structure.
- Negative-class construction is arbitrary without a destination-import universe.
- Zero vs unreported ambiguity; HS revisions create spurious "new" products.
- High base accuracy via persistence; meaningful evaluation is on transitions.

## 8. Effort estimate and deliverables
- 7 to 9 days: panel/candidate grid 2d; features 1-2d; models 2-3d; calibration/robustness 1d; write-up 1d.
- Deliverables: pair-level classification dataset, model scripts, ranked export-potential list by HS chapter x destination, metrics tables.

## 9. What to confirm in the full text
- Complete list of algorithms compared and how BART-MIA handles missing attributes.
- Feature set, definition of exporter, splitting and performance metrics beyond accuracy.
- Hyperparameters and class balance; how they define distance to export status.
- Details of robustness checks to alternative definitions.
- Scimago quartile.
