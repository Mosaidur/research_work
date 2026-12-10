# Notebook 07 (runs after cells 1-3): richer features from country-by-product data, hierarchy and trend shape; compare old vs new feature set.
import time
import numpy as np
import pandas as pd
cl = sorted(long8.ccode.dropna().unique())
ci = {c: i for i, c in enumerate(cl)}
pi = {c: i for i, c in enumerate(codes)}
yi = {y: i for i, y in enumerate(years)}
Lg = long8[long8.ccode.notna() & long8.code.isin(pi) & (long8.usd > 0)]
M = np.zeros((len(codes), len(cl), T), dtype=np.float32)
np.add.at(M, (Lg.code.map(pi).values, Lg.ccode.map(ci).values, Lg.fy_start.map(yi).values), Lg.usd.values.astype(np.float32))
print("market array", M.shape, "codes matched", int(len(Lg)))
c6 = pd.Series(codes).str[:6].values
c4 = pd.Series(codes).str[:4].values
def grp(x, key, fn="sum"):
    return pd.Series(x).groupby(key).transform(fn).values
def extra(Va, M, t, H, bmin, gstar):
    n = len(Va)
    z = np.zeros((n, M.shape[1]))
    m0 = M[:, :, t].astype(float)
    m1 = M[:, :, t - 1].astype(float) if t >= 1 else z
    prior = M[:, :, max(0, t - 3):t].astype(float).sum(2) if t >= 1 else z
    v = Va[:, t]
    v1 = Va[:, t - 1] if t >= 1 else np.zeros(n)
    v2 = Va[:, t - 2] if t >= 2 else np.zeros(n)
    o = {}
    with np.errstate(all="ignore"):
        vm0 = m0.sum(1); vm1 = m1.sum(1)
        s0 = m0 / vm0[:, None]; s1 = m1 / vm1[:, None]
        h0 = np.nansum(s0 ** 2, axis=1); h1 = np.nansum(s1 ** 2, axis=1)
        o["mk_hhi"] = h0
        o["mk_hhi_chg"] = h0 - h1
        new = (m0 > 0) & (prior <= 0)
        o["mk_new_n"] = new.sum(1).astype(float)
        o["mk_new_share"] = (m0 * new).sum(1) / vm0
        o["mk_lost_n"] = ((m0 <= 0) & (m1 > 0)).sum(1).astype(float)
        o["mk_intensive_g"] = (m0 * (m1 > 0)).sum(1) / vm1 - 1
        ct0 = m0.sum(0); ct1 = m1.sum(0)
        cg = np.clip(np.where(ct1 > 0, ct0 / ct1 - 1, 0), -1, 3)
        o["mk_dest_growth"] = np.nansum(s1 * cg[None, :], axis=1)
        top = np.argmax(m1, axis=1)
        r = np.arange(n)
        o["mk_top_g"] = np.clip(np.where(m1[r, top] > 0, m0[r, top] / m1[r, top] - 1, np.nan), -1, 10)
        top3 = np.argsort(-m1, axis=1)[:, :3]
        a3 = np.take_along_axis(m0, top3, 1).sum(1); b3 = np.take_along_axis(m1, top3, 1).sum(1)
        o["mk_top3_g"] = np.clip(np.where(b3 > 0, a3 / b3 - 1, np.nan), -1, 10)
        lg = lambda x: np.log(np.where(x > 0, x, np.nan))
        l0, l1, l2 = lg(v), lg(v1), lg(v2)
        l3 = lg(Va[:, t - 3]) if t >= 3 else np.full(n, np.nan)
        o["g3"] = l2 - l3
        o["accel"] = (l0 - l1) - (l1 - l2)
        W = Va[:, max(0, t - 3):t + 1]
        mx = W.max(1)
        o["ratio_max3"] = np.where(mx > 0, v / mx, np.nan)
        W5 = Va[:, max(0, t - 4):t + 1]
        o["since_peak"] = (W5.shape[1] - 1 - np.argmax(W5, axis=1)).astype(float)
        mu = W5.mean(1)
        o["cv5"] = np.where(mu > 0, W5.std(1) / mu, np.nan)
        o["share_g"] = np.where(v1 > 0, (v / Va[:, t].sum()) / (v1 / Va[:, t - 1].sum()) - 1, np.nan) if t >= 1 else np.full(n, np.nan)
        p6, p6a, p6b = grp(v, c6), grp(v1, c6), grp(v2, c6)
        o["p6_g_peers"] = np.clip(np.where(p6a - v1 > 0, (p6 - v) / (p6a - v1) - 1, np.nan), -1, 10)
        o["p6_share"] = np.where(p6 > 0, v / p6, np.nan)
        o["p6_n"] = grp((v > 0).astype(float), c6)
        p4, p4a = grp(v, c4), grp(v1, c4)
        o["p4_g_peers"] = np.clip(np.where(p4a - v1 > 0, (p4 - v) / (p4a - v1) - 1, np.nan), -1, 10)
        o["rank_in_ch"] = pd.Series(v).groupby(chap).rank(pct=True).values
        if t - H >= 0:
            vb = Va[:, t - H]
            el = vb >= bmin
            hg = (el & (((v / vb) ** (1 / H) - 1) >= gstar)).astype(float)
            ela = el.astype(float)
            o["ch_hg_rate"] = np.where(grp(ela, chap) > 0, grp(hg, chap) / grp(ela, chap), np.nan)
            o["p4_hg_rate"] = np.where(grp(ela, c4) > 0, grp(hg, c4) / grp(ela, c4), np.nan)
        else:
            o["ch_hg_rate"] = np.full(n, np.nan); o["p4_hg_rate"] = np.full(n, np.nan)
    E = pd.DataFrame(o)
    E.insert(0, "code", codes)
    return E.replace([np.inf, -np.inf], np.nan)
EX = [c for c in extra(Va, M, 5, H, BMIN, GSTAR).columns if c != "code"]
parts = []
for t in range(2, T - H):
    E = extra(Va, M, t, H, BMIN, GSTAR)
    E["origin"] = years[t]
    parts.append(E)
EXALL = pd.concat(parts, ignore_index=True)
DS2 = DS.merge(EXALL, on=["code", "origin"], how="left")
FE2 = FE + EX
print("new features", len(EX), EX)
ok = True
rng = np.random.default_rng(1)
for t in range(2, T - H):
    A = extra(Va, M, t, H, BMIN, GSTAR).drop(columns="code").values.astype(float)
    V2, M2 = Va.copy(), M.copy()
    V2[:, t + 1:] = rng.random(V2[:, t + 1:].shape) * 1e9
    M2[:, :, t + 1:] = rng.random(M2[:, :, t + 1:].shape).astype(np.float32) * 1e6
    B = extra(V2, M2, t, H, BMIN, GSTAR).drop(columns="code").values.astype(float)
    ok &= bool(np.allclose(A, B, equal_nan=True))
print("LEAKAGE TEST for new features:", "PASS" if ok else "FAIL")
SEL = ["C2 Logit, all features", "D1 Ridge logit", "D2 Lasso logit", "F1 Random forest", "F3 XGBoost", "F4 LightGBM", "G2 CatBoost"]
rows2 = []
t0 = time.time()
for o in test_origins:
    tr_all = DS2[DS2.origin <= o - H]; te = DS2[DS2.origin == o]
    va_o = tr_all.origin.max(); tr_in = DS2[DS2.origin <= va_o - H]; va = DS2[DS2.origin == va_o]
    yte = te.y.values
    for name, fam, f, grid, scale, stoch, cols in MODELS:
        if name not in SEL:
            continue
        for tag, cc in (("base", FE), ("rich", FE2)):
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
                d = metrics(name, tag, o, seed, yte, score(m, te[cc]), hasattr(m, "predict_proba"))
                rows2.append(d)
    print("origin", o, "done", round(time.time() - t0), "s", flush=True)
R2 = pd.DataFrame(rows2)
S2 = R2.groupby(["model", "family", "origin"]).mean(numeric_only=True).reset_index()
T2 = S2.groupby(["model", "family"]).agg(pr_auc=("pr_auc", "mean"), auc=("auc", "mean"), prec50=("pk", "mean"), ndcg50=("ndcg", "mean")).round(3).reset_index()
print("\nFEATURE SET COMPARISON (family column = feature set; base 28+2, rich adds", len(EX), ")")
print(T2.sort_values(["model", "family"]).to_string(index=False))
pv = S2.pivot_table(index=["model", "origin"], columns="family", values="pr_auc").reset_index()
pv["diff"] = pv["rich"] - pv["base"]
print("\nPAIRED PR-AUC DIFFERENCE (rich minus base), per model: mean, origins where rich is better (of 7)")
print(pv.groupby("model")["diff"].agg(["mean", lambda s: int((s > 0).sum())]).round(4).to_string())
tr = DS2[DS2.origin <= test_origins[-1] - H]
mx = xgb.XGBClassifier(n_estimators=150, max_depth=3, learning_rate=0.08, subsample=0.8, colsample_bytree=0.8, random_state=0, n_jobs=4, eval_metric="logloss", verbosity=0).fit(tr[FE2], tr.y)
imp = pd.Series(mx.feature_importances_, index=FE2).sort_values(ascending=False).head(15).round(3)
print("\nTOP 15 XGBoost importances (rich set, last training window)")
print(imp.to_string())
R2.to_csv("/kaggle/working/results_h2_features.csv", index=False)
DS2.to_csv("/kaggle/working/train_hs8_h2_rich.csv.gz", index=False)
print("elapsed s", round(time.time() - t0))
