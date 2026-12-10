# 13 Data Documentation and Provenance

**Use when:** describing a dataset in the paper, writing a data appendix, or deciding whether a source can be trusted.

## Provenance statement (answer all of these)

1. Who publishes the data, under what mandate, and from which underlying records (customs declarations, bank settlement records, surveys)?
2. How and when were the files obtained (URL, access date, who downloaded)?
3. What is the unit (currency, value basis such as FOB), classification (HS edition) and time basis (fiscal year, cumulative release)?
4. What is the coverage (countries, products, period) and what is known to be missing?
5. Is the data revised after release? Which vintage is used?
6. How was authenticity checked?

## Authenticity and quality checks (do and report)

- Reconciliation: sum of 8-digit values within each 6-digit code equals the 6-digit value, and so on up to the chapter and the grand total, within rounding.
- Cross-source check: compare annual totals with an independent published figure (national accounts, central bank, UN Comtrade mirror data) and report the gap.
- Internal consistency: cumulative releases are non-decreasing within a fiscal year; no negative values without explanation.
- Duplicates: the same period in more than one file; keep the latest vintage and log the rule.
- Anomalies: sudden zeros, order-of-magnitude jumps, unit changes, HS reclassification breaks; flag, do not silently fix.
- File integrity: hash (SHA-256) of every raw file recorded in a manifest.

## Documents to keep

| File | Content |
|---|---|
| data_manifest.csv | File name, size, hash, period, source URL, access date |
| data_dictionary.md | Every column, type, unit, allowed values |
| cleaning_log.md | Each rule, rationale, rows affected |
| limitations.md | What the data cannot support |

## Wording

Describe official statistics as "official administrative statistics compiled by [agency]" and report what you verified. If a claim about how the data were compiled is taken from an agency note or secondary source, cite it; if it has not been verified, say so.
