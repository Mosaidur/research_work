# Notebook 15 (stage R5): chapter-clustered bootstrap, Holm, paired comparisons, calibration, shuffle check. Needs nb14 globals (RULES, DS2) and r1_preds_r1a/b/c.csv.gz in /kaggle/working.
import time
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score as AP
t0 = time.time()
P = pd.concat([pd.read_csv("/kaggle/working/r1_preds_" + t + ".csv.gz", dtype={"code": str}) for t in ("r1a", "r1b", "r1c")])
rl = []
for o in sorted(P.origin.unique()):
    te = DS2[DS2.origin == o]
    for nm, f in RULES.items():
        rl.append(pd.DataFrame(dict(code=te.code.values, origin=o, model=nm, set="-", y=te.y.values, score=np.asarray(f(te), float))))
P = pd.concat([P] + rl)
P["key"] = P.model + " | " + P.set
origins = sorted(P.origin.unique())
W, Y, CH = {}, {}, {}
for o in origins:
    w = P[P.origin == o].pivot(index="code", columns="key", values="score")
    W[o] = w
    Y[o] = DS2[DS2.origin == o].set_index("code").y.loc[w.index].values.astype(int)
    CH[o] = w.index.str[:2].values
keys = list(W[origins[0]].columns)
chs = sorted(set(np.concatenate([CH[o] for o in origins])))
cidx = {c: i for i, c in enumerate(chs)}
CI = {o: np.array([cidx[c] for c in CH[o]]) for o in origins}
def lifts(wts):
    out = {k: [] for k in keys}
    for o in origins:
        w = wts[CI[o]] if wts is not None else np.ones(len(Y[o]))
        y = Y[o]
        prev = (w * y).sum() / w.sum()
        for k in keys:
            out[k].append(AP(y, W[o][k].values, sample_weight=w) / prev)
    return {k: float(np.mean(v)) for k, v in out.items()}
pt = lifts(None)
B = 2000
rng = np.random.default_rng(2026)
boot = {k: np.zeros(B) for k in keys}
for b in range(B):
    cnt = np.bincount(rng.integers(0, len(chs), len(chs)), minlength=len(chs)).astype(float)
    lb = lifts(cnt)
    for k in keys:
        boot[k][b] = lb[k]
print("bootstrap done", B, "replicates", round(time.time() - t0), "s; chapters", len(chs), "keys", len(keys))
def ci(a):
    return np.percentile(a, 2.5), np.percentile(a, 97.5)
def holm(p):
    p = np.asarray(p)
    o = np.argsort(p)
    adj = np.empty(len(p))
    run = 0.0
    for r, i in enumerate(o):
        run = max(run, (len(p) - r) * p[i])
        adj[i] = min(1.0, run)
    return adj
rows = []
for k in keys:
    lo, hi = ci(boot[k])
    rows.append(dict(key=k, lift=round(pt[k], 3), lo=round(lo, 3), hi=round(hi, 3), p_gt1=(np.sum(boot[k] <= 1.0) + 1) / (B + 1)))
T1 = pd.DataFrame(rows)
m = ~T1.key.str.startswith("A")
T1.loc[m, "p_holm"] = holm(T1.loc[m, "p_gt1"].values)
T1["p_gt1"] = T1.p_gt1.round(3)
T1["p_holm"] = T1.p_holm.round(3)
print("\nH1: lift vs 1.0 (95% chapter-cluster bootstrap CI; one-sided p that lift <= 1; Holm over the 27 model rows)")
print(T1.sort_values("lift", ascending=False).to_string(index=False))
def diff(a, b):
    d = boot[a] - boot[b]
    lo, hi = ci(d)
    return dict(a=a, b=b, diff=round(pt[a] - pt[b], 3), lo=round(lo, 3), hi=round(hi, 3), p_le0=round((np.sum(d <= 0) + 1) / (B + 1), 3))
a2 = "A2 Last-year growth rank | -"
d5 = pd.DataFrame([diff(k, a2) for k in keys if not k.startswith("A") and k.endswith("| rich")])
d5["p_holm"] = holm(d5.p_le0.values).round(3)
print("\nH5: model (rich set) minus last-year-growth rule")
print(d5[["a", "diff", "lo", "hi", "p_le0", "p_holm"]].to_string(index=False))
mods = sorted(set(k.split(" | ")[0] for k in keys if k.endswith("| base")))
d2 = pd.DataFrame([diff(mm + " | rich", mm + " | base") for mm in mods])
d2["p_holm"] = holm(d2.p_le0.values).round(3)
print("\nH2: rich minus base (7 models with both sets)")
print(d2[["a", "diff", "lo", "hi", "p_le0", "p_holm"]].to_string(index=False))
d2b = pd.DataFrame([diff(mm + " | pruned", mm + " | rich") for mm in mods])
print("\nExploratory: pruned minus rich")
print(d2b[["a", "diff", "lo", "hi", "p_le0"]].to_string(index=False))
lin = "D1 Ridge logit | rich"
d3 = pd.DataFrame([diff(k, lin) for k in keys if k.endswith("| rich") and k.split(" | ")[0][:2] in ("F1", "F3", "F4", "G2", "F2")])
d3["p_holm"] = holm(d3.p_le0.values).round(3)
print("\nH3: tree ensembles (rich) minus ridge logit (rich)")
print(d3[["a", "diff", "lo", "hi", "p_le0", "p_holm"]].to_string(index=False))
best = T1[m].sort_values("lift", ascending=False).key.iloc[0]
print("\nbest model by point lift:", best)
for k in ("G2 CatBoost | rich", "D1 Ridge logit | rich"):
    cal = []
    for o in origins:
        s = W[o][k].values
        cal.append(pd.DataFrame(dict(q=pd.qcut(pd.Series(s).rank(method="first"), 5, labels=False), s=s, y=Y[o])))
    cal = pd.concat(cal).groupby("q").agg(mean_score=("s", "mean"), obs_rate=("y", "mean"), n=("y", "size")).round(3)
    print("\nCALIBRATION by score quintile (pooled over origins):", k)
    print(cal.to_string())
def shuf(k, R=200):
    r2 = np.random.default_rng(7)
    out = []
    for _ in range(R):
        l = []
        for o in origins:
            y = r2.permutation(Y[o])
            l.append(AP(y, W[o][k].values) / y.mean())
        out.append(np.mean(l))
    return np.array(out)
print("\nSHUFFLE CHECK (labels permuted within each origin; 200 repeats): mean lift, 2.5%, 97.5%")
for k in ("G2 CatBoost | rich", "D1 Ridge logit | rich", "F4 LightGBM | rich"):
    s = shuf(k)
    print(k, round(s.mean(), 3), round(np.percentile(s, 2.5), 3), round(np.percentile(s, 97.5), 3))
print("elapsed s", round(time.time() - t0))
