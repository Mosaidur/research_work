# Two explanatory diagrams for the research breakdown report: pipeline and expanding-window design.
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")
plt.rcParams.update({"font.family": "serif", "font.size": 9})
# pipeline
steps = ["EPB country-wise\nexcel files\n(15 fiscal years)", "Parse on Kaggle\n(country x HS code\nx year)", "HS-8 panel\n5,347 codes", "Eligibility and\nlabel\n(9,565 rows)", "Features\n30 base + 22 rich\n(leakage-tested)", "Models\nrules, time series,\nML, ensembles", "Evaluation\nlift, AUC, top-50,\nbootstrap, Holm", "Outputs\nSHAP, ranked list,\nmanuscript"]
fig, ax = plt.subplots(figsize=(7.2, 2.6)); ax.axis("off"); ax.set_xlim(0, 8.4); ax.set_ylim(0, 2.6)
for i, t in enumerate(steps):
    x = (i % 4) * 2.1 + 0.1; y = 1.5 if i < 4 else 0.1
    ax.add_patch(FancyBboxPatch((x, y), 1.8, 0.95, boxstyle="round,pad=0.03", fc="#E6F0F1", ec="#1C7C7D"))
    ax.text(x + 0.9, y + 0.47, t, ha="center", va="center", fontsize=7.5)
    if i % 4 != 3: ax.annotate("", xy=(x + 2.05, y + 0.47), xytext=(x + 1.83, y + 0.47), arrowprops=dict(arrowstyle="->", color="#0B2A3C"))
ax.annotate("", xy=(0.95, 1.1), xytext=(7.95, 1.5), arrowprops=dict(arrowstyle="->", color="#0B2A3C", connectionstyle="arc3,rad=0.0", lw=0.0))
fig.tight_layout(); fig.savefig(os.path.join(OUT, "rep_pipeline.png"), dpi=300); plt.close(fig)
# expanding window
fig, ax = plt.subplots(figsize=(6.6, 3.0))
years = list(range(2011, 2026))
for r, o in enumerate(range(2017, 2024)):
    y = 6 - r
    for t in years:
        if t <= o - 2: c = "#1C7C7D"
        elif t == o: c = "#F2A541"
        elif t in (o + 1, o + 2): c = "#C9D6D8"
        else: c = "#FFFFFF"
        ax.add_patch(plt.Rectangle((t - 2011, y), 0.9, 0.8, fc=c, ec="#8AA7A9", lw=0.5))
    ax.text(-0.3, y + 0.4, f"test {o}", ha="right", va="center", fontsize=8)
ax.set_xlim(-2.2, 15); ax.set_ylim(-0.3, 7.6); ax.axis("off")
for t in years: ax.text(t - 2011 + 0.45, 7.05, str(t)[2:], ha="center", fontsize=7)
ax.text(7.5, 7.5, "fiscal year (start year)", ha="center", fontsize=8)
for c, lab, x in (("#1C7C7D", "train", 0.5), ("#F2A541", "origin year", 3.3), ("#C9D6D8", "outcome window", 7.0)):
    ax.add_patch(plt.Rectangle((x, -0.25), 0.4, 0.3, fc=c, ec="#8AA7A9", lw=0.5)); ax.text(x + 0.5, -0.1, lab, fontsize=7.5, va="center")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "rep_expanding_window.png"), dpi=300); plt.close(fig)
print("ok")
