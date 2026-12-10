# Data Folder: Paper 3

```
data/
  raw_data/   230 files copied unchanged from C:\Resreach\data\raw (229 spreadsheets + 1 screenshot)
  dataset/    documentation and the four HS-level tables (2, 4, 6 and 8 digit)
```

## raw_data

An exact copy of `C:\Resreach\data\raw`: 131 `.xls`, 98 `.xlsx` and one `.jpg` (a screenshot that is not data and is excluded from processing). Total size about 421 MB. File names follow the pattern `FY_period(Bangla month label)_rNN_PP_Country_Wise_Export_Goods...`, where `r` is the release number on the EPB site and `PP` the part number. Do not edit, rename or re-save these files. Their SHA-256 hashes are recorded in the manifest created during processing.

## dataset

| File | Content |
|---|---|
| `DATASET_INFORMATION.md` | Source, how the statistics are produced, authenticity and quality assessment, limitations |
| `2digit_data.md` | Specification of the HS chapter-level table (plus output file name) |
| `4digit_data.md` | Specification of the HS heading-level table |
| `6digit_data.md` | Specification of the HS subheading-level table (main analysis level) |
| `8digit_data.md` | Specification of the tariff-line-level table (robustness level) |

The four level files are created now as specifications. During the processing step each one is paired with a data table (`hs2_annual.csv`, `hs4_annual.csv`, `hs6_annual.csv`, `hs8_annual.csv`) generated from `raw_data`. The tables are not generated yet, because the spreadsheets must first be parsed and checked (see `research_implementation_plan.md`, Phases 1 to 3).

## Rules

1. Raw files are read-only. Every table is regenerated from them by script.
2. HS codes are always stored as text.
3. Fiscal year `FY2017-18` is stored as the integer start year 2017 plus a label.
4. Values are in current US dollars as published.
