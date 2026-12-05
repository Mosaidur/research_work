# Paper info

## Title
Harnessing Graph Neural Networks to Predict International Trade Flows

## Authors
Bassem Sellami, Chahinez Ounoughi, Tarmo Kalvet, Marek Tiits, Diego Rincon-Yanez

## Year
2024 (published 7 June 2024; vol. 8, issue 6, article 65)

## Journal/Venue
Big Data and Cognitive Computing (MDPI)

## Journal type & category
Q1 (claimed; verify on Scimago). Computer science / AI-oriented open-access journal, MDPI. Quartile not verified.

## Paper type
Research article (methodology/application)

## Link
[https://doi.org/10.3390/bdcc8060065](https://doi.org/10.3390/bdcc8060065)

## Access level
Abstract only (Crossref metadata and search snippet); publisher full text returned 403.

## Abstract (paraphrased)
The authors treat bilateral trade-value prediction as an edge-prediction task on a country graph, instead of the usual log-linear gravity regression. They train graph convolutional and graph attention networks on UN Comtrade data across more than 5,000 product groups and compare against traditional ML such as random forest. GNNs gave better predictions, and the paper also studies how data drift affects accuracy. They argue the output helps identify promising markets and products.

## Methodology
Trade network as a graph; GNN edge-weight prediction; comparison with tabular ML baselines; data-drift analysis.

## Models used
Graph Convolutional Network (GCN); Graph Attention Network (GAT); Random Forest (baseline).

## Dataset
UN Comtrade annual bilateral goods trade, more than 5,000 product groups (exact years and size Not accessed / not stated).

## Results
GNNs outperformed traditional ML baselines (specific error values Not accessed / not stated).

## Research gap
Relatively little work applies GNNs to product-level bilateral flows with drift awareness; no developing-country-specific application.

## Our possible contribution
- Build a Bangladesh-centred export graph (country-HS bipartite or country-country) and predict flows with GNNs.
- Compare GNN against time-series ML/DL on the same EPB holdout.
- Use GNN scores as a market-opportunity ranking for diversification.

## Novelty angles for our paper
- Combine temporal models with graph structure (temporal GNN) on EPB data.
- Use the EPB-specific, officially reported destination data rather than mirror Comtrade flows.
- Drift analysis around COVID-19 and LDC graduation.
- Predict the HS-country links Bangladesh does not yet export (new-market discovery).

## Future scope of the paper
Not stated in the abstract.

## How to apply it in our paper
- Use GCN/GAT as one model family in the benchmark.
- Build node features (GDP, distance, tariffs) from public sources.
- Reuse the drift-evaluation idea by splitting train/test across structural breaks.
