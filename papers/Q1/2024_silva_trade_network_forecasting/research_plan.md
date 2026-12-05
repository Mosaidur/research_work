# Research plan: adapting Silva et al. (2024, Physica A) to the EPB dataset

1. Data collection: EPB exports (country x HS) plus global bilateral trade (Comtrade/BACI) for network construction.
2. Preprocessing: yearly global trade networks at HS-section level; harmonise country names/codes.
3. Feature engineering: degree, strength, PageRank, eigenvector centrality of each partner; Bangladesh-partner link weights; product-level complexity.
4. Target: next-period Bangladesh export value by partner (and by partner x HS section).
5. Models: linear regression/ARIMAX baselines; Random Forest, XGBoost, LightGBM.
6. Evaluation: rolling-origin; RMSE/MAE/MAPE; compare with and without network features.
7. Interpretation: feature importance/SHAP for network features.
8. Report: whether trade-network position adds predictive value for Bangladesh exports.
