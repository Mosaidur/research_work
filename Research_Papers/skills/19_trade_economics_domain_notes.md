# 19 Trade Economics Domain Notes

**Use when:** working with product-level export data and the concepts used to interpret it.

## Classification

- The Harmonized System (HS) nests codes: chapter (2 digits), heading (4), subheading (6, internationally harmonised), national tariff line (8 in Bangladesh files). HS editions (1992, 1996, 2002, 2007, 2012, 2017, 2022) change codes; build a concordance before comparing years.
- Keep codes as text to preserve leading zeros.

## Core concepts

| Concept | Meaning | Use |
|---|---|---|
| Export value (FOB, US$) | Value of goods at the border, excluding freight and insurance | Main variable |
| CAGR | (V_end / V_start)^(1/n) - 1 | Trend growth, unstable for small bases |
| YoY growth | V_t / V_{t-1} - 1 | Volatile; use log differences for modelling |
| Revealed comparative advantage (Balassa) | Product's share in the country's exports divided by its share in world exports | Specialisation; requires world data |
| Concentration (HHI, Theil) | Dispersion of export shares | Diversification context |
| Extensive vs intensive margin | New products or markets vs more of existing | Decompose growth |
| Product space and relatedness | Products requiring similar capabilities co-export | Opportunity logic |
| Economic complexity | Diversity and ubiquity based product and country measures | Context for upgrading |
| Destination breadth | Number of markets per product | Resilience feature |

## Data issues to expect

- Reclassification across HS editions creating artificial entries and exits.
- Cumulative releases within a fiscal year; use the June-end (full-year) release for annual values and do not add cumulative releases together.
- Re-exports, valuation changes, exchange-rate effects (consider constant-dollar series as a robustness check).
- Small bases producing extreme growth; apply minimum base and consistency rules.
- Policy shocks (preference schemes, tariff changes, pandemics) acting as breaks.

## Interpretation caution

Product growth predicted from past patterns reflects continuation of observed trends, not a causal finding about why a product grows or whether it can scale. Pair the ranked list with qualitative screens (inputs, markets, capacity).
