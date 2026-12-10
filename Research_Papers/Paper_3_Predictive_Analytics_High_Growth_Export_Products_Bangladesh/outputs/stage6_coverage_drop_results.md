# Stage 6: why the number of HS-8 codes drops at FY2017-18

Source: Kaggle notebook `notebook92e433c5f9`, cell nb10 (`code/kaggle/nb10_coverage_drop.py`), interactive session, 2026-12-10, after rebuilding the panel (the session had to be restarted; parser and panel cells re-run, model cells not). Fiscal year is shown by start year (2017 = FY2017-18). "Dropped" = positive exports in the previous fiscal year, none this year. Not yet run as a saved Kaggle version.

## 1. Dropped codes by year

| FY start | Codes present | Dropped | Dropped value, % of prior-year total | Share of dropped codes that return in a later year | Codes reappearing after an absence | Codes >= US$100k, prior year | Codes >= US$100k, this year |
|---|---|---|---|---|---|---|---|
| 2012 | 2013 | 518 | 3.164 | 0.67 | 0 | 806 | 889 |
| 2013 | 1962 | 605 | 0.336 | 0.78 | 131 | 889 | 860 |
| 2014 | 2052 | 550 | 0.146 | 0.71 | 255 | 860 | 936 |
| 2015 | 2092 | 566 | 0.228 | 0.73 | 271 | 936 | 979 |
| 2016 | 2268 | 522 | 0.169 | 0.65 | 383 | 979 | 1061 |
| 2017 | 1770 | 888 | 1.711 | 0.69 | 212 | 1061 | 866 |
| 2018 | 1906 | 375 | 0.057 | 0.71 | 376 | 866 | 906 |
| 2019 | 1773 | 527 | 0.600 | 0.71 | 273 | 906 | 915 |
| 2020 | 1845 | 412 | 0.176 | 0.70 | 372 | 915 | 981 |
| 2021 | 2021 | 357 | 0.068 | 0.66 | 404 | 981 | 1087 |
| 2022 | 2210 | 440 | 0.273 | 0.55 | 424 | 1087 | 1077 |
| 2023 | 2386 | 462 | 0.069 | 0.45 | 464 | 1077 | 1086 |
| 2024 | 2420 | 502 | 0.098 | 0.29 | 373 | 1086 | 1130 |
| 2025 | 2399 | 568 | 0.180 | 0.00 | 406 | 1130 | 1120 |

"Return later" falls toward zero in recent years only because fewer later years remain to observe.

## 2. The FY2017-18 step

- 888 codes with exports in FY2016-17 have none in FY2017-18, against 375 to 605 in a normal year. Together they were US$592.83m, 1.7% of the US$34.66bn total.
- Their FY2016-17 values (percentiles 10, 50, 90, 99): US$399, US$14,732, US$439,861, US$1,298,724. 180 of them were at or above US$100,000. The count of codes at or above US$100,000 falls from 1,061 to 866 (-18%), the only fall of that size in the series.
- Only 44% of the 888 were already present in FY2015-16, so more than half had appeared in FY2016-17 only.
- 69% return in a later year (25% already in FY2018-19).
- Chapters with the most dropped codes: 84 (191), 85 (98), 90 (52), 73 (41), 39 (29), 87 (29), 29 (26), 82 (25): machinery, electrical equipment, instruments, iron or steel articles, plastics, vehicles. This fits an HS 2017 revision that restructured subheadings in these chapters, but that is an inference from the chapter pattern. I have not checked the raw sheets or the HS 2017 correlation tables.

## 3. Is there a minimum-value cutoff in the newer files? No

Smallest listed values (US$): the minimum is 0 to 5 in every year, the 1st percentile is 5 to 35, and the number of rows below US$1,000 stays between 155 and 351 per year (2017: 167). A cutoff would move the minimum and the 1st percentile sharply; neither moves. The median listed value rises from US$75,764 (FY2016-17) to US$92,971 (FY2017-18), which is what you expect when small codes go missing, not a sign of a cutoff.

## 4. Reading

- The drop is not a file cutoff and not new codes replacing old ones (only 178 births and 276 deaths in 2017 under the earlier birth/death definition, with 5% of births matching a death at 6 digits). It looks like HS-8 lines that exist in FY2016-17 and vanish for a year, then come back for most of them. The data cannot separate a real zero-trade year from a regrouped or unlisted line.
- Value effect is small in total (1.7%), but the effect on the modelling sample is not: 195 fewer large codes in one year.
- Effect on labels: a code absent in FY2017-18 cannot meet "never below base", so it is labelled negative for origins 2015 and 2016 (their horizon includes FY2017-18), and it is not eligible at origin 2018 (needs a positive previous year). Some negatives for origins 2015 and 2016 are therefore gaps and not true non-growth, and some true growers at origin 2018 are missing.

## 5. Decision and next steps

- Keep the panel as built, and report the FY2017-18 step as a data limitation with this table.
- Add to the label sensitivity run: (a) drop origins 2015 and 2016 (labels touch FY2017-18), (b) treat a one-year gap between two positive years as missing and fill by interpolation, (c) require a code to be present in all years of the window, both for features and labels, and compare PR-AUC lifts.
- Inspect a sample of the 180 large dropped codes in the raw FY2016-17 and FY2017-18 workbooks (code, description, country rows) to see whether they moved to other HS-8 codes; if so build a partial concordance for chapters 84, 85 and 90.
- Confirm HS 2017 changes against the official correlation table (WCO or the national tariff).
