# Research plan (adapting Anderer and Li 2022 to EPB)

1. Read full text to capture the alignment formula and N-BEATS/LightGBM configurations (abstract-only now).
2. Build the EPB hierarchy: total -> section -> chapter -> HS4 -> HS6 x country (monthly).
3. Quantify intermittency (zero share, ADI/CV2) by level to justify model choice.
4. Train N-BEATS (or N-HiTS) on upper levels and LightGBM on bottom level with lag/calendar features.
5. Apply top-down alignment; compare with bottom-up, MinT and independent forecasts.
6. Rolling-origin evaluation by level (MASE, RMSE, WRMSSE-style weighted metric by export value).
7. Ablate: LightGBM-only vs N-BEATS-only vs the hybrid.
8. Report sparsity-segment results (smooth, intermittent, lumpy).
