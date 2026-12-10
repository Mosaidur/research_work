# Converts manuscript/Paper3_manuscript.md into manuscript/Paper3_Final.docx (headings, paragraphs, tables, figures).
import utils.http_session
import utils.transport
import utils.session
import os, re
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
md = open(os.path.join(base, "manuscript", "Paper3_manuscript.md"), encoding="utf-8").read().splitlines()
FIG = {"Table 1": None}
figs = [("fig1_exports_by_year.png", "Figure 1. Total exports by fiscal year (US$ bn), parsed from the EPB tables.", "## 3. Data"),
        ("fig2_lift_by_model.png", "Figure 2. Lift by model (rich feature set), mean over seven test origins; dashed line is the shuffled-label no-skill level.", "Table 1. Lift"),
        ("fig3_threshold_lift_auc.png", "Figure 3. Lift and AUC by growth threshold, two-year horizon.", "Table 3. Two-year"),
        ("fig4_lift_by_origin.png", "Figure 4. Lift by test origin for CatBoost and ridge.", "### 5.4"),
        ("fig5_shap_groups.png", "Figure 5. Share of total mean absolute SHAP value by feature group (LightGBM).", "### 5.6")]
d = Document()
st = d.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(10.5)
def add_fig(f, cap):
    d.add_picture(os.path.join(base, "figures", f), width=Inches(5.2))
    d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = d.add_paragraph(cap); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.runs[0].italic = True
done = set()
i = 0
while i < len(md):
    ln = md[i]
    for f, cap, anchor in figs:
        if f not in done and ln.startswith(anchor):
            if anchor.startswith("###") or anchor.startswith("##"):
                pass
            else:
                pass
    if ln.startswith("# "):
        h = d.add_heading(ln[2:], 0)
    elif ln.startswith("## "):
        d.add_heading(ln[3:], 1)
    elif ln.startswith("### "):
        d.add_heading(ln[4:], 2)
    elif ln.startswith("|"):
        rows = []
        while i < len(md) and md[i].startswith("|"):
            if not re.match(r"^\|[-| ]+\|$", md[i]):
                rows.append([c.strip() for c in md[i].strip("|").split("|")])
            i += 1
        t = d.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Light Grid Accent 1"
        for r, row in enumerate(rows):
            for c, v in enumerate(row):
                t.cell(r, c).text = v
                for p in t.cell(r, c).paragraphs:
                    for run in p.runs:
                        run.font.size = Pt(8.5); run.bold = (r == 0)
        d.add_paragraph()
        continue
    elif ln.strip():
        d.add_paragraph(ln)
    # insert figures after the paragraph that follows their anchor heading/table caption
    for f, cap, anchor in figs:
        if f not in done and ln.startswith(anchor):
            pending = (f, cap)
            done.add(f)
            # place immediately after this line's following block
            j = i + 1
            while j < len(md) and (md[j].strip() == "" or md[j].startswith("|")):
                j += 1
            # emit lines up to j normally, then the figure
            i += 1
            while i < j:
                l2 = md[i]
                if l2.startswith("|"):
                    rows = []
                    while i < len(md) and md[i].startswith("|"):
                        if not re.match(r"^\|[-| ]+\|$", md[i]):
                            rows.append([c.strip() for c in md[i].strip("|").split("|")])
                        i += 1
                    t = d.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Light Grid Accent 1"
                    for r, row in enumerate(rows):
                        for c, v in enumerate(row):
                            t.cell(r, c).text = v
                            for p in t.cell(r, c).paragraphs:
                                for run in p.runs:
                                    run.font.size = Pt(8.5); run.bold = (r == 0)
                    d.add_paragraph()
                else:
                    if l2.strip(): d.add_paragraph(l2)
                    i += 1
            add_fig(*pending)
            i -= 1
            break
    i += 1
for f, cap, anchor in figs:
    if f not in done:
        add_fig(f, cap)
out = os.path.join(base, "manuscript", "Paper3_Final.docx")
d.save(out); print("saved", out)
