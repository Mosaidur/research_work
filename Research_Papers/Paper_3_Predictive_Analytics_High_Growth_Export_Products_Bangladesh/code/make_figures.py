# Builds the paper figures from the numbers recorded in outputs/*.md (values copied from the Kaggle notebook output).
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")
plt.rcParams.update({"font.size": 9, "font.family": "serif", "axes.spines.top": False, "axes.spines.right": False})

# Fig 1: total exports by fiscal year (US$ bn), parsed totals (B3.4); FY2022-23 total not yet checked against a published table
yrs = list(range(2011, 2026))
tot = [24.23, 26.93, 30.06, 31.08, 34.11, 34.66, 36.67, 40.54, 33.67, 38.76, 52.08, 46.43, 44.47, 48.28, 48.00]
fig, ax = plt.subplots(figsize=(6, 3))
ax.bar([f"{y}-{str(y+1)[2:]}" for y in yrs], tot, color="#4a6fa5")
ax.set_ylabel("Total exports (US$ bn)")
ax.tick_params(axis="x", rotation=60)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig1_exports_by_year.png"), dpi=300); plt.close(fig)

# Fig 2: lift by model, rich feature set (R1/R5)
names = ["Ridge logit", "Lasso logit", "CatBoost", "Logit (all)", "LightGBM", "XGBoost", "Random forest", "Gradient boosting", "MLP", "Extra trees", "Decision tree", "SVM", "k-NN",
         "Rule: last-year growth", "Rule: 3-year growth", "Rule: size rank"]
lift = [1.159, 1.158, 1.155, 1.149, 1.144, 1.142, 1.138, 1.132, 1.100, 1.098, 1.044, 1.043, 1.031, 1.008, 0.985, 0.884]
cols = ["#4a6fa5"] * 13 + ["#b0b0b0"] * 3
fig, ax = plt.subplots(figsize=(6, 3.6))
ax.barh(names[::-1], lift[::-1], color=cols[::-1])
ax.axvline(1.026, color="#c0392b", ls="--", lw=1)
ax.text(1.028, 0.2, "no-skill (shuffled labels) 1.026", color="#c0392b", fontsize=7)
ax.set_xlim(0.85, 1.2); ax.set_xlabel("Lift (PR-AUC / prevalence), mean over 7 test origins")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig2_lift_by_model.png"), dpi=300); plt.close(fig)

# Fig 3: lift and AUC against the growth threshold, horizon 2 (R4/R4b)
g = [20, 30, 40, 50]
fig, axs = plt.subplots(1, 2, figsize=(6.4, 2.8))
axs[0].plot(g, [1.135, 1.227, 1.406, 1.625], "o-", label="Ridge"); axs[0].plot(g, [1.133, 1.240, 1.421, 1.639], "s-", label="CatBoost")
axs[0].plot(g, [1.030, 1.034, 1.044, 1.060], "k--", label="no-skill (shuffled)"); axs[0].plot(g, [1.008, 1.032, 1.059, 1.079], ":", color="gray", label="last-year growth rule")
axs[0].set_xlabel("Growth threshold (% a year)"); axs[0].set_ylabel("Lift"); axs[0].legend(fontsize=6)
axs[1].plot(g, [0.537, 0.569, 0.605, 0.644], "o-", label="Ridge"); axs[1].plot(g, [0.543, 0.579, 0.624, 0.665], "s-", label="CatBoost")
axs[1].plot(g, [0.480, 0.479, 0.477, 0.472], ":", color="gray", label="last-year growth rule"); axs[1].axhline(0.5, color="k", ls="--", lw=0.8)
axs[1].set_xlabel("Growth threshold (% a year)"); axs[1].set_ylabel("AUC"); axs[1].legend(fontsize=6)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig3_threshold_lift_auc.png"), dpi=300); plt.close(fig)

# Fig 4: lift by test origin, CatBoost and ridge (R5b)
og = list(range(2017, 2024))
fig, ax = plt.subplots(figsize=(5.2, 2.8))
ax.plot(og, [1.16, 1.03, 1.17, 1.22, 1.13, 1.14, 1.28], "s-", label="CatBoost"); ax.plot(og, [1.16, 1.09, 1.17, 1.26, 0.98, 1.13, 1.31], "o-", label="Ridge")
ax.axhline(1.026, color="#c0392b", ls="--", lw=1, label="no-skill 1.026"); ax.set_xlabel("Test origin (first year of the base window)"); ax.set_ylabel("Lift"); ax.legend(fontsize=7)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig4_lift_by_origin.png"), dpi=300); plt.close(fig)

# Fig 5: SHAP share by feature group (R6)
gr = {"market": 0.297, "momentum": 0.231, "size": 0.211, "peers": 0.123, "age": 0.065, "macro": 0.038, "chapter dummies": 0.035}
fig, ax = plt.subplots(figsize=(5, 2.6))
ax.barh(list(gr)[::-1], [v * 100 for v in gr.values()][::-1], color="#4a6fa5"); ax.set_xlabel("Share of total mean |SHAP| (%)")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig5_shap_groups.png"), dpi=300); plt.close(fig)
print("figures written to", os.path.abspath(OUT))
