# Notebook 17 (R4b + R5b): AUC for the 12 labels; classification metrics at fixed cut-offs; Brier skill and Platt recalibration; origin-level bootstrap.
# Needs kernel globals from nb14 (one_origin from nb16, mkds from nb11) and nb15 (W, Y, origins, DS2).
import time, warnings
import numpy as np
import pandas as pd
warnings.filterwarnings("ignore")
from sklearn.metrics import roc_auc_score, average_precision_score as AP, brier_score_loss
from sklearn.linear_model import LogisticRegression
T = len(years)
t0 = time.time()
rec = []
for g, h in [(g, h) for h in (1, 2, 3) for g in (0.2, 0.3, 0.4, 0.5)]:
    D = mkds(Va, h, 1e5, g, True)
    cols = [c for c in D.columns if c not in ("origin", "y")]
    for o in sorted(D.origin.unique()):
        if o < 2017:
            continue
        r = one_origin(D, cols, o, h)
        if r is None:
            continue
        yte, sc = r
        for nm, s in sc.items():
            rec.append(dict(g=g, h=h, model=nm, origin=o, auc=roc_auc_score(yte, s)))
BMIN, GSTAR = 1e5, 0.2
A = pd.DataFrame(rec)
A.to_csv("/kaggle/working/r4b_auc.csv", index=False)
print("R4b done", round(time.time() - t0), "s")
print("\nR4b: mean AUC over test origins by label (0.5 = chance)")
print(A.pivot_table(index=["h", "g"], columns="model", values="auc").round(3)[["ridge", "lgbm", "xgb", "cat", "A2_g1", "A1_cagr3"]].to_string())
SEL = ["D1 Ridge logit | rich", "C2 Logit, all features | rich", "G2 CatBoost | rich", "F4 LightGBM | rich", "F3 XGBoost | rich", "F1 Random forest | rich", "G2 CatBoost | pruned", "A2 Last-year growth rank | -"]
rows = []
for k in SEL:
    for cut in ("top50", "top20pct"):
        r = []
        for o in origins:
            s, y = W[o][k].values, Y[o]
            n = len(y)
            m = 50 if cut == "top50" else int(0.2 * n)
            pred = np.zeros(n, int)
            pred[np.argsort(-s, kind="stable")[:m]] = 1
            tp = int((pred * y).sum()); fp = m - tp; fn = int(y.sum()) - tp; tn = n - m - fn
            rec_ = tp / max(1, tp + fn); spec = tn / max(1, tn + fp); prec = tp / m
            r.append([(tp + tn) / n, 0.5 * (rec_ + spec), prec, rec_, 2 * prec * rec_ / max(1e-9, prec + rec_)])
        rows.append(dict(model=k, cutoff=cut, **dict(zip(["accuracy", "bal_acc", "precision", "recall", "F1"], np.mean(r, axis=0).round(3)))))
base = np.mean([1 - Y[o].mean() for o in origins])
print("\nR5b: classification metrics (mean over 7 origins). Baseline accuracy of 'predict none' =", round(base, 3), "; prevalence", round(1 - base, 3))
print(pd.DataFrame(rows).to_string(index=False))
print("\nBrier skill and Platt recalibration (origins >= 2019; constant forecast = prevalence of training rows)")
for k in ("G2 CatBoost | rich", "D1 Ridge logit | rich"):
    b0, b1, b2 = [], [], []
    for o in origins:
        if o - 2 not in origins:
            continue
        s, y = W[o][k].values, Y[o]
        tr_prev = DS2[DS2.origin <= o - 2].y.mean()
        b0.append(brier_score_loss(y, np.full(len(y), tr_prev)))
        b1.append(brier_score_loss(y, np.clip(s, 1e-4, 1 - 1e-4)))
        s0, y0 = W[o - 2][k].values, Y[o - 2]
        lg = lambda z: np.log(np.clip(z, 1e-4, 1 - 1e-4) / (1 - np.clip(z, 1e-4, 1 - 1e-4)))
        pl = LogisticRegression(C=1e6, max_iter=1000).fit(lg(s0).reshape(-1, 1), y0)
        b2.append(brier_score_loss(y, pl.predict_proba(lg(s).reshape(-1, 1))[:, 1]))
    print(k, "Brier const", round(np.mean(b0), 4), "raw", round(np.mean(b1), 4), "skill", round(1 - np.mean(b1) / np.mean(b0), 4), "| Platt", round(np.mean(b2), 4), "skill", round(1 - np.mean(b2) / np.mean(b0), 4), "| origins", len(b0))
LO = {k: np.array([AP(Y[o], W[o][k].values) / Y[o].mean() for o in origins]) for k in SEL + ["F1 Random forest | base", "D1 Ridge logit | base"]}
rb = np.random.default_rng(5)
print("\nOrigin-level bootstrap (7 test origins resampled with replacement, 10,000 draws): mean difference in lift, 95% interval, share of draws <= 0")
for a, b in (("G2 CatBoost | rich", "A2 Last-year growth rank | -"), ("D1 Ridge logit | rich", "A2 Last-year growth rank | -"), ("F1 Random forest | rich", "F1 Random forest | base"), ("D1 Ridge logit | rich", "D1 Ridge logit | base"), ("G2 CatBoost | rich", "D1 Ridge logit | rich")):
    d = LO[a] - LO[b]
    bs = np.array([d[rb.integers(0, len(d), len(d))].mean() for _ in range(10000)])
    print(a, "minus", b, round(d.mean(), 3), np.round(np.percentile(bs, [2.5, 97.5]), 3), round((bs <= 0).mean(), 3))
for k in ("G2 CatBoost | rich", "D1 Ridge logit | rich"):
    bs = np.array([LO[k][rb.integers(0, 7, 7)].mean() for _ in range(10000)])
    print(k, "lift", round(LO[k].mean(), 3), "origin-bootstrap 95%", np.round(np.percentile(bs, [2.5, 97.5]), 3), "per-origin", np.round(LO[k], 2))
print("elapsed s", round(time.time() - t0))
