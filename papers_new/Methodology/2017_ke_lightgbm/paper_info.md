# LightGBM: A Highly Efficient Gradient Boosting Decision Tree

- **Authors:** Guolin Ke, Qi Meng, Thomas Finley, Taifeng Wang, Wei Chen, Weidong Ma, Qiwei Ye, Tie-Yan Liu
- **Year:** 2017
- **Venue:** Advances in Neural Information Processing Systems 30 (NIPS 2017, now NeurIPS)
- **Publisher:** NeurIPS (Curran Associates)
- **DOI:** Not shown in the sources consulted.
- **Link:** [NeurIPS 2017 PDF](https://proceedings.neurips.cc/paper/2017/file/6449f44a102fde848669bdd9eb6b76fa-Paper.pdf)
- **Peer-reviewed:** Yes (conference).
- **Relevance:** Topic 1 and Topic 3 (LightGBM named in your methods).
- **Access level:** Abstract / reviews read via search summary. Methodology not read in full.
- **Abstract summary:** Proposes Gradient-based One-Side Sampling (GOSS) and Exclusive Feature Bundling (EFB) to speed up GBDT training, reported as up to about 20x faster with almost the same accuracy.
- **Limitations (from reviewer comments in search summary):** EFB lacks a formal guarantee; generalisation analysis is missing.
- **Research gap contribution:** Algorithm reference; no trade data.

## Full-text attempt (round 15)
- **Result:** NeurIPS PDF returned binary; only the abstract (GOSS and EFB, speed-up "up to over 20 times") was readable.


## Full-text notes (round 16, from the PDF; supersedes the abstract-only note)
- **Method:** histogram-based, leaf-wise GBDT; GOSS keeps the largest-gradient instances and reweights a sample of the rest; EFB bundles mutually exclusive sparse features by greedy graph colouring.
- **Data:** Allstate (12M x 4,228), Flight Delay (10M x 700), LETOR (2M x 136), KDD10 (19M x 29M), KDD12 (119M x 54M); 16 threads.
- **Results:** per-iteration speedup vs the LightGBM baseline: 21x (Allstate), 6x (Flight Delay), 1.6x (LETOR), 14x (KDD10), 13x (KDD12). Accuracy nearly unchanged (Allstate AUC 0.6093 vs XGBoost-hist 0.6089). XGBoost-hist ran out of memory on the KDD sets.
- **Limitations (stated):** GOSS still computes gradients on the full data, so the speedup is not linear in the sample rate; the authors leave optimal sampling parameters and EFB for many features as future work.
