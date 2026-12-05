# Unsupervised Learning via Network-Aware Embeddings

- **Authors:** Anne Sophie Riis Damstrup, Sofie Tosti Madsen, Michele Coscia
- **Year:** 2023
- **Venue:** arXiv preprint
- **Publisher:** arXiv
- **DOI:** arXiv-issued 10.48550/arXiv.2309.10408
- **Link:** [arXiv 2309.10408](https://arxiv.org/abs/2309.10408)
- **Peer-reviewed:** No (preprint).
- **Relevance:** Topic 2 (clustering product or attribute groups). Generic, not trade-specific.
- **Access level:** Abstract page read.
- **Abstract summary:** Builds network-aware embeddings to cluster numeric attributes rather than nodes; reports benefits in marketing, economics and political science.
- **Limitations:** Qualitative claims only in abstract.
- **Research gap contribution:** Possible clustering method for HS-8 products; weak evidence so far.

## Full-text notes (round 13)
- **Version read:** arXiv HTML v1, full text.
- **Method:** clusters node attributes using a generalised Euclidean distance based on effective resistance; pipeline: graph autoencoder for denoising, t-SNE, DBSCAN.
- **Data:** synthetic stochastic block models; a trade-atlas network (160 countries, 699 products, SITC 1993-2013); LittleSis and Tivoli networks.
- **Results:** AMI on synthetic data 0.514 vs 0.155 for the baseline (sigma sweep); best on Tivoli; the autoencoder works poorly on the trade network.
- **Limitations (authors):** embeddings alone are not very useful; Laplacian solvers are not the best option below about 10,000 nodes; product clusters need expert validation.

## Full-text notes (round 16, from the PDF; arXiv 2309.10408v1)
- **Method:** generalised Euclidean distance via the pseudoinverse Laplacian (effective resistance); pipeline: graph autoencoder (GraphSAGE), then t-SNE with the generalised metric, then DBSCAN; baselines Euclidean, t-SNE, node2vec and the autoencoder alone.
- **Data:** synthetic stochastic block models; a Trade Atlas network (160 countries, 699 SITC products, 1993-2013); Little Sis donor network; Tivoli rides.
- **Results:** on synthetic data average AMI 0.514 for the proposed pipeline vs 0.442 for the autoencoder alone (sigma sweep); runtime scales about |V|^1.31.
- **Limitations (stated):** the embeddings alone are not very useful; the autoencoder is erratic on Little Sis; Laplacian solvers are advised only above 10,000 nodes; product clusters need expert validation.
