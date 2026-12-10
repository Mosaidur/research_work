# Builds manuscript/Paper3_Final.html from the markdown (figures after the references section captions) for printing to PDF with a browser.
import os, re, html
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
md = open(os.path.join(base, "manuscript", "Paper3_manuscript.md"), encoding="utf-8").read().splitlines()
caps = {"fig1_exports_by_year.png": "Figure 1. Total exports by fiscal year (US$ bn), parsed from the EPB tables.",
        "fig2_lift_by_model.png": "Figure 2. Lift by model (rich feature set), mean over seven test origins; dashed line is the shuffled-label no-skill level.",
        "fig3_threshold_lift_auc.png": "Figure 3. Lift and AUC by growth threshold, two-year horizon.",
        "fig4_lift_by_origin.png": "Figure 4. Lift by test origin for CatBoost and ridge.",
        "fig5_shap_groups.png": "Figure 5. Share of total mean absolute SHAP value by feature group (LightGBM)."}
o = ['<html><head><meta charset="utf-8"><style>body{font-family:"Times New Roman",serif;font-size:10.5pt;margin:2cm;line-height:1.3}h1{font-size:17pt}h2{font-size:13pt}h3{font-size:11pt}table{border-collapse:collapse;font-size:8.5pt;margin:6px 0}td,th{border:1px solid #888;padding:2px 5px}img{width:14cm;display:block;margin:8px auto}.c{text-align:center;font-style:italic}</style></head><body>']
i = 0
while i < len(md):
    ln = md[i]
    if ln.startswith("# "): o.append(f"<h1>{html.escape(ln[2:])}</h1>")
    elif ln.startswith("## "): o.append(f"<h2>{html.escape(ln[3:])}</h2>")
    elif ln.startswith("### "): o.append(f"<h3>{html.escape(ln[4:])}</h3>")
    elif ln.startswith("|"):
        rows = []
        while i < len(md) and md[i].startswith("|"):
            if not re.match(r"^\|[-| ]+\|$", md[i]): rows.append([c.strip() for c in md[i].strip("|").split("|")])
            i += 1
        o.append("<table>" + "".join("<tr>" + "".join(f"<{'th' if r == 0 else 'td'}>{html.escape(c)}</{'th' if r == 0 else 'td'}>" for c in row) + "</tr>" for r, row in enumerate(rows)) + "</table>")
        continue
    elif ln.strip(): o.append(f"<p>{html.escape(ln)}</p>")
    i += 1
o.append("<h2>Figures</h2>")
for f, c in caps.items():
    o.append(f'<img src="../figures/{f}"><p class="c">{c}</p>')
o.append("</body></html>")
open(os.path.join(base, "manuscript", "Paper3_Final.html"), "w", encoding="utf-8").write("\n".join(o))
print("html written")
