# 12 Figures, Tables and Visuals

**Use when:** planning, producing or checking exhibits.

## Planning

List the exhibits before drafting: one per research question, plus data description, method overview, robustness. Typical Q1 paper: 5 to 8 figures, 4 to 8 tables, rest in the appendix.

| Exhibit | Purpose |
|---|---|
| Data coverage figure | Years, partial releases, number of products by HS level |
| Concentration figure | Share of top chapters over time |
| Pipeline diagram | Raw files to training table to models to evaluation |
| Label illustration | How growth, consistency and minimum base classify products |
| Main results table | Models by metric with intervals |
| Per-origin plot | Metric over forecast origins |
| Ranking figure | Top products or chapters with stability across thresholds |
| SHAP plot | Drivers of the ranking |
| Robustness table | Threshold, window and aggregation grid |

## Figure rules

- Each figure answers one question and has a title that states the finding or the content.
- Labelled axes with units; consistent order and colour for models across figures.
- Colour-blind-safe palette; also readable in greyscale.
- Vector output (PDF or SVG) for line art; at least 300 dpi for raster.
- Font size in the final figure no smaller than 7 to 8 pt.
- Show uncertainty (intervals, per-origin points). No 3D charts, no dual axes unless unavoidable.

## Table rules

- Few horizontal rules, no vertical rules. Align decimals. State units and the sample in the note.
- Bold the best value per column only if the difference is meaningful, and say so in the note.
- Define every abbreviation in the note so the table stands alone.

## Captions

First sentence names what is shown; following sentences give the sample, units and how to read it. Refer to every exhibit in the text before it appears.

## Check

Can a reader understand each exhibit without the text? Are the numbers identical to those in the text and abstract?
