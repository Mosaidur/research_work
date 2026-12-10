# Notebook 18 (R6 + R7): SHAP and partial dependence; ranked list for the latest origin (FY2025-26) with seed stability; top-50 stability across origins.
# Needs kernel globals: DS2, RICH, W, Y, origins, Va, NMa, TSa, M, extra, feats, years, T, H, out.
import time, warnings
import numpy as np
import pandas as pd
warnings.filterwarnings("ignore")
import lightgbm as lgb
from catboost import CatBoostClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
import shap
T = len(years)
BMIN, GSTAR = 1e5, 0.2
t0 = time.time()
X, y = DS2[RICH].values.astype(float), DS2.y.values
lg_models = [lgb.LGBMClassifier(n_estimators=150, num_leaves=8, learning_rate=0.08, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, random_state=s, n_jobs=4, verbose=-1).fit(X, y) for s in range(5)]
te = DS2[DS2.origin == 2023]
Xt = te[RICH].values.astype(float)
sv = shap.TreeExplainer(lg_models[0]).shap_values(Xt)
sv = sv[1] if isinstance(sv, list) else sv
imp = pd.DataFrame(dict(feature=RICH, mean_abs_shap=np.abs(sv).mean(0), corr_value_shap=[np.corrcoef(np.nan_to_num(Xt[:, j], nan=np.nanmedian(Xt[:, j])), sv[:, j])[0, 1] if np.std(sv[:, j]) > 0 else 0 for j in range(len(RICH))])).sort_values("mean_abs_shap", ascending=False)
imp["share_of_total"] = (imp.mean_abs_shap / imp.mean_abs_shap.sum()).round(3)
print("R6: SHAP (LightGBM, rich set, trained on all labelled origins, explained on origin 2023; 1005 rows). corr = sign of the feature-value / SHAP relation")
print(imp.head(15).round(4).to_string(index=False))
GRP = dict(size=["lv", "share", "rank_pct", "rank_in_ch", "p6_share"], momentum=["g1", "g2", "g3", "cagr3", "vol", "slope", "prev_hg", "accel", "ratio_max3", "since_peak", "cv5", "share_g", "miss_g2", "miss_cagr3"],
           market=["n_markets", "d_markets", "top_share", "mk_hhi", "mk_hhi_chg", "mk_new_n", "mk_new_share", "mk_lost_n", "mk_intensive_g", "mk_dest_growth", "mk_top_g", "mk_top3_g"],
           age=["age", "npos5"], peers=["p6_g_peers", "p6_n", "p4_g_peers", "ch_growth", "ch_hg_rate", "p4_hg_rate"], macro=["macro"])
g2 = {k: float(imp[imp.feature.isin(v)].mean_abs_shap.sum()) for k, v in GRP.items()}
g2["chapter dummies"] = float(imp[imp.feature.str.startswith("ch_") & ~imp.feature.isin(["ch_growth", "ch_hg_rate"])].mean_abs_shap.sum())
tot = sum(g2.values())
print("\nSHAP share by feature group:", {k: round(v / tot, 3) for k, v in sorted(g2.items(), key=lambda kv: -kv[1])})
print("\nPartial dependence (mean predicted probability when one feature is set to its percentile value; origin 2023 rows)")
for f in imp.feature.head(4):
    j = RICH.index(f)
    qs = np.nanpercentile(Xt[:, j], [10, 30, 50, 70, 90])
    res = []
    for q in qs:
        Z = Xt.copy()
        Z[:, j] = q
        res.append(np.mean([m.predict_proba(Z)[:, 1].mean() for m in lg_models]))
    print(f, "values", np.round(qs, 3), "-> mean prob", np.round(res, 3))
rk = {k: {} for k in ("ridge", "cat", "lgbm")}
for o in origins:
    for nm, key in (("ridge", "D1 Ridge logit | rich"), ("cat", "G2 CatBoost | rich"), ("lgbm", "F4 LightGBM | rich")):
        rk[nm][o] = W[o][key]
ens = {o: sum(rk[n][o].rank(pct=True) for n in rk) / 3 for o in origins}
prec = []
for o in origins:
    top = ens[o].sort_values(ascending=False).index[:50]
    prec.append(pd.Series(Y[o], index=W[o].index).loc[top].mean() / Y[o].mean())
print("\nTrack record: rank-average of ridge, CatBoost, LightGBM; precision@50 lift by origin", dict(zip(origins, np.round(prec, 2))), "mean", round(np.mean(prec), 3))
jac = []
for a, b in zip(origins[:-1], origins[1:]):
    sa, sb = set(ens[a].sort_values(ascending=False).index[:50]), set(ens[b].sort_values(ascending=False).index[:50])
    jac.append(len(sa & sb) / len(sa | sb))
print("Top-50 overlap (Jaccard) between consecutive origins:", np.round(jac, 2), "mean", round(np.mean(jac), 3))
for a, b in (("ridge", "cat"), ("ridge", "lgbm"), ("cat", "lgbm")):
    j = [len(set(rk[a][o].sort_values(ascending=False).index[:50]) & set(rk[b][o].sort_values(ascending=False).index[:50])) / 50 for o in origins]
    print("share of top-50 shared by", a, "and", b, ":", round(np.mean(j), 2))
t = T - 1
F = feats(Va, NMa, TSa, t, H)
F["miss_g2"] = F.g2.isna().astype(float)
F["miss_cagr3"] = F.cagr3.isna().astype(float)
E = extra(Va, M, t, H, BMIN, GSTAR)
F = pd.concat([F.reset_index(drop=True), E.drop(columns="code").reset_index(drop=True)], axis=1)
F.insert(0, "code", codes)
el = (Va[:, t] >= BMIN) & (F.age.values >= 3) & (Va[:, t - 1] > 0)
Fe = F[el].reset_index(drop=True)
Xe = Fe[RICH].values.astype(float)
rid = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(C=0.05, max_iter=3000)).fit(X, y)
sc = {"ridge": rid.predict_proba(Xe)[:, 1]}
cats = [CatBoostClassifier(iterations=150, depth=4, learning_rate=0.05, random_seed=s, verbose=0, thread_count=4).fit(X, y).predict_proba(Xe)[:, 1] for s in range(5)]
lgs = [m.predict_proba(Xe)[:, 1] for m in lg_models]
sc["cat"], sc["lgbm"] = np.mean(cats, axis=0), np.mean(lgs, axis=0)
R7 = Fe[["code"]].copy()
for k, v in sc.items():
    R7[k] = v
R7["ens_rank"] = sum(pd.Series(v).rank(pct=True).values for v in sc.values()) / 3
tops = [set(np.argsort(-v)[:50]) for v in cats + lgs]
R7["share_runs_top50"] = [sum(i in s for s in tops) / len(tops) for i in range(len(R7))]
desc = long8.groupby("code").desc.last()
R7["desc"] = R7.code.map(desc).str[:34]
R7["value_2025_musd"] = (Va[el, t] / 1e6).round(2)
R7["g1_pct"] = (np.exp(Fe.g1.values) - 1).round(2)
R7 = R7.sort_values("ens_rank", ascending=False).reset_index(drop=True)
R7.round(3).head(100).to_csv("/kaggle/working/r7_ranking_fy2025.csv", index=False)
print("\nR7: eligible products at origin FY2025-26:", len(R7), "| top 25 by rank-average of ridge, CatBoost, LightGBM (predicted: >=20% a year growth to FY2027-28, never below base)")
print(R7.head(25)[["code", "desc", "value_2025_musd", "g1_pct", "ridge", "cat", "lgbm", "share_runs_top50"]].round(3).to_string(index=False))
print("\nmean predicted probability of the top 50:", np.round(R7.head(50)[["ridge", "cat", "lgbm"]].mean().values, 3), "| all eligible:", np.round(R7[["ridge", "cat", "lgbm"]].mean().values, 3))
print("products in top 50 in all 10 seed runs:", int((R7.head(100).share_runs_top50 == 1).sum()), "| in at least half:", int((R7.share_runs_top50 >= 0.5).sum()))
print("elapsed s", round(time.time() - t0))
