# Axiomatic Attribution for Deep Networks

- **Authors:** Mukund Sundararajan, Ankur Taly, Qiqi Yan
- **Year:** 2017
- **Venue:** Proceedings of the 34th International Conference on Machine Learning (ICML 2017), PMLR vol. 70, pp. 3319-3328
- **Publisher:** PMLR
- **DOI:** not shown (PMLR record: [proceedings.mlr.press/v70/sundararajan17a](https://proceedings.mlr.press/v70/sundararajan17a))
- **arXiv:** [1703.01365](https://arxiv.org/abs/1703.01365)
- **Peer-reviewed:** Yes (conference).
- **Relevance:** Topic 1 and 5 (Integrated Gradients as an attribution method for neural forecasting models such as LSTM or TFT).
- **Access level:** Metadata and abstract summary from search results; full text not read.
- **Abstract summary:** Proposes Sensitivity and Implementation Invariance as attribution axioms and designs Integrated Gradients; shows most earlier attribution methods violate them.
- **Research gap contribution:** Attribution for deep forecasting models; not applied to trade data here.

## Full-text notes (round 13)
- **Version read:** arXiv HTML v2, full text.
- **Method:** path integral of gradients from a baseline to the input, computed by a Riemann sum (20 to 300 steps for image models, 100 to 1000 for NMT; within 5% of the integral). Axioms: Sensitivity, Implementation Invariance, Completeness; uniqueness among path methods.
- **Data:** GoogLeNet on ImageNet, diabetic retinopathy network, question classification, LSTM NMT, molecular graph convolution (PCBA). No benchmark metrics.
- **Results:** qualitative. Appendix counterexamples show that DeepLIFT and LRP break Implementation Invariance.
- **Limitations (authors):** does not address interactions between input features; does not explain the network's logic.
- **Use for us:** candidate attribution method for neural forecasters; set the baseline (e.g., zero or mean HS-8 profile) explicitly.
