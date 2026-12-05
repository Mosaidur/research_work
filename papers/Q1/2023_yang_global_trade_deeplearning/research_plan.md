# Research plan: adapting Yang et al. (2023, ESWA) to the EPB dataset

1. Obtain and read the full paper (institutional access) to confirm architectures and data; this plan assumes DL with export/import conditioning.
2. Data collection: EPB exports (country x HS) and NBR/BBS import data by HS for Bangladesh (raw materials), plus partner macro data.
3. Preprocessing: align import and export HS chapters (e.g., cotton/yarn/fabric imports vs 61/62 exports), monthly frequency, log transform, scaling.
4. Baselines: ARIMA/ETS and ARIMAX with import covariates.
5. DL models: multivariate LSTM/GRU with export and import channels; ensemble of several seeds/architectures.
6. Evaluation: rolling-origin; RMSE, MAE, MAPE; Diebold-Mariano against baselines.
7. Ablation: with vs without import features; with vs without partner macro features.
8. Report and discussion of backward-linkage predictability.
