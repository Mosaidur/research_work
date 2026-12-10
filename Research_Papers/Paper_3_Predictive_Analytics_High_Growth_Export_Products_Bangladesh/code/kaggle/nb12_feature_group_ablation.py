# Notebook 12 (after nb11; uses mkds, Va and the imports from nb11): feature-group ablation, base label.
import numpy as np
import pandas as pd
import warnings
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import average_precision_score
import lightgbm as lgb
D = mkds(Va, 2, 1e5, 0.2, True)
BMIN, GSTAR = 1e5, 0.2
allc = [c for c in D.columns if c not in ("origin", "y")]
GR = dict(macro=["macro"], chapter=[c for c in allc if c.startswith("ch_") and c != "ch_growth"], size=["lv", "share", "rank_pct"],
          age=["age", "npos5"], momentum=["g1", "g2", "cagr3", "vol", "slope", "prev_hg", "miss_g2", "miss_cagr3"],
          market=["n_markets", "d_markets", "top_share"], chgrowth=["ch_growth"])
VR = [("all", allc)]
for k, v in GR.items():
    VR.append(("drop " + k, [c for c in allc if c not in v]))
for k in ("size", "age", "momentum", "market", "chapter"):
    VR.append(("only " + k, GR[k]))
rec = []
for name, cols in VR:
    for o in sorted(D.origin.unique()):
        if o < 2017:
            continue
        tr, te = D[D.origin <= o - 2], D[D.origin == o]
        ytr, yte = tr.y.values, te.y.values
        Xtr, Xte = tr[cols].values.astype(float), te[cols].values.astype(float)
        prev = yte.mean()
        m1 = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(C=1.0, max_iter=2000)).fit(Xtr, ytr)
        ps = [lgb.LGBMClassifier(n_estimators=150, num_leaves=8, learning_rate=0.08, subsample=0.8, subsample_freq=1, colsample_bytree=0.8,
                                 random_state=sd, n_jobs=4, verbose=-1).fit(Xtr, ytr).predict_proba(Xte)[:, 1] for sd in (0, 1, 2)]
        for nm, sc in (("logit", m1.predict_proba(Xte)[:, 1]), ("lgbm", np.mean(ps, axis=0))):
            rec.append(dict(v=name, model=nm, origin=o, lift=average_precision_score(yte, sc) / prev))
    print(name, "done")
R = pd.DataFrame(rec)
R.to_csv("/kaggle/working/feature_group_ablation_runs.csv", index=False)
P2 = R.pivot_table(index=["model", "origin"], columns="v", values="lift")
order = [v for v, _ in VR]
out = []
for m in ("logit", "lgbm"):
    X = P2.loc[m][order]
    for v in order:
        d = X[v] - X["all"]
        out.append(dict(model=m, variant=v, lift=round(X[v].mean(), 3), sd=round(X[v].std(), 3), diff_vs_all=round(d.mean(), 3), better_origins=int((d > 0).sum()), k=len(d)))
print("\nFEATURE-GROUP ABLATION: mean PR-AUC lift over prevalence, test origins >= 2017 (lgbm = average of 3 seeds)")
print(pd.DataFrame(out).to_string(index=False))
print("columns not in any group:", [c for c in allc if not any(c in g for g in GR.values())])
print("n columns", len(allc), "| chapter dummies", len(GR["chapter"]))
