# Implementation plan: Kim et al. (2025), Comprehensive Survey of Deep Learning for Time Series Forecasting

**Basis: ABSTRACT (arXiv) ONLY.** Known: architecture families (MLP, CNN, RNN, GNN, Transformer, Mamba, diffusion, foundation models, hybrids), note that simple linear layers sometimes beat Transformers, open challenges (channel dependency, distribution shift, causality, feature extraction). Named models, benchmarks and recommendations unseen; flagged [FULL-TEXT].

## 1. Goal of using this item in our study
- Use as an architecture checklist to define the DL model set, and to justify including simple linear and MLP baselines.
- Use the distribution-shift and channel-dependency framing to design experiments on structural breaks and cross-country/HS dependence.
- Cite in related work for the state of DL forecasting.

## 2. Data required & mapping to EPB fields
- Monthly de-cumulated USD export panel; channels = countries (top-N) or HS2 chapters for channel-dependency tests; static ids for global models.
- Shift analysis uses fiscal-year segments (pre-COVID, COVID FY2019-20/2020-21, post-COVID, post-2024).
- Optional covariates: BDT/USD, partner GDP.

## 3. Preprocessing specific to the method
- Instance normalisation of log1p series to address level shift, as the survey's shift theme suggests [FULL-TEXT to confirm techniques].
- Channel-independent versus channel-mixing input layouts built from the same wide matrix.
- Sequence windows 24-36 months context; training windows limited by about 190 months.
- Segment labels for regime analysis.

## 4. Implementation steps
1. Read the survey [FULL-TEXT]; compile a table: family, example models, strengths, data requirement, reported caveats.
2. Select one representative per feasible family: linear (DLinear-type), MLP (N-BEATS/N-HiTS-type), RNN (LSTM/DeepAR), CNN (TCN), Transformer (PatchTST-type); GNN and Mamba optional; foundation model zero-shot (e.g. Chronos/TimesFM style) as an optional check after confirming availability.
3. Implement with a shared loader and rolling-origin runner.
4. Compare channel-independent vs channel-mixing variants.
5. Evaluate under shift: train pre-2020, test post-2020 and vice versa; with and without instance normalisation.
6. Add classical and GBM baselines; compare by level.
7. Summarise which families are justified on short economic panels; fit into the discussion of open challenges.

## 5. Validation design
- Rolling-origin with last 2-3 FYs held out; horizons 1, 3, 6, 12 months; 5 seeds.
- Metrics: MASE, RMSE (log), WAPE; shift-specific error in COVID window; per-country and per-HS-chapter results; sparse-series bucket.
- DM test against seasonal naive; report training time and parameter counts.

## 6. Libraries/tools
PyTorch; NeuralForecast, Darts, or Time-Series-Library; pretrained foundation models via Hugging Face (verify licences); statsforecast; lightgbm; Optuna.

## 7. Risks & data limitations
- Small data; heavy architectures overfit; linear baselines may win (consistent with the abstract's remark).
- Survey benchmarks are generic, not trade (per paper_info).
- Structural breaks and sparse series; foundation models pretrained on other domains may not transfer.
- Large model grid inflates compute and multiple-testing risk.

## 8. Effort estimate & deliverables
- Reading and table: 1.5 days. Loader/runner: 2 days. Model implementations and tuning: 5-6 days. Shift and channel experiments: 2.5 days. Write-up: 1 day. Total about 12-13 days.
- Deliverables: architecture checklist, configs, results tables, shift-analysis figure, related-work text.

## 9. What to confirm in the full text
- The detailed taxonomy and named models per family.
- Discussion of linear-vs-Transformer evidence and benchmarks used.
- Recommendations on distribution shift and channel dependency methods.
- Foundation-model section applicability to small economic series.
- Final published version vs arXiv; journal quartile.
