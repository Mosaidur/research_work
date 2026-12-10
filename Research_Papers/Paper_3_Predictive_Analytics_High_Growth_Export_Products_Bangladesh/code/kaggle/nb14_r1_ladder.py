# Notebook 14 (stage R1): final ladder, 5 seeds, wider grids, base / rich / pruned sets. Needs globals from nb05, nb07 head and nb13; set JOB first:
# JOB = dict(tag="r1a", names=["C2 Logit, all features"], sets=["rich"], rules=True)
import time, warnings
import numpy as np
import pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.neural_network import MLPClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, ExtraTreesClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score, ndcg_score
import xgboost as xgb
import lightgbm as lgb
from catboost import CatBoostClassifier
K = 50
SEEDS = [0, 1, 2, 3, 4]
DS2["miss_g2"] = DS2.g2.isna().astype(float)
DS2["miss_cagr3"] = DS2.cagr3.isna().astype(float)
BASE = [c for c in FE0 if c not in ("miss_g2", "miss_cagr3")] + ["miss_g2", "miss_cagr3"]
RICH = BASE + EX
PRUNED = [c for c in RICH if c not in ("age", "npos5", "ch_growth")]
SETS = dict(base=BASE, rich=RICH, pruned=PRUNED)
test_origins = [o for o in sorted(DS2.origin.unique()) if o >= 2017]
def pipe(est, scale):
    st = [SimpleImputer(strategy="median")]
    if scale:
        st.append(StandardScaler())
    st.append(est)
    return make_pipeline(*st)
def score(m, X):
    return m.predict_proba(X)[:, 1] if hasattr(m, "predict_proba") else m.decision_function(X)
MODELS = {}
def add(name, fam, f, grid, scale=False, stoch=False, cols=None):
    MODELS[name] = (fam, f, grid, scale, stoch, cols)
Cs = [dict(C=c) for c in (0.01, 0.05, 0.2, 1)]
add("C1 AR(1) logit (g1 only)", "C", lambda s, C: LogisticRegression(C=1e6, max_iter=3000), [dict(C=1)], True, False, ["g1"])
add("C2 Logit, all features", "C", lambda s, C: LogisticRegression(C=1e6, max_iter=3000), [dict(C=1)], True)
add("D1 Ridge logit", "D", lambda s, C: LogisticRegression(C=C, max_iter=3000), Cs, True)
add("D2 Lasso logit", "D", lambda s, C: LogisticRegression(penalty="l1", solver="liblinear", C=C, max_iter=3000), Cs, True)
add("E1 Decision tree", "E", lambda s, d: DecisionTreeClassifier(max_depth=d, min_samples_leaf=20, random_state=s), [dict(d=d) for d in (3, 5, 8)], False, True)
add("E2 k-nearest neighbours", "E", lambda s, k: KNeighborsClassifier(n_neighbors=k), [dict(k=k) for k in (30, 80, 150)], True)
add("E3 SVM (RBF)", "E", lambda s, C: SVC(C=C, kernel="rbf", gamma="scale"), [dict(C=c) for c in (0.3, 1)], True)
add("E4 MLP (32 units)", "E", lambda s, a: MLPClassifier(hidden_layer_sizes=(32,), alpha=a, max_iter=400, early_stopping=True, random_state=s), [dict(a=a) for a in (1e-3, 1e-1)], True, True)
add("F1 Random forest", "F", lambda s, d: RandomForestClassifier(n_estimators=200, max_depth=d, min_samples_leaf=5, n_jobs=4, random_state=s), [dict(d=d) for d in (4, 8, 12)], False, True)
add("F2 Gradient boosting", "F", lambda s, d: GradientBoostingClassifier(n_estimators=100, max_depth=d, learning_rate=0.08, subsample=0.8, random_state=s), [dict(d=3)], False, True)
add("F3 XGBoost", "F", lambda s, d: xgb.XGBClassifier(n_estimators=150, max_depth=d, learning_rate=0.08, subsample=0.8, colsample_bytree=0.8, random_state=s, n_jobs=4, eval_metric="logloss", verbosity=0), [dict(d=d) for d in (2, 3, 5)], False, True)
add("F4 LightGBM", "F", lambda s, n: lgb.LGBMClassifier(n_estimators=150, num_leaves=n, learning_rate=0.08, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, random_state=s, n_jobs=4, verbose=-1), [dict(n=n) for n in (4, 8, 16, 31)], False, True)
add("G1 Extra trees", "G", lambda s, l: ExtraTreesClassifier(n_estimators=200, min_samples_leaf=l, n_jobs=4, random_state=s), [dict(l=l) for l in (3, 10, 30)], False, True)
add("G2 CatBoost", "G", lambda s, d: CatBoostClassifier(iterations=150, depth=d, learning_rate=0.05, random_seed=s, verbose=0, thread_count=4), [dict(d=d) for d in (3, 4, 6)], False, True)
RULES = {"A1 Past 3-year CAGR rank": lambda d: d.cagr3.fillna(-1).values, "A2 Last-year growth rank": lambda d: d.g1.fillna(-9).values,
         "A3 Previous-window label persists": lambda d: d.prev_hg.values + 1e-3 * d.cagr3.fillna(0).clip(-1, 5).values, "A4 Size rank (largest first)": lambda d: d.lv.fillna(0).values}
def metrics(name, sn, o, seed, y, s, proba):
    prev = y.mean()
    idx = np.argsort(-s, kind="stable")[:min(K, len(y))]
    pk = y[idx].mean()
    return dict(model=name, set=sn, origin=o, seed=seed, prev=prev, pk=pk, pr_auc=average_precision_score(y, s), lift_pr=average_precision_score(y, s) / prev,
                lift50=pk / prev, auc=roc_auc_score(y, s), ndcg=ndcg_score(y.reshape(1, -1), s.reshape(1, -1), k=min(K, len(y))), brier=brier_score_loss(y, s) if proba else np.nan)
rows, preds = [], []
t0 = time.time()
for o in test_origins:
    tr_all = DS2[DS2.origin <= o - H]
    te = DS2[DS2.origin == o]
    va_o = tr_all.origin.max()
    tr_in = DS2[DS2.origin <= va_o - H]
    va = DS2[DS2.origin == va_o]
    yte = te.y.values
    if JOB.get("rules"):
        for nm, f in RULES.items():
            rows.append(metrics(nm, "-", o, 0, yte, np.asarray(f(te), float), False))
    for name in JOB["names"]:
        fam, f, grid, scale, stoch, cols = MODELS[name]
        for sn in JOB["sets"]:
            cc = cols or SETS[sn]
            best = grid[0]
            if len(grid) > 1:
                bs = -1.0
                for p in grid:
                    a = average_precision_score(va.y, score(pipe(f(0, **p), scale).fit(tr_in[cc], tr_in.y), va[cc]))
                    if a > bs:
                        bs, best = a, p
            ss = []
            for seed in (SEEDS if stoch else [0]):
                m = pipe(f(seed, **best), scale).fit(tr_all[cc], tr_all.y)
                s = score(m, te[cc])
                ss.append(s)
                rows.append(metrics(name, sn, o, seed, yte, s, hasattr(m, "predict_proba")))
            preds.append(pd.DataFrame(dict(code=te.code.values, origin=o, model=name, set=sn, y=yte, score=np.mean(ss, axis=0))))
    print("origin", o, "done", round(time.time() - t0), "s", flush=True)
R = pd.DataFrame(rows)
R.to_csv("/kaggle/working/r1_runs_" + JOB["tag"] + ".csv", index=False)
pd.concat(preds).to_csv("/kaggle/working/r1_preds_" + JOB["tag"] + ".csv.gz", index=False)
S = R.groupby(["model", "set", "origin"]).mean(numeric_only=True).reset_index()
TBL = S.groupby(["model", "set"]).agg(lift=("lift_pr", "mean"), sd=("lift_pr", "std"), pr_auc=("pr_auc", "mean"), auc=("auc", "mean"), lift50=("lift50", "mean"), ndcg50=("ndcg", "mean"), brier=("brier", "mean"), k=("origin", "nunique")).round(3).reset_index()
print("\nR1 RESULTS", JOB["tag"], "(lift = PR-AUC / prevalence, mean over test origins; seeds averaged within origin)")
print(TBL.sort_values("lift", ascending=False).to_string(index=False))
pv = S.pivot_table(index=["model", "origin"], columns="set", values="lift_pr")
for a, b in (("rich", "base"), ("pruned", "rich")):
    if a in pv.columns and b in pv.columns:
        d = (pv[a] - pv[b]).dropna()
        print("\nPAIRED", a, "minus", b, "(lift): mean diff, origins better, of")
        print(d.groupby(level=0).agg(["mean", lambda x: int((x > 0).sum()), "count"]).round(3).to_string())
print("elapsed s", round(time.time() - t0))
