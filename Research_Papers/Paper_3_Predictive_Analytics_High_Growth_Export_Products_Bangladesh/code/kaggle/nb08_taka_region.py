# Notebook 08 (runs after cells 1-4 and nb07): Taka values, exchange-rate feature, destination-region features, Taka-label robustness.
import time
import numpy as np
import pandas as pd
FXD = {2011: 78.0075, 2012: 79.9829, 2013: 77.8723, 2014: 77.7942, 2015: 78.2075, 2016: 79.4528, 2017: 81.9519, 2018: 83.9599,
       2019: 84.6625, 2020: 84.9776, 2021: 88.4146, 2022: 99.0275, 2023: 110.9566, 2024: 118.7622, 2025: 121.9208}
fx = np.array([FXD[y] for y in years])
Vt = Va * fx[None, :]
pd.DataFrame(Vt, index=codes, columns=years).reset_index().rename(columns={"index": "code"}).to_csv("/kaggle/working/hs8_value_taka_panel.csv.gz", index=False)
EU = set("AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE".split())
ASIA = set("IN CN JP KR TW HK SG MY TH VN ID PH LK NP PK MM KH LA MN BT MV AF MO KP BN TL".split())
MENA = set("AE SA KW QA BH OM JO LB IL IR IQ TR EG MA TN DZ LY SY YE PS".split())
def region(c):
    if c in EU: return "EU"
    if c == "GB": return "UK"
    if c == "US": return "US"
    if c == "CA": return "CA"
    if c in ASIA: return "ASIA"
    if c in MENA: return "MENA"
    return "OTH"
RG = ["EU", "UK", "US", "CA", "ASIA", "MENA", "OTH"]
reg_of = np.array([RG.index(region(c)) for c in cl])
tot_c = M.sum(axis=(0, 2))
unm = pd.Series(tot_c, index=cl)[[region(c) == "OTH" for c in cl]].sort_values(ascending=False)
print("REGION CHECK: share of all exports by region")
print(pd.Series({r: float(tot_c[reg_of == i].sum() / tot_c.sum()) for i, r in enumerate(RG)}).round(3).to_string())
print("largest codes mapped to OTH (check):", [(c, round(float(v / tot_c.sum()), 4)) for c, v in unm.head(12).items()])
def regfeat(M, Va, t):
    n = len(Va)
    m0 = M[:, :, t].astype(float)
    m1 = M[:, :, t - 1].astype(float) if t >= 1 else np.zeros_like(m0)
    o = {}
    with np.errstate(all="ignore"):
        v0 = m0.sum(1); v1 = m1.sum(1)
        for i, r in enumerate(RG):
            a = m0[:, reg_of == i].sum(1); b = m1[:, reg_of == i].sum(1)
            o["rg_sh_" + r] = a / v0
            o["rg_g_" + r] = np.clip(np.where(b > 0, a / b - 1, np.nan), -1, 10)
    E = pd.DataFrame(o)
    E.insert(0, "code", codes)
    return E.replace([np.inf, -np.inf], np.nan)
RX = [c for c in regfeat(M, Va, 5).columns if c != "code"]
parts = []
for t in range(2, T - H):
    E = regfeat(M, Va, t)
    E["origin"] = years[t]
    E["fx_chg"] = fx[t] / fx[t - 1] - 1
    v0 = Va[:, t]
    cg = []
    parts.append(E)
RGALL = pd.concat(parts, ignore_index=True)
ytk = []
for t in range(2, T - H):
    v0 = Va[:, t]; a = Vt[:, t]; b = Vt[:, t + H]
    with np.errstate(all="ignore"):
        cagr = (b / a) ** (1 / H) - 1
    ok = np.ones(len(v0), bool)
    for k in range(1, H + 1):
        ok &= Vt[:, t + k] >= a
    ytk.append(pd.DataFrame({"code": codes, "origin": years[t], "y_taka": ((v0 >= BMIN) & (cagr >= GSTAR) & ok).astype(int)}))
YT = pd.concat(ytk, ignore_index=True)
DS3 = DS2.merge(RGALL, on=["code", "origin"], how="left").merge(YT, on=["code", "origin"], how="left")
RX2 = RX + ["fx_chg"]
FE3 = FE2 + RX2
print("new columns:", len(RX2), RX2)
ok = True
rng = np.random.default_rng(2)
for t in range(2, T - H):
    A = regfeat(M, Va, t).drop(columns="code").values.astype(float)
    M2 = M.copy(); M2[:, :, t + 1:] = rng.random(M2[:, :, t + 1:].shape).astype(np.float32) * 1e6
    B = regfeat(M2, Va, t).drop(columns="code").values.astype(float)
    ok &= bool(np.allclose(A, B, equal_nan=True))
print("LEAKAGE TEST for region features:", "PASS" if ok else "FAIL")
cmp = DS3.groupby("origin").apply(lambda d: pd.Series({"n": len(d), "prev_usd": d.y.mean(), "prev_taka": d.y_taka.mean(),
        "both": int(((d.y == 1) & (d.y_taka == 1)).sum()), "usd_only": int(((d.y == 1) & (d.y_taka == 0)).sum()), "taka_only": int(((d.y == 0) & (d.y_taka == 1)).sum())})).round(3)
print("\nUS$ LABEL VS TAKA LABEL")
print(cmp.to_string())
SEL = ["C2 Logit, all features", "D1 Ridge logit", "D2 Lasso logit", "F3 XGBoost", "F4 LightGBM", "G2 CatBoost"]
def run(cols, ycol, tag):
    out = []
    for o in test_origins:
        tr_all = DS3[DS3.origin <= o - H]; te = DS3[DS3.origin == o]
        va_o = tr_all.origin.max(); tr_in = DS3[DS3.origin <= va_o - H]; va = DS3[DS3.origin == va_o]
        for name, fam, f, grid, scale, stoch, cc0 in MODELS:
            if name not in SEL:
                continue
            best = grid[0]
            if len(grid) > 1:
                bs = -1.0
                for p in grid:
                    m = pipe(f(0, **p), scale).fit(tr_in[cols], tr_in[ycol])
                    a = average_precision_score(va[ycol], score(m, va[cols]))
                    if a > bs:
                        bs, best = a, p
            for seed in (SEEDS if stoch else [0]):
                m = pipe(f(seed, **best), scale).fit(tr_all[cols], tr_all[ycol])
                out.append(metrics(name, tag, o, seed, te[ycol].values, score(m, te[cols]), hasattr(m, "predict_proba")))
    return pd.DataFrame(out)
t0 = time.time()
RR = pd.concat([run(FE2, "y", "B rich"), run(FE3, "y", "C rich+region+fx"), run(FE, "y_taka", "D Taka label (base feats)")], ignore_index=True)
print("elapsed s", round(time.time() - t0))
S3 = RR.groupby(["model", "family", "origin"]).mean(numeric_only=True).reset_index()
T3 = S3.groupby(["model", "family"]).agg(pr_auc=("pr_auc", "mean"), auc=("auc", "mean"), prec50=("pk", "mean"), prevalence=("prev", "mean")).round(3).reset_index()
print("\nVARIANT COMPARISON (family = variant; D is scored against the Taka label)")
print(T3.sort_values(["model", "family"]).to_string(index=False))
pv = S3.pivot_table(index=["model", "origin"], columns="family", values="pr_auc").reset_index()
pv["C_minus_B"] = pv["C rich+region+fx"] - pv["B rich"]
print("\nPAIRED PR-AUC DIFFERENCE, region+fx minus rich only: mean, origins better (of 7)")
print(pv.groupby("model")["C_minus_B"].agg(["mean", lambda s: int((s > 0).sum())]).round(4).to_string())
tr = DS3[DS3.origin <= test_origins[-1] - H]
mx = xgb.XGBClassifier(n_estimators=150, max_depth=3, learning_rate=0.08, subsample=0.8, colsample_bytree=0.8, random_state=0, n_jobs=4, eval_metric="logloss", verbosity=0).fit(tr[FE3], tr.y)
print("\nTOP 15 XGBoost importances (all features)")
print(pd.Series(mx.feature_importances_, index=FE3).sort_values(ascending=False).head(15).round(3).to_string())
RR.to_csv("/kaggle/working/results_h2_variants.csv", index=False)
DS3.to_csv("/kaggle/working/train_hs8_h2_all.csv.gz", index=False)
