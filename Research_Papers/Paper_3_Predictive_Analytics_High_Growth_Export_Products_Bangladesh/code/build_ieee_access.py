# Builds the IEEE Access-style manuscript (docx + html for PDF) from manuscript/Paper3_manuscript.md:
# references renumbered in order of first citation, IEEE reference style, Roman-numeral sections, two-column body.
import os, re, html
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
M = os.path.join(base, "manuscript")
lines = open(os.path.join(M, "Paper3_manuscript.md"), encoding="utf-8").read().splitlines()
# ---- split off title, abstract, body
title = lines[0][2:]
ia = lines.index("## Abstract"); ik = [i for i, l in enumerate(lines) if l.startswith("Keywords:")][0]
abstract = " ".join(l for l in lines[ia + 1:ik] if l.strip())
index_terms = lines[ik].split(":", 1)[1].strip().rstrip(".")
ib = ik + 1
ir = lines.index("## References")
body = lines[ib:ir]
# ---- references (IEEE style), keyed by the old project numbers
REF = {
 27: 'M. A. Razzaque, M. R. I. Rabi, and B. K. Dey, "Fostering export diversification in Bangladesh: Issues and way forward," Asian Development Bank, Manila, Philippines, South Asia Working Paper WPS240339-2, 2024.',
 28: 'E. Ginting, M. A. Razzaque, and R. Hasan, "Export diversification in Bangladesh: Overcoming policy impediments," Asian Econ. Policy Rev., vol. 20, no. 1, pp. 57-75, 2025.',
 29: 'Delechat et al., "Economic diversification in developing countries: Lessons from country experiences with broad-based and industrial policies," Int. Monetary Fund, Washington, DC, USA, Departmental Paper DP/2024/006, 2024, doi: 10.5089/9798400240201.087.',
 1: 'C. A. Hidalgo, B. Klinger, A.-L. Barabasi, and R. Hausmann, "The product space conditions the development of nations," Science, vol. 317, no. 5837, pp. 482-487, 2007.',
 2: 'R. Hausmann, J. Hwang, and D. Rodrik, "What you export matters," J. Econ. Growth, vol. 12, no. 1, pp. 1-25, 2007.',
 3: 'O. Cadot, C. Carrere, and V. Strauss-Kahn, "Export diversification: What\'s behind the hump?," Rev. Econ. Statist., vol. 93, no. 2, pp. 590-605, 2011.',
 4: 'G. Albora, L. Pietronero, A. Tacchella, and A. Zaccaria, "Product progression: A machine learning approach to forecasting industrial upgrading," Sci. Rep., vol. 13, 2023, doi: 10.1038/s41598-023-28179-x.',
 5: 'M. Fessina, G. Albora, A. Tacchella, and A. Zaccaria, "Identifying key products to trigger new exports: An explainable machine learning approach," J. Phys. Complex., vol. 5, no. 2, Art. no. 025003, 2024.',
 7: 'N. X. Che, "Intelligent export diversification: An export recommendation system with machine learning," Int. Monetary Fund, Washington, DC, USA, Work. Paper WP/20/175, 2020.',
 8: 'G. Gnecco, F. Nutarelli, and M. Riccaboni, "A machine learning approach to economic complexity based on matrix completion," Sci. Rep., vol. 12, 2022.',
 11: 'T. Akhter et al., "Forecasting and unveiling the impeded factors of total export of Bangladesh using nonlinear autoregressive distributed lag and machine learning algorithms," Heliyon, vol. 10, no. 17, Art. no. e36274, 2024.',
 12: 'M. P. Ali, A. Z. Sadia, and M. Khanam, "ARIMA vs. ETS for RMG export forecasting of Bangladesh: A comparative study on model accuracy," Dhaka Univ. J. Sci., vol. 73, no. 2, pp. 101-105, 2025.',
 6: 'A. Tacchella, A. Zaccaria, M. Miccheli, and L. Pietronero, "Relatedness in the era of machine learning," 2021, arXiv:2103.06017.',
 9: 'F. Micocci and A. Rungi, "Predicting exporters with machine learning," World Trade Rev., vol. 22, no. 5, pp. 584-607, 2023, doi: 10.1017/S1474745623000265.',
 13: 'F. Eckert, R. J. Hyndman, and A. Panagiotelis, "Forecasting Swiss exports using Bayesian forecast reconciliation," Eur. J. Oper. Res., vol. 291, no. 2, pp. 693-710, 2021, doi: 10.1016/j.ejor.2020.09.046.',
 17: 'J. H. Friedman, "Greedy function approximation: A gradient boosting machine," Ann. Statist., vol. 29, no. 5, pp. 1189-1232, 2001.',
 18: 'T. Chen and C. Guestrin, "XGBoost: A scalable tree boosting system," in Proc. 22nd ACM SIGKDD Int. Conf. Knowl. Discovery Data Mining, 2016, pp. 785-794, doi: 10.1145/2939672.2939785.',
 19: 'G. Ke et al., "LightGBM: A highly efficient gradient boosting decision tree," in Proc. Adv. Neural Inf. Process. Syst. (NIPS), 2017.',
 16: 'L. Breiman, "Random forests," Mach. Learn., vol. 45, no. 1, pp. 5-32, 2001.',
 20: 'M. C. Medeiros et al., "Forecasting inflation in a data-rich environment: The benefits of machine learning methods," J. Bus. Econ. Statist., vol. 39, no. 1, pp. 98-119, 2021.',
 21: 'S. Mullainathan and J. Spiess, "Machine learning: An applied econometric approach," J. Econ. Perspect., vol. 31, no. 2, pp. 87-106, 2017.',
 23: 'C. Bergmeir and J. M. Benitez, "On the use of cross-validation for time series predictor evaluation," Inf. Sci., vol. 191, pp. 192-213, 2012.',
 32: '"Exports bring home record $55.56b in FY23," The Daily Star, Dhaka, Bangladesh. [Online]. Available: https://www.thedailystar.net/news/bangladesh/news/exports-bring-home-record-5556b-fy23-3360246 (accessed Dec. 10, 2026).',
 33: '"Initial revision finds $20b lesser earnings in two fiscals," The Financial Express, Dhaka, Bangladesh. [Online]. Available: https://thefinancialexpress.com.bd/trade/initial-revision-finds-20b-lesser-earnings-in-two-fiscalsv (accessed Dec. 10, 2026).',
 31: 'L. Prokhorenkova et al., "CatBoost: Unbiased boosting with categorical features," in Proc. Adv. Neural Inf. Process. Syst. (NeurIPS), 2018.',
}
order = []
def renum(m):
    nums = [int(x) for x in re.findall(r"\d+", m.group(0))]
    new = []
    for n in nums:
        if n not in order: order.append(n)
        new.append(order.index(n) + 1)
    return "[" + ", ".join(map(str, new)) + "]"
def cite(text): return re.sub(r"\[\d+(?:, \d+)*\]", renum, text)
body = [cite(l) for l in body]
abstract = cite(abstract)
refs = [f"[{i+1}] {REF[o]}" for i, o in enumerate(order)]
assert all(o in REF for o in order)
print("abstract words:", len(abstract.split()), "| citations in order:", order)
# ---- section numbering
ROM = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]
out = []; s = 0; sub = 0
for l in body:
    if l.startswith("## "):
        t = l[3:]
        if t in ("Data and code availability",):
            out.append(("h1u", t.upper()))
        else:
            m = re.match(r"\d+\.\s*(.*)", t); t = m.group(1) if m else t
            out.append(("h1", f"{ROM[s]}. {t.upper()}")); s += 1; sub = 0
    elif l.startswith("### "):
        t = re.sub(r"^\d+\.\d+\s*", "", l[4:]); out.append(("h2", f"{chr(65+sub)}. {t}")); sub += 1
    elif l.startswith("|"):
        out.append(("tr", l))
    elif l.strip(): out.append(("p", l))
# group table rows
blocks = []; i = 0
while i < len(out):
    if out[i][0] == "tr":
        rows = []
        while i < len(out) and out[i][0] == "tr":
            if not re.match(r"^\|[-| ]+\|$", out[i][1]): rows.append([c.strip() for c in out[i][1].strip("|").split("|")])
            i += 1
        blocks.append(("table", rows)); continue
    blocks.append(out[i]); i += 1
# fix text: remove ref note, add Figure 4 mention
blocks = [b for b in blocks if not (b[0] == "p" and b[1].startswith("Note: numbers in brackets"))]
blocks = [(k, v.replace("(ridge 0.98 in 2021)", "(ridge 0.98 in 2021; Figure 4)") if k == "p" else v) for k, v in blocks]
FIGS = [("Source: the EPB", "fig1_exports_by_year.png", "Fig. 1. Total exports by fiscal year (US$ bn), parsed from the EPB tables (FY2022-23 not yet checked against a published total)."),
        ("The best single configuration", "fig2_lift_by_model.png", "Fig. 2. Lift by model (rich feature set), mean over seven test origins; dashed line is the shuffled-label no-skill level."),
        ("Classical time-series models", "fig4_lift_by_origin.png", "Fig. 4. Lift by test origin for CatBoost and ridge."),
        ("Table 3. Two-year", "fig3_threshold_lift_auc.png", "Fig. 3. Lift and AUC by growth threshold, two-year horizon."),
        ("SHAP values for LightGBM", "fig5_shap_groups.png", "Fig. 5. Share of total mean absolute SHAP value by feature group (LightGBM).")]
final = []; pend = []
for k, v in blocks:
    final.append((k, v))
    txt = v if k == "p" else ""
    for a, f, c in FIGS:
        if k == "p" and txt.startswith(a): pend.append((f, c))
    # table caption anchored figures placed after the table following the caption
    if k == "table" and final[-2][0] == "p" and final[-2][1].startswith("Table 3. Two-year"):
        final.append(("fig", ("fig3_threshold_lift_auc.png", FIGS[3][2])))
    if k == "p" and (v.startswith("Source: the EPB") or v.startswith("The best single configuration") or v.startswith("Classical time-series models") or v.startswith("SHAP values for LightGBM")):
        for a, f, c in FIGS:
            if v.startswith(a): final.append(("fig", (f, c)))
open(os.path.join(M, "Paper3_manuscript_IEEE.md"), "w", encoding="utf-8").write(f"# {title}\n\nAbstract: {abstract}\n\nIndex Terms: {index_terms}\n\n" + "\n\n".join((v if k in ("p", "h1", "h2", "h1u") else "") for k, v in final if k in ("p", "h1", "h2", "h1u")) + "\n\nREFERENCES\n\n" + "\n".join(refs) + "\n")
# ---- docx
d = Document()
sec = d.sections[0]
for a in ("left_margin", "right_margin"): setattr(sec, a, Inches(0.75))
sec.top_margin = sec.bottom_margin = Inches(0.8)
st = d.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(10)
tp = d.add_paragraph(); tp.alignment = WD_ALIGN_PARAGRAPH.CENTER; r = tp.add_run(title); r.bold = True; r.font.size = Pt(18)
ap = d.add_paragraph("[Author names and affiliations to be added]"); ap.alignment = WD_ALIGN_PARAGRAPH.CENTER
p = d.add_paragraph(); p.paragraph_format.left_indent = Inches(0.3); p.paragraph_format.right_indent = Inches(0.3)
r1 = p.add_run("Abstract—"); r1.bold = True; r1.italic = True; r1.font.size = Pt(9); r2 = p.add_run(abstract); r2.bold = True; r2.font.size = Pt(9)
p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
p = d.add_paragraph(); p.paragraph_format.left_indent = Inches(0.3); p.paragraph_format.right_indent = Inches(0.3)
r1 = p.add_run("Index Terms—"); r1.bold = True; r1.italic = True; r1.font.size = Pt(9); r2 = p.add_run(index_terms[0].upper() + index_terms[1:] + "."); r2.bold = True; r2.font.size = Pt(9)
new = d.add_section(WD_SECTION.CONTINUOUS)
cols = OxmlElement("w:cols"); cols.set(qn("w:num"), "2"); cols.set(qn("w:space"), "360"); new._sectPr.append(cols)
def tbl(rows):
    t = d.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Table Grid"
    for r_, row in enumerate(rows):
        for c, v in enumerate(row):
            t.cell(r_, c).text = v
            for pp in t.cell(r_, c).paragraphs:
                pp.paragraph_format.space_after = Pt(0)
                for run in pp.runs: run.font.size = Pt(7.5); run.bold = (r_ == 0)
    d.add_paragraph()
for k, v in final:
    if k == "h1" or k == "h1u":
        q = d.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER; rr = q.add_run(v); rr.font.size = Pt(10); rr.bold = False; q.paragraph_format.space_before = Pt(8)
    elif k == "h2":
        q = d.add_paragraph(); rr = q.add_run(v); rr.italic = True; q.paragraph_format.space_before = Pt(4)
    elif k == "p":
        q = d.add_paragraph(v); q.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if v.startswith("Table ") and re.match(r"Table \d\.", v):
            q.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for rr in q.runs: rr.font.size = Pt(8.5); rr.bold = True
    elif k == "table": tbl(v)
    elif k == "fig":
        d.add_picture(os.path.join(base, "figures", v[0]), width=Inches(3.3)); d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        q = d.add_paragraph(v[1]); q.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for rr in q.runs: rr.font.size = Pt(8.5)
q = d.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER; q.add_run("REFERENCES").font.size = Pt(10)
for rf in refs:
    q = d.add_paragraph(rf); q.paragraph_format.left_indent = Inches(0.3); q.paragraph_format.first_line_indent = Inches(-0.3)
    for rr in q.runs: rr.font.size = Pt(8)
d.save(os.path.join(M, "Paper3_Final.docx"))
# ---- html for pdf
H = ['<html><head><meta charset="utf-8"><style>@page{margin:1.6cm}body{font-family:"Times New Roman",serif;font-size:9.5pt;line-height:1.25;text-align:justify}h1{font-size:17pt;text-align:center}.t{column-count:1}.b{column-count:2;column-gap:0.6cm}h2{font-size:10pt;font-weight:normal;text-align:center;margin:8px 0 3px}h3{font-size:9.5pt;font-style:italic;font-weight:normal;margin:6px 0 2px}table{border-collapse:collapse;font-size:7pt;width:100%;margin:3px 0}td,th{border:1px solid #888;padding:1px 3px}img{width:100%}.c{text-align:center;font-size:8pt}.ab{margin:0 0.8cm;font-weight:bold;font-size:8.5pt}.r{font-size:7.5pt;padding-left:0.6cm;text-indent:-0.6cm}</style></head><body>']
H.append(f'<div class="t"><h1>{html.escape(title)}</h1><p style="text-align:center">[Author names and affiliations to be added]</p><p class="ab"><i>Abstract&mdash;</i>{html.escape(abstract)}</p><p class="ab"><i>Index Terms&mdash;</i>{html.escape(index_terms[0].upper()+index_terms[1:])}.</p></div><div class="b">')
for k, v in final:
    if k in ("h1", "h1u"): H.append(f"<h2>{html.escape(v)}</h2>")
    elif k == "h2": H.append(f"<h3>{html.escape(v)}</h3>")
    elif k == "p":
        cap = bool(re.match(r"Table \d\.", v)); H.append(f'<p class="{"c" if cap else ""}">{"<b>" if cap else ""}{html.escape(v)}{"</b>" if cap else ""}</p>')
    elif k == "table": H.append("<table>" + "".join("<tr>" + "".join(f"<{'th' if r_==0 else 'td'}>{html.escape(c)}</{'th' if r_==0 else 'td'}>" for c in row) + "</tr>" for r_, row in enumerate(v)) + "</table>")
    elif k == "fig": H.append(f'<img src="../figures/{v[0]}"><p class="c">{html.escape(v[1])}</p>')
H.append("<h2>REFERENCES</h2>" + "".join(f'<p class="r">{html.escape(r)}</p>' for r in refs) + "</div></body></html>")
open(os.path.join(M, "Paper3_Final.html"), "w", encoding="utf-8").write("\n".join(H))
print("docx and html written")
