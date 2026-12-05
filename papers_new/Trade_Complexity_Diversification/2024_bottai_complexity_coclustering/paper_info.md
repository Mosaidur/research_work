# Reinterpreting Economic Complexity: A co-clustering approach

- **Authors:** Carlo Bottai, Jacopo Di Iorio, Martina Iori
- **Year:** 2024
- **Venue:** arXiv preprint
- **Publisher:** arXiv
- **DOI:** arXiv-issued 10.48550/arXiv.2406.16199
- **Link:** [arXiv 2406.16199](https://arxiv.org/abs/2406.16199)
- **Peer-reviewed:** No (preprint).
- **Relevance:** Topic 2 and 4 (clustering countries and products at once; relates to the Economic Complexity Index).
- **Access level:** Abstract page read.
- **Abstract summary:** Shows that the Economic and Product Complexity Indices identify two co-clusters of countries and products at the same time, linking spectral clustering with the Method of Reflections.
- **Research gap contribution:** Co-clustering for the HS-8 basket; theoretical rather than empirical.

## Full-text notes (round 13)
- **Version read:** arXiv HTML v1; main text and methods verbatim; supplementary information from a summary.
- **Method:** ECI and PCI recast as spectral co-clustering (SVD of a normalised country-product matrix); soft variant with a two-component Gaussian mixture fitted by EM.
- **Data:** UN COMTRADE cleaned by The Growth Lab; SITC Rev. 2, 4-digit goods; 763 goods, 134 countries, 1962-2021; main figures use 1990.
- **Results:** no fit metric; ECI-PCI correlation 0.59 in 1990; added products have co-cluster probability above 0.98.
- **Limitations (authors):** not established whether ECI and PCI measure capabilities; the latent factor does not explain all variance; SITC issues for new goods; data and code available on request.

## Full-text notes (round 16, from the PDF; arXiv 2406.16199v1)
- **Method:** ECI-PCI equals spectral co-clustering (SVD of a normalised country-product matrix); a Gaussian mixture on the rescaled singular vectors gives co-cluster probabilities; simulations on Guinea, Japan and Brazil.
- **Data:** UN COMTRADE cleaned by the Growth Lab, SITC Rev. 2 4-digit, 763 goods, 134 countries, 1962-2021; main illustration 1990.
- **Results:** ECI-PCI correlation 0.59 (1990); cost O(mn^2) vs O(m^3) for the ECI; Guinea's ECI overtakes all others after 44 of 106 greedy iterations.
- **Limitations (stated):** whether ECI and PCI measure capabilities is beyond scope; data and code available on request.
