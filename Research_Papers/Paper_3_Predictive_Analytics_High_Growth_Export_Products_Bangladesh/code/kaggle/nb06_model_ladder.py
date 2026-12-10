# Notebook 06 (runs after cells 1 and 2): conventional ladder A, C, D, E, F and extras G1, G2; expanding-window evaluation.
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
DS["miss_g2"] = DS.g2.isna().astype(float)
DS["miss_cagr3"] = DS.cagr3.isna().astype(float)
FE = FEATS + ["miss_g2", "miss_cagr3"]
orig = sorted(DS.origin.unique())
test_origins = [o for o in orig if o >= 2017]
SEEDS = [0, 1]
def pipe(est, scale):
    steps = [SimpleImputer(strategy="median")]
    if scale:
        steps.append(StandardScaler())
    steps.append(est)
    return make_pipeline(*steps)
def score(m, X):
    if hasattr(m, "predict_proba"):
        return m.predict_proba(X)[:, 1]
    return m.decision_function(X)
MODELS = []
def add(name, fam, f, grid, scale=False, stoch=False, cols=None):
    MODELS.append((name, fam, f, grid, scale, stoch, cols))
Cs = [dict(C=c) for c in (0.05, 1)]
add("C1 AR(1) logit (g1 only)", "C", lambda s, C: LogisticRegression(C=1e6, max_iter=3000), [dict(C=1)], True, False, ["g1"])
add("C2 Logit, all features", "C", lambda s, C: LogisticRegression(C=1e6, max_iter=3000), [dict(C=1)], True)
add("D1 Ridge logit", "D", lambda s, C: LogisticRegression(C=C, max_iter=3000), Cs, True)
add("D2 Lasso logit", "D", lambda s, C: LogisticRegression(penalty="l1", solver="liblinear", C=C, max_iter=3000), Cs, True)
add("E1 Decision tree", "E", lambda s, d: DecisionTreeClassifier(max_depth=d, min_samples_leaf=20, random_state=s), [dict(d=d) for d in (3, 6)], False, True)
add("E2 k-nearest neighbours", "E", lambda s, k: KNeighborsClassifier(n_neighbors=k), [dict(k=k) for k in (30, 80)], True)
add("E3 SVM (RBF)", "E", lambda s, C: SVC(C=C, kernel="rbf", gamma="scale"), [dict(C=1)], True)
add("E4 MLP (32 units)", "E", lambda s, a: MLPClassifier(hidden_layer_sizes=(32,), alpha=a, max_iter=400, early_stopping=True, random_state=s), [dict(a=a) for a in (1e-3, 1e-1)], True, True)
add("F1 Random forest", "F", lambda s, d: RandomForestClassifier(n_estimators=150, max_depth=d, min_samples_leaf=5, n_jobs=4, random_state=s), [dict(d=d) for d in (6, 12)], False, True)
add("F2 Gradient boosting", "F", lambda s, d: GradientBoostingClassifier(n_estimators=100, max_depth=d, learning_rate=0.08, subsample=0.8, random_state=s), [dict(d=3)], False, True)
add("F3 XGBoost", "F", lambda s, d: xgb.XGBClassifier(n_estimators=150, max_depth=d, learning_rate=0.08, subsample=0.8, colsample_bytree=0.8, random_state=s, n_jobs=4, eval_metric="logloss", verbosity=0), [dict(d=d) for d in (3, 5)], False, True)
add("F4 LightGBM", "F", lambda s, n: lgb.LGBMClassifier(n_estimators=150, num_leaves=n, learning_rate=0.08, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, random_state=s, n_jobs=4, verbose=-1), [dict(n=n) for n in (8, 31)], False, True)
add("G1 Extra trees", "G", lambda s, l: ExtraTreesClassifier(n_estimators=150, min_samples_leaf=l, n_jobs=4, random_state=s), [dict(l=l) for l in (3, 10)], False, True)
add("G2 CatBoost", "G", lambda s, d: CatBoostClassifier(iterations=150, depth=d, learning_rate=0.05, random_seed=s, verbose=0, thread_count=4), [dict(d=d) for d in (4, 6)], False, True)
RULES = {
    "A1 Past 3-year CAGR rank": lambda d: d.cagr3.fillna(-1).values,
    "A2 Last-year growth rank": lambda d: d.g1.fillna(-9).values,
    "A3 Previous-window label persists": lambda d: d.prev_hg.values + 1e-3 * d.cagr3.fillna(0).clip(-1, 5).values,
    "A4 Size rank (largest first)": lambda d: d.lv.fillna(0).values,
}
def metrics(name, fam, o, seed, y, s, proba):
    prev = y.mean()
    k = min(K, len(y))
    idx = np.argsort(-s, kind="stable")[:k]
    pk = y[idx].mean()
    return dict(model=name, family=fam, origin=o, seed=seed, prev=prev, pk=pk, lift=pk / prev if prev > 0 else np.nan,
                pr_auc=average_precision_score(y, s), auc=roc_auc_score(y, s) if 0 < y.sum() < len(y) else np.nan,
                ndcg=ndcg_score(y.reshape(1, -1), s.reshape(1, -1), k=k), brier=brier_score_loss(y, s) if proba else np.nan)
rows = []
t0 = time.time()
for o in test_origins:
    tr_all = DS[DS.origin <= o - H]
    te = DS[DS.origin == o]
    va_o = tr_all.origin.max()
    tr_in = DS[DS.origin <= va_o - H]
    va = DS[DS.origin == va_o]
    yte = te.y.values
    for name, f in RULES.items():
        rows.append(metrics(name, "A", o, 0, yte, np.asarray(f(te), float), False))
    for name, fam, f, grid, scale, stoch, cols in MODELS:
        cc = cols or FE
        best = grid[0]
        if len(grid) > 1:
            bs = -1.0
            for p in grid:
                m = pipe(f(0, **p), scale).fit(tr_in[cc], tr_in.y)
                a = average_precision_score(va.y, score(m, va[cc]))
                if a > bs:
                    bs, best = a, p
        for seed in (SEEDS if stoch else [0]):
            m = pipe(f(seed, **best), scale).fit(tr_all[cc], tr_all.y)
            rows.append(metrics(name, fam, o, seed, yte, score(m, te[cc]), hasattr(m, "predict_proba")))
    pd.DataFrame(rows).to_csv("/kaggle/working/partial_runs.csv", index=False); print("origin", o, "done", round(time.time() - t0), "s", flush=True)
R = pd.DataFrame(rows)
S = R.groupby(["model", "family", "origin"]).mean(numeric_only=True).reset_index()
SD = R.groupby(["model", "origin"]).pr_auc.mean().reset_index()
res = S.groupby(["model", "family"]).agg(pr_auc=("pr_auc", "mean"), pr_auc_sd_origins=("pr_auc", "std"), auc=("auc", "mean"),
      brier=("brier", "mean"), prec_at_50=("pk", "mean"), lift_at_50=("lift", "mean"), ndcg_at_50=("ndcg", "mean"), prevalence=("prev", "mean")).reset_index()
res = res.sort_values("pr_auc", ascending=False)
print("\nRESULTS: horizon 2, test origins", test_origins, "K =", K)
print(res.round(3).to_string(index=False))
print("\nBEST OF EACH FAMILY (PR-AUC)")
print(res.groupby("family").head(1).sort_values("family").round(3)[["family", "model", "pr_auc", "prec_at_50", "ndcg_at_50", "auc"]].to_string(index=False))
R.to_csv("/kaggle/working/results_h2_all_runs.csv", index=False)
res.to_csv("/kaggle/working/results_h2_summary.csv", index=False)
print("elapsed s", round(time.time() - t0))

