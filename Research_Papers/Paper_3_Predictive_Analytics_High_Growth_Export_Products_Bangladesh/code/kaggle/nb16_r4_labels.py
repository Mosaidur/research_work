# Notebook 16 (stage R4): stricter / alternative labels (growth x horizon), best model families + rules, permutation baseline. Needs nb05 globals and nb11 helpers (lab, mkds) in the kernel.
import time, warnings
import numpy as np
import pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import average_precision_score as AP
import lightgbm as lgb
import xgboost as xgb
from catboost import CatBoostClassifier
def ridge(C):
    return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(C=C, max_iter=3000))
rng = np.random.default_rng(11)
def one_origin(D, cols, o, h):
    tr, te = D[D.origin <= o - h], D[D.origin == o]
    ytr, yte = tr.y.values, te.y.values
    if len(ytr) < 200 or ytr.sum() < 10 or yte.sum() < 5:
        return None
    Xtr, Xte = tr[cols].values.astype(float), te[cols].values.astype(float)
    vo = tr.origin.max()
    ti, va = D[D.origin <= vo - h], D[D.origin == vo]
    best = 1.0
    if ti.y.sum() >= 10 and va.y.sum() >= 5:
        bs = -1.0
        for C in (0.05, 1.0):
            a = AP(va.y.values, ridge(C).fit(ti[cols].values.astype(float), ti.y.values).predict_proba(va[cols].values.astype(float))[:, 1])
            if a > bs:
                bs, best = a, C
    sc = {"ridge": ridge(best).fit(Xtr, ytr).predict_proba(Xte)[:, 1]}
    sc["lgbm"] = np.mean([lgb.LGBMClassifier(n_estimators=150, num_leaves=8, learning_rate=0.08, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, random_state=s, n_jobs=4, verbose=-1).fit(Xtr, ytr).predict_proba(Xte)[:, 1] for s in range(5)], axis=0)
    sc["xgb"] = np.mean([xgb.XGBClassifier(n_estimators=150, max_depth=3, learning_rate=0.08, subsample=0.8, colsample_bytree=0.8, random_state=s, n_jobs=4, eval_metric="logloss", verbosity=0).fit(Xtr, ytr).predict_proba(Xte)[:, 1] for s in range(5)], axis=0)
    sc["cat"] = np.mean([CatBoostClassifier(iterations=150, depth=4, learning_rate=0.05, random_seed=s, verbose=0, thread_count=4).fit(Xtr, ytr).predict_proba(Xte)[:, 1] for s in range(3)], axis=0)
    sc["A2_g1"] = te.g1.fillna(-9).values
    sc["A1_cagr3"] = te.cagr3.fillna(-1).values
    return yte, sc
t0 = time.time()
rec = []
CFG = [(g, h) for h in (1, 2, 3) for g in (0.2, 0.3, 0.4, 0.5)]
for g, h in CFG:
    D = mkds(Va, h, 1e5, g, True)
    cols = [c for c in D.columns if c not in ("origin", "y")]
    for o in sorted(D.origin.unique()):
        if o < 2017:
            continue
        r = one_origin(D, cols, o, h)
        if r is None:
            continue
        yte, sc = r
        prev = yte.mean()
        pl = np.array([AP(rng.permutation(yte), sc["ridge"]) / prev for _ in range(100)])
        for nm, s in sc.items():
            idx = np.argsort(-s, kind="stable")[:50]
            rec.append(dict(g=g, h=h, model=nm, origin=o, n=len(yte), npos=int(yte.sum()), prev=prev, lift=AP(yte, s) / prev, p50=yte[idx].mean() / prev, perm_mean=pl.mean(), perm95=np.percentile(pl, 95)))
    print("g", g, "h", h, "done", round(time.time() - t0), "s", flush=True)
BMIN, GSTAR = 1e5, 0.2
R = pd.DataFrame(rec)
R.to_csv("/kaggle/working/r4_label_runs.csv", index=False)
L = R.pivot_table(index=["h", "g", "origin"], columns="model", values="lift").groupby(level=[0, 1]).mean().round(3)
MT = R[R.model == "ridge"].groupby(["h", "g"]).agg(k=("origin", "nunique"), prev=("prev", "mean"), npos=("npos", "mean"), perm_mean=("perm_mean", "mean"), perm95=("perm95", "mean")).round(3)
sd = R[R.model == "ridge"].groupby(["h", "g"]).lift.std().round(3).rename("sd_ridge")
ab = R[R.model == "ridge"].assign(a=lambda d: (d.lift > d.perm95).astype(int)).groupby(["h", "g"]).a.sum().rename("ridge_orig_above_perm95")
print("\nR4: mean lift over test origins (>=2017) by label (h = horizon years, g = CAGR threshold; base 100k, never-below rule)")
print(pd.concat([MT, L[["ridge", "lgbm", "xgb", "cat", "A2_g1", "A1_cagr3"]], sd, ab], axis=1).to_string())
P50 = R.pivot_table(index=["h", "g", "origin"], columns="model", values="p50").groupby(level=[0, 1]).mean().round(3)
print("\nPrecision@50 lift (mean over origins):")
print(P50[["ridge", "lgbm", "xgb", "cat", "A2_g1"]].to_string())
print("elapsed s", round(time.time() - t0))
