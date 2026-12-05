# Research plan: adapting Albora et al. (2023, Scientific Reports) to the EPB dataset

1. Data collection: EPB HS-level exports by year (2010-2026); world export totals by product (Comtrade/BACI) for RCA denominators.
2. Preprocessing: harmonise HS versions to a common revision; compute Bangladesh RCA by HS4/HS6; define activation (RCA >= 1 or value threshold) and a 3-5 year forward target.
3. Features: product relatedness (proximity/density), past export values, autocorrelation features, destination count and concentration.
4. Baselines: autocorrelation and density-based predictors.
5. Models: Random Forest, XGBoost/LightGBM classifiers (and regressors for value).
6. Evaluation: temporal splits (train on early windows, test on later windows); AUC-PR, precision@k, calibration; compare to baselines.
7. Application: rank candidate new products for Bangladesh; map to likely destination countries from EPB country data.
8. Link to forecasting: feed activation probabilities into value forecasts as features.
9. Write-up and policy discussion.
