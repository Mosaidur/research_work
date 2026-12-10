# Notebook 11 (after nb05; uses Va, NMa, TSa, years, T, feats): label sensitivity grid with two fast models and one rule.
import time, warnings
import numpy as np
import pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import average_precision_score
import lightgbm as lgb
def fill_gaps(V):
    W = V.copy()
    gap = (V[:, 1:-1] == 0) & (V[:, :-2] > 0) & (V[:, 2:] > 0)
    W[:, 1:-1] = np.where(gap, (V[:, :-2] + V[:, 2:]) / 2, V[:, 1:-1])
    return W
def lab(V, t, h, B, g, mono):
    v0, vh = V[:, t], V[:, t + h]
    with np.errstate(all="ignore"):
        cagr = (vh / v0) ** (1 / h) - 1
    ok = np.ones(len(v0), bool)
    if mono:
        for k in range(1, h + 1):
            ok &= V[:, t + k] >= v0
    return ((v0 >= B) & (cagr >= g) & ok).astype(int)
def mkds(V, h, B, g, mono):
    global BMIN, GSTAR
    BMIN, GSTAR = B, g
    parts = []
    for t in range(2, T - h):
        F = feats(V, NMa, TSa, t, h)
        F["miss_g2"] = F.g2.isna().astype(float)
        F["miss_cagr3"] = F.cagr3.isna().astype(float)
        F["origin"] = years[t]
        F["y"] = lab(V, t, h, B, g, mono)
        parts.append(F[(V[:, t] >= B) & (F.age.values >= 3) & (V[:, t - 1] > 0)])
    return pd.concat(parts, ignore_index=True)
def evalcfg(name, V, h, B, g, mono, drop_old):
    D = mkds(V, h, B, g, mono)
    cols = [c for c in D.columns if c not in ("origin", "y")]
    rec = []
    for o in sorted(D.origin.unique()):
        if o < 2017:
            continue
        tr = D[D.origin <= o - h]
        if drop_old:
            tr = tr[tr.origin >= 2017]
        te = D[D.origin == o]
        ytr, yte = tr.y.values, te.y.values
        if len(ytr) < 200 or ytr.sum() < 10 or yte.sum() < 5:
            continue
        Xtr, Xte = tr[cols].values.astype(float), te[cols].values.astype(float)
        m1 = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(C=1.0, max_iter=2000)).fit(Xtr, ytr)
        m2 = lgb.LGBMClassifier(n_estimators=150, num_leaves=8, learning_rate=0.08, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, random_state=0, n_jobs=4, verbose=-1).fit(Xtr, ytr)
        prev = yte.mean()
        for nm, s in (("logit", m1.predict_proba(Xte)[:, 1]), ("lgbm", m2.predict_proba(Xte)[:, 1]), ("rule_g1", te.g1.fillna(-9).values)):
            idx = np.argsort(-s, kind="stable")[:50]
            pr = average_precision_score(yte, s)
            rec.append(dict(cfg=name, model=nm, origin=o, n=len(yte), prev=prev, pr=pr, lift=pr / prev, p50lift=yte[idx].mean() / prev))
    return rec
t0 = time.time()
V0 = Va
CF = [("base h2 g20 B100k", V0, 2, 1e5, 0.2, True, False),
      ("g* 10%", V0, 2, 1e5, 0.1, True, False), ("g* 30%", V0, 2, 1e5, 0.3, True, False), ("g* 50%", V0, 2, 1e5, 0.5, True, False),
      ("B 30k", V0, 2, 3e4, 0.2, True, False), ("B 300k", V0, 2, 3e5, 0.2, True, False), ("B 1m", V0, 2, 1e6, 0.2, True, False),
      ("h1", V0, 1, 1e5, 0.2, True, False), ("h3", V0, 3, 1e5, 0.2, True, False),
      ("no never-below rule", V0, 2, 1e5, 0.2, False, False),
      ("train w/o origins 2015-16", V0, 2, 1e5, 0.2, True, True),
      ("1-yr gaps filled", fill_gaps(V0), 2, 1e5, 0.2, True, False)]
R = []
for c in CF:
    R += evalcfg(*c)
    print(c[0], "done", round(time.time() - t0), "s")
BMIN, GSTAR = 1e5, 0.2
R = pd.DataFrame(R)
R.to_csv("/kaggle/working/label_sensitivity_runs.csv", index=False)
S = R.groupby(["cfg", "model"]).agg(k=("origin", "size"), prev=("prev", "mean"), pr=("pr", "mean"), lift=("lift", "mean"), sd=("lift", "std"), p50=("p50lift", "mean")).round(3).reset_index()
T1 = S.pivot(index="cfg", columns="model", values="lift")[["rule_g1", "logit", "lgbm"]]
T1["prev"] = S[S.model == "logit"].set_index("cfg").prev
T1["k_orig"] = S[S.model == "logit"].set_index("cfg").k
T1["sd_logit"] = S[S.model == "logit"].set_index("cfg").sd
T1["p50_lgbm"] = S[S.model == "lgbm"].set_index("cfg").p50
print("\nLABEL SENSITIVITY: mean PR-AUC lift over prevalence across test origins (>=2017)")
print(T1.loc[[c[0] for c in CF]].to_string())
print("\nMEAN PR-AUC (not lift):")
print(S.pivot(index="cfg", columns="model", values="pr").loc[[c[0] for c in CF]].to_string())
