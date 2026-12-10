# Notebook 20 (R3): G6 stacking from stored out-of-sample predictions; G3 chapter random-intercept logit (penalised chapter dummies).
import time, warnings
import numpy as np
import pandas as pd
warnings.filterwarnings("ignore")
from sklearn.metrics import roc_auc_score, average_precision_score as AP
from sklearn.linear_model import LogisticRegression
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
t0 = time.time()
BASEK = ["D1 Ridge logit | rich", "G2 CatBoost | rich", "F4 LightGBM | rich", "F3 XGBoost | rich", "F1 Random forest | rich"]
lg = lambda z: np.log(np.clip(z, 1e-4, 1 - 1e-4) / (1 - np.clip(z, 1e-4, 1 - 1e-4)))
def lift(y, s):
    return AP(y, s) / y.mean()
res = {k: [] for k in ["best single (ridge)", "rank average of 5", "stack: logit on 5 scores", "G3 chapter-intercept logit", "ridge rich (same code, no chapters)"]}
org_used = []
for o in origins:
    y = Y[o]
    res["best single (ridge)"].append(lift(y, W[o]["D1 Ridge logit | rich"].values))
    res["rank average of 5"].append(lift(y, sum(W[o][k].rank(pct=True) for k in BASEK).values))
    prev = [p for p in origins if p <= o - 2]
    if prev:
        Xs = np.vstack([np.column_stack([lg(W[p][k].values) for k in BASEK]) for p in prev])
        ys = np.concatenate([Y[p] for p in prev])
        meta = LogisticRegression(C=0.1, max_iter=2000).fit(Xs, ys)
        res["stack: logit on 5 scores"].append(lift(y, meta.predict_proba(np.column_stack([lg(W[o][k].values) for k in BASEK]))[:, 1]))
    else:
        res["stack: logit on 5 scores"].append(np.nan)
    tr = DS2[DS2.origin <= o - 2]
    te = DS2[DS2.origin == o]
    if len(tr) < 200 or te.y.sum() < 5:
        res["G3 chapter-intercept logit"].append(np.nan); res["ridge rich (same code, no chapters)"].append(np.nan)
        continue
    chs = sorted(DS2.code.str[:2].unique())
    D = lambda d: np.column_stack([(d.code.str[:2] == c).values.astype(float) for c in chs])
    Xa, Xb = tr[RICH].values.astype(float), te[RICH].values.astype(float)
    m0 = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(C=0.05, max_iter=3000)).fit(Xa, tr.y.values)
    res["ridge rich (same code, no chapters)"].append(lift(te.y.values, m0.predict_proba(Xb)[:, 1]))
    m1 = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(C=0.05, max_iter=3000)).fit(np.hstack([Xa, D(tr)]), tr.y.values)
    res["G3 chapter-intercept logit"].append(lift(te.y.values, m1.predict_proba(np.hstack([Xb, D(te)]))[:, 1]))
print("R3: mean lift over test origins (origins where available), by origin")
T3 = pd.DataFrame(res, index=origins)
print(T3.round(3).to_string())
print("\nmeans (stack uses origins >= 2019; compare with ridge on the same origins)")
print(T3.mean().round(3).to_string())
sub = T3.loc[[o for o in origins if o >= 2019]]
print("\nmeans over origins 2019-2023 only")
print(sub.mean().round(3).to_string())
print("elapsed s", round(time.time() - t0))
