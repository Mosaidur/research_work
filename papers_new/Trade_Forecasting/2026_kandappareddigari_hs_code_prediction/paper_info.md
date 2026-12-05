# Operationalization of Machine Learning with Serverless Architecture: An Industrial Implementation for Harmonized System Code Prediction

- **Authors:** Sai Vineeth Kandappareddigari, Santhoshkumar Jagadish, Gauri Verma, Ilhuicamina Contreras, Christopher Dignam, Anmol Srivastava, Benjamin Demers
- **Year:** 2026
- **Venue:** arXiv preprint (cs.LG); 13 pages; ICAD '26 noted in comments
- **Publisher:** arXiv
- **DOI:** arXiv-issued 10.48550/arXiv.2602.17102
- **Link:** [arXiv 2602.17102](https://arxiv.org/abs/2602.17102)
- **Peer-reviewed:** No (preprint at time of reading).
- **Relevance:** Topic 1 and Topic 5 (HS code prediction; MLOps for trade-classification systems).
- **Access level:** Abstract only. The title was duplicated on the arXiv page; the title above uses the full text as displayed.
- **Method:** Custom text embedding encoder; several deep architectures including Text-CNN; serverless MLOps with A/B testing.
- **Data:** "Ground truth" product descriptions; source, size and period not shown.
- **Results:** Text-CNN reports "98 percent accuracy" on ground truth data.
- **Limitations (stated):** Transformers may match accuracy at higher long-term cost; LLM variants left as future work.
- **Research gap contribution:** HS classification from text, not HS-8 export value forecasting.

## Full-text notes (round 14)
- **Version read:** arXiv HTML v1; full text read.
- **Methods:** DNN, LSTM and Text-CNN with custom embeddings; Bayesian hyperparameter search; stratified up-sampling for rare classes; 95/5 split; cross-validation per code.
- **Data:** internal shipment records with prior HS assignments (EU and US); not public; about 815,000 rows; 24 HS labels.
- **Results:** test accuracy DNN 89% (base) and 95% (up-sampled); LSTM 92% and 97%; Text-CNN 98%. The paper is internally inconsistent on the DNN figures in one section.
- **Limitations (authors):** countries assign HS codes differently; HS descriptions change; some codes are rare; the 5% test split is small; new products need manual assignment.
- **Use for us:** a text-to-HS classifier, not a forecasting model; relevant only to the classification step.
