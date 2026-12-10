# Builds report/Paper3_Research_Breakdown.docx and .html (for PDF printing) from the markdown file.
import os, re, html
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
R = os.path.join(base, "report")
lines = open(os.path.join(R, "Paper3_Research_Breakdown.md"), encoding="utf-8").read().splitlines()
title = lines[0][2:]
blocks = []; i = 1
while i < len(lines):
    ln = lines[i]
    if not ln.strip(): i += 1; continue
    if ln.startswith("|"):
        rows = []
        while i < len(lines) and lines[i].startswith("|"):
            if not re.match(r"^\|[-| ]+\|$", lines[i]): rows.append([c.strip() for c in lines[i].strip("|").split("|")])
            i += 1
        blocks.append(("table", rows)); continue
    m = re.match(r"!\[(.*?)\]\((.*?)\)", ln)
    if m: blocks.append(("img", (m.group(1), m.group(2)))); i += 1; continue
    if ln.startswith("### "): blocks.append(("h3", ln[4:]))
    elif ln.startswith("## "): blocks.append(("h2", ln[3:]))
    elif ln.startswith("# "): blocks.append(("h1", ln[2:]))
    elif ln.startswith("- "): blocks.append(("li", ln[2:]))
    elif re.match(r"^\d+\. ", ln): blocks.append(("ol", ln))
    else: blocks.append(("p", ln))
    i += 1
def runs(par, text, size=None):
    for k, part in enumerate(re.split(r"(\*\*.*?\*\*|`.*?`)", text)):
        if not part: continue
        if part.startswith("**"): r = par.add_run(part[2:-2]); r.bold = True
        elif part.startswith("`"): r = par.add_run(part[1:-1]); r.font.name = "Courier New"; r.font.size = Pt((size or 11) - 1.5); continue
        else: r = par.add_run(part)
        if size: r.font.size = Pt(size)
d = Document()
sec = d.sections[0]; sec.left_margin = sec.right_margin = Inches(1); sec.top_margin = sec.bottom_margin = Inches(0.9)
st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11); st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing = 1.15
t = d.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.LEFT; r = t.add_run(title); r.bold = True; r.font.size = Pt(22); r.font.color.rgb = RGBColor(0x0B, 0x2A, 0x3C)
for kind, v in blocks:
    if kind == "h1":
        d.add_page_break() if v.startswith(("1.", "2.", "3.", "4.", "5.", "6.", "7.", "8.", "9.", "10.", "11.", "Appendix A")) and False else None
        h = d.add_heading(v, 1)
    elif kind == "h2": d.add_heading(v, 2)
    elif kind == "h3": d.add_heading(v, 3)
    elif kind == "p": p = d.add_paragraph(); runs(p, v); p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    elif kind == "li": p = d.add_paragraph(style="List Bullet"); runs(p, v)
    elif kind == "ol": p = d.add_paragraph(style="List Number"); runs(p, re.sub(r"^\d+\. ", "", v))
    elif kind == "table":
        rows = v; tb = d.add_table(rows=len(rows), cols=len(rows[0])); tb.style = "Light Grid Accent 1"
        for r_, row in enumerate(rows):
            for c, cell in enumerate(row):
                tb.cell(r_, c).text = ""
                par = tb.cell(r_, c).paragraphs[0]; par.paragraph_format.space_after = Pt(0); runs(par, cell, 9)
                if r_ == 0:
                    for rr in par.runs: rr.bold = True
        d.add_paragraph()
    elif kind == "img":
        cap, path = v; d.add_picture(os.path.normpath(os.path.join(R, path)), width=Inches(5.6)); d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        q = d.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER; rr = q.add_run(cap); rr.italic = True; rr.font.size = Pt(9.5)
d.save(os.path.join(R, "Paper3_Research_Breakdown.docx"))
# html
def inl(t): return re.sub(r"`(.*?)`", r"<code>\1</code>", re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", html.escape(t)))
H = ['<html><head><meta charset="utf-8"><style>@page{size:A4;margin:2.2cm 2.2cm}body{font-family:Calibri,Arial,sans-serif;font-size:12pt;line-height:1.45;color:#111}h1.t{font-size:22pt;color:#0B2A3C;margin:0 0 14px}h1{font-size:17pt;color:#0B2A3C;margin:22px 0 6px;break-after:avoid}h2{font-size:13.5pt;color:#1C7C7D;margin:14px 0 4px;break-after:avoid}h3{font-size:11.5pt;margin:10px 0 3px;break-after:avoid}p{margin:0 0 7px}li{margin:2px 0}table{border-collapse:collapse;width:100%;font-size:9.5pt;margin:6px 0 10px;break-inside:auto}tr{break-inside:avoid}th{background:#0B2A3C;color:#fff;padding:3px 5px;text-align:left}td{border:1px solid #c8d4d6;padding:3px 5px;vertical-align:top}img{display:block;margin:8px auto 2px;max-width:92%}.cap{text-align:center;font-style:italic;font-size:9.5pt;margin-bottom:10px}code{font-family:Consolas,monospace;font-size:9pt}</style></head><body>']
H.append(f'<h1 class="t">{html.escape(title)}</h1>')
inlist = None
for kind, v in blocks + [("end", "")]:
    if inlist and kind not in ("li", "ol"): H.append(f"</{inlist}>"); inlist = None
    if kind == "h1": H.append(f"<h1>{html.escape(v)}</h1>")
    elif kind == "h2": H.append(f"<h2>{html.escape(v)}</h2>")
    elif kind == "h3": H.append(f"<h3>{html.escape(v)}</h3>")
    elif kind == "p": H.append(f"<p>{inl(v)}</p>")
    elif kind in ("li", "ol"):
        tag = "ul" if kind == "li" else "ol"
        if inlist != tag:
            if inlist: H.append(f"</{inlist}>")
            H.append(f"<{tag}>"); inlist = tag
        item = v if kind == 'li' else re.sub(r'^[0-9]+[.] ', '', v)
        H.append(f"<li>{inl(item)}</li>")
    elif kind == "table":
        H.append("<table>" + "".join("<tr>" + "".join(f"<{'th' if r_==0 else 'td'}>{inl(c)}</{'th' if r_==0 else 'td'}>" for c in row) + "</tr>" for r_, row in enumerate(v)) + "</table>")
    elif kind == "img": H.append(f'<img src="{v[1]}"><div class="cap">{html.escape(v[0])}</div>')
H.append("</body></html>")
open(os.path.join(R, "Paper3_Research_Breakdown.html"), "w", encoding="utf-8").write("\n".join(H))
print("built", len(blocks), "blocks;", sum(len(re.findall(r"\w+", x)) for x in lines), "words")
