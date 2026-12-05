# Research plan: adapting Sellami et al. (2024, BDCC) to the EPB country-wise HS export dataset

1. Data collection: EPB exports by country and HS (2010-2026); UN Comtrade mirror flows for context; node features (GDP, population, distance, tariffs, FTA flags).
2. Preprocessing: harmonise HS versions; aggregate to HS4/HS6 subsets; log-transform; build yearly snapshots of the country-product graph.
3. Graph construction: nodes = countries and/or HS products; edge weights = export value; add self-loops for temporal lags.
4. Baselines: gravity-style PPML and random forest on tabular features.
5. GNN models: GCN and GAT for edge-weight regression; then temporal variants (add lagged edge features).
6. Evaluation: train on 2010-2022, validate 2023, test 2024-2025; metrics RMSE/MAE/MAPE; compare to PPML and RF.
7. Drift analysis: evaluate performance across COVID-19 and post-2022 periods.
8. Application: rank unexported HS-country pairs by predicted flow as market opportunities.
9. Report with ablations (features, graph type) and policy discussion.
