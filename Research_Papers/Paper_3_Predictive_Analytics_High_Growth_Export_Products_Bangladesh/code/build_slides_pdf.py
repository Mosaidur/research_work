# Short PDF version of the presentation (8 pages), HTML printed to PDF with Edge.
import os
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
F = "../figures/"
css = """@page{size:13.333in 7.5in;margin:0}*{box-sizing:border-box}body{margin:0;font-family:Calibri,Arial,sans-serif;color:#0B2A3C}
.s{width:13.333in;height:7.5in;padding:0.6in 0.7in;page-break-after:always;overflow:hidden;position:relative;background:#fff}
.d{background:#0B2A3C;color:#fff}h1{font-family:Cambria,serif;font-size:40pt;margin:0 0 0.25in}h2{font-family:Cambria,serif;font-size:30pt;margin:0 0 0.2in}
h3{font-size:17pt;color:#1C7C7D;margin:0 0 6px}.d h3{color:#F2A541}p,li{font-size:15pt;line-height:1.3;margin:4px 0}ul{margin:4px 0;padding-left:20px}
.row{display:flex;gap:0.3in}.c{background:#E6F0F1;border-radius:8px;padding:0.2in 0.25in;flex:1}.big{font-family:Cambria,serif;font-size:30pt;font-weight:bold;color:#1C7C7D}
.sm{font-size:12pt;color:#55707D}table{border-collapse:collapse;width:100%;font-size:14pt}th{background:#0B2A3C;color:#fff;padding:6px 10px}td{padding:5px 10px;border:1px solid #D5E3E5}
td.n,th.n{text-align:center}tr.h td{background:#E6F0F1;font-weight:bold}img{max-width:100%}.pn{position:absolute;right:0.5in;bottom:0.25in;font-size:11pt;color:#55707D}"""
S = []
S.append("""<div class="s d"><h1 style="margin-top:1.3in">Predicting High-Growth Export Products from Product-Level Trade Data</h1>
<p style="font-size:22pt;color:#F2A541">Evidence from Bangladesh, HS-8 level, FY2011-12 to FY2025-26</p><p style="font-size:17pt;color:#CADCE0">Models used and how accurate they are</p>
<p style="font-size:13pt;color:#CADCE0;position:absolute;bottom:0.5in">[Author names and affiliations] | Target journal: IEEE Access</p></div>""")
S.append("""<div class="s"><h2>Question and data</h2><div class="row"><div class="c"><h3>Question</h3><p>Given a product's export history up to year t, can a model rank HS-8 products by their chance of fast growth over the next two years?</p>
<h3 style="margin-top:12px">High-growth label</h3><p>At least 20% a year over 2 years, start value at least US$100k, never below the start value. 23.7% of eligible product-years qualify.</p></div>
<div class="c"><h3>Data</h3><div class="row" style="gap:0.15in"><div><span class="big">15</span><br><span class="sm">fiscal years</span></div><div><span class="big">5,347</span><br><span class="sm">HS-8 codes</span></div><div><span class="big">9,565</span><br><span class="sm">product-years</span></div><div><span class="big">52</span><br><span class="sm">features</span></div></div>
<ul><li>Source: EPB country-wise export tables (US$)</li><li>Features use only data up to the origin year; leakage test passes</li><li>FY2022-23 and FY2023-24 look like post-revision EPB values (limitation)</li></ul></div></div>
<h3 style="margin-top:0.3in">How we tested</h3><p>Expanding window, 7 test years (2017 to 2023): train on earlier years, pick settings on the latest earlier year, score the next unseen year. Chance level (shuffled labels): lift 1.026.</p><div class="pn">2</div></div>""")
S.append("""<div class="s"><h2>Models used</h2><div class="row"><div class="c"><h3>Simple rules (4)</h3><p>Last-year growth, 3-year growth, previous label, size rank</p></div><div class="c"><h3>Classical time series (4)</h3><p>Naive drift (2 versions), damped ETS, ARIMA(1,1,0)</p></div></div>
<div class="row" style="margin-top:0.2in"><div class="c"><h3>Linear and simple ML (6)</h3><p>Logit, ridge, lasso, decision tree, k-nearest neighbours, SVM</p></div><div class="c"><h3>Ensembles and neural net (7)</h3><p>Random forest, extra trees, gradient boosting, XGBoost, LightGBM, CatBoost, MLP</p></div></div>
<div class="row" style="margin-top:0.2in"><div class="c"><h3>Combinations (3)</h3><p>Rank average, stacking, ridge with chapter intercepts</p></div></div>
<p class="sm" style="margin-top:0.2in">Feature sets: base (30), rich (52), pruned (49); tree models averaged over 5 seeds.</p><div class="pn">3</div></div>""")
S.append(f"""<div class="s"><h2>Accuracy: lift by model</h2><div class="row"><div style="flex:1.6"><img src="{F}fig2_lift_by_model.png" style="max-height:5in"></div>
<div class="c" style="flex:1"><h3>Chance level</h3><p class="big">1.026</p><h3 style="margin-top:12px">Best models</h3><p class="big">about 1.16</p><p>a gain of +0.12 to +0.15</p><p>Rules and time series sit at chance (0.88 to 1.04). Lift = PR-AUC / share of positives.</p></div></div><div class="pn">4</div></div>""")
S.append("""<div class="s"><h2>Accuracy by model</h2><table><tr><th>Model</th><th class="n">Lift</th><th class="n">AUC</th><th class="n">Top-50 precision</th></tr>
<tr><td>Ridge logit</td><td class="n">1.159</td><td class="n">0.544</td><td class="n">32.3%</td></tr><tr><td>CatBoost</td><td class="n">1.155</td><td class="n">0.545</td><td class="n">32.3%</td></tr>
<tr><td>Logit (all features)</td><td class="n">1.149</td><td class="n">0.542</td><td class="n">32.6%</td></tr><tr><td>LightGBM</td><td class="n">1.144</td><td class="n">0.537</td><td class="n">32.6%</td></tr>
<tr><td>XGBoost</td><td class="n">1.142</td><td class="n">0.540</td><td class="n">32.9%</td></tr><tr><td>Random forest</td><td class="n">1.138</td><td class="n">0.547</td><td class="n">30.3%</td></tr>
<tr class="h"><td>Best single: CatBoost, pruned set</td><td class="n">1.169</td><td class="n">0.554</td><td class="n">33.7%</td></tr><tr><td>Damped ETS (best time series)</td><td class="n">1.042</td><td class="n">0.520</td><td class="n">19.2%</td></tr>
<tr><td>Last-year growth rule</td><td class="n">1.008</td><td class="n">0.480</td><td class="n">21.1%</td></tr><tr class="h"><td>Chance</td><td class="n">1.026</td><td class="n">0.500</td><td class="n">23.4%</td></tr></table>
<p class="sm">Rich feature set, base label, mean over 7 test years. Top-50 precision: share of each year's 50 highest-ranked products that became high-growth.</p><div class="pn">5</div></div>""")
S.append("""<div class="s"><h2>Accuracy in plain terms</h2><div class="row"><div class="c"><p class="big">67-75%</p><p>plain accuracy of the models (top 50 or top 20% called positive)</p><p class="sm">vs 76.6% by predicting that nothing grows</p></div>
<div class="c"><p class="big">0.51-0.52</p><p>balanced accuracy</p><p class="sm">0.50 is chance</p></div></div>
<div class="row" style="margin-top:0.25in"><div class="c"><p class="big">32-34%</p><p>of the 50 flagged products grow fast</p><p class="sm">vs 23.4% by chance</p></div><div class="c"><p class="big">7%</p><p>of all fast growers fall inside the top 50 each year</p><p class="sm">recall is low</p></div></div>
<p style="margin-top:0.25in"><b>Probabilities are not calibrated (negative Brier skill): use the scores to rank, not as chances.</b></p><div class="pn">6</div></div>""")
S.append(f"""<div class="s"><h2>Stricter labels and drivers</h2><div class="row"><div style="flex:1.3"><img src="{F}fig3_threshold_lift_auc.png"><p class="sm">Lift and AUC by growth threshold (2-year horizon). AUC rises from 0.54 to 0.66 (CatBoost 0.543 to 0.665); 50% labels have about 108 positives per year, so they are noisier.</p></div>
<div style="flex:1"><img src="{F}fig5_shap_groups.png"><p class="sm">Share of total SHAP value (LightGBM): market structure 30%, growth history 23%, size 21%, peers 12%, age 6.5%, macro year 4%.</p></div></div>
<h3 style="margin-top:0.2in">FY2025-26 ranked list</h3><p>Top picks are small garment and accessory lines that fell sharply last year (rebound pattern). Top-50 hit rate 1.31x the base rate (2 weak years of 7); overlap between years 0.22. Use as a short list for expert review.</p><div class="pn">7</div></div>""")
S.append("""<div class="s d"><h2 style="color:#fff">Limits and conclusion</h2><div class="row"><div style="flex:1"><h3>Limits</h3><ul><li>7 test years; yearly lift ranges 0.98 to 1.31</li><li>FY2022-23 and FY2023-24 appear to be post-revision EPB values</li><li>Annual product values only: no prices, tariffs, firms or demand</li><li>Numbers come from live notebook runs; a saved rerun is pending</li></ul></div>
<div style="flex:1.2"><h3>Conclusion</h3><ul><li>Models rank better than chance: lift about 1.16 vs 1.03, AUC about 0.55</li><li>Rules and time series do not beat chance</li><li>Boosted trees do not beat ridge logistic regression</li><li>Top-50 picks: 32-34% grow fast vs 23% by chance</li><li>Best use: screening short lists, not forecasting</li></ul></div></div><p style="color:#F2A541;margin-top:0.3in">Next: price, tariff and demand data, firm-level information, prospective test of published short lists.</p></div>""")
open(os.path.join(base, "presentation", "slides_short.html"), "w", encoding="utf-8").write(f"<html><head><meta charset='utf-8'><style>{css}</style></head><body>{''.join(S)}</body></html>")
print("html ok")
