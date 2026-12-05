# Implementation plan: Sellami et al. (2024) - Graph neural networks to predict international trade flows

**Access basis: ABSTRACT-ONLY** (publisher full text 403). Known: bilateral trade as edge-weight prediction, GCN and GAT vs random forest, UN Comtrade >5,000 product groups, data-drift analysis. Unknown [FT]: node/edge features, graph construction per product, years, train/test split, loss, hyperparameters, metrics, drift method.

## 1. Goal
Build a Bangladesh-centred graph model that predicts export flow values (edge weights) to partner countries/products, including links currently zero (new-market discovery), and compare with tabular and time-series models on the same EPB holdout.

## 2. Data required and mapping
- Edges: Bangladesh -> country, per HS2/HS4 and year (EPB US$). A Bangladesh-only star graph is trivial; a meaningful graph needs the global network: Comtrade/BACI exporter-importer-HS flows (external).
- Alternative inside EPB: bipartite country-HS graph (edges = export value), with country-country (similar basket) and HS-HS (co-export) projections.
- Node features (external): partner GDP, population, distance, tariffs/FTA status, LDC preference; HS node features: section, world demand, Bangladesh RCA.
- Time: annual FY (EPB cumulative to FY) with monthly aggregated to FY.

## 3. Preprocessing specific to this method
1. Choose HS level (HS2/HS4) to control graph size; log1p edge weights.
2. Build adjacency per year (snapshot) with train-only edges; negative sampling for zero edges (new-market discovery).
3. Node feature standardisation; categorical embeddings for country/HS section.
4. Temporal split by year; build the graph from years <= t, predict edges at t+1.
5. Convert to PyTorch Geometric Data objects (edge_index, edge_attr, x).

## 4. Method steps
1. Baselines: persistence (last value), gravity regression (log-linear PPML), random forest/LightGBM on tabular edge features, seasonal/ARIMA on aggregates.
2. GCN encoder (2 layers) producing node embeddings; edge regressor head (MLP on [h_u, h_v, edge features]) predicting log value.
3. GAT variant (multi-head attention, 2-4 heads); compare to GCN.
4. Temporal extension (our novelty): add lagged edge weights or GRU over snapshots (e.g., GCN-GRU) [outside paper].
5. Hyperparameters: hidden dim (32-128), layers, heads, dropout, lr, weight decay, negative sampling ratio, loss (MSE on log values / Huber).
6. Drift analysis: compare error across periods (pre-/post-COVID, pre-/post-2024) and distribution shift tests on features/targets [FT: paper's drift method].
7. Output: predicted flow matrix; market-opportunity ranking (predicted minus current exports).

## 5. Training/validation design
- Train on years up to T-2, validate T-1, test latest FY; second protocol training across COVID break to test drift.
- Metrics: RMSE/MAE on log values, WAPE on US$, Spearman rank correlation, precision@k for top new-market candidates; compare with RF/gravity.

## 6. Libraries
torch, torch_geometric (or DGL), pandas, numpy, scikit-learn, lightgbm, networkx, statsmodels (gravity PPML), scipy.stats (drift tests), optuna.

## 7. Risks and limitations
- EPB-only data yields a thin graph (Bangladesh exports only); full method needs global flows.
- Annual resolution leaves ~15 snapshots; overfitting risk.
- Exact replication impossible without paper details; mark as "GNN edge-regression inspired by".
- Heavy zero-inflation; negative sampling choices affect metrics.

## 8. Effort and deliverables
- ~12-15 days: graph data and external features (4), baselines (2), GCN/GAT (4), drift study and ranking (3), buffer (2).
- Deliverables: graph dataset builder, GNN training code, baseline comparison table, drift analysis, market-opportunity list.

## 9. Confirm in the full text
- Graph definition (nodes, edges, per-product or aggregated), features and targets.
- Years, size, split, loss, hyperparameters, metric values.
- How data drift was measured and handled.
- Whether temporal information was used at all.
