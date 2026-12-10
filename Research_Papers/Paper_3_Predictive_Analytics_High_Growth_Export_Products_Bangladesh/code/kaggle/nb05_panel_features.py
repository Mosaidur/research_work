# Notebook 05 (runs after the parser cell): HS-8 panel, Table 1, features at each origin, labels, leakage tests.
import numpy as np
import pandas as pd
P = out[8].copy()
P = P[P.value_usd > 0].copy()
years = sorted(P.fy_start.unique())
def piv(col, agg):
    return P.pivot_table(index="code", columns="fy_start", values=col, aggfunc=agg).reindex(columns=years)
V = piv("value_usd", "sum").fillna(0.0)
NM = piv("n_markets", "sum").fillna(0.0)
TS = piv("top_market_share", "max")
codes = V.index.values
chap = pd.Series(codes).str[:2].values
Va, NMa, TSa = V.values, NM.values, TS.values
T = len(years)
tot = Va.sum(axis=0)
first = np.array([years[int(np.argmax(r > 0))] for r in Va])
last = np.array([years[T - 1 - int(np.argmax(r[::-1] > 0))] for r in Va])
rows = []
for j, y in enumerate(years):
    v = Va[:, j]; pos = v > 0
    sh = v[pos] / tot[j]
    ch = pd.Series(v).groupby(chap).sum().sort_values(ascending=False)
    rows.append(dict(fy=y, total_bn=round(tot[j] / 1e9, 2), n_products=int(pos.sum()), hhi=round(float((sh ** 2).sum()), 4),
                     top10_share=round(float(np.sort(sh)[::-1][:10].sum()), 3), top_chapter=ch.index[0],
                     top_chapter_share=round(float(ch.iloc[0] / tot[j]), 3), median_usd=int(np.median(v[pos])),
                     births=int((first == y).sum()), deaths=int(((last == y) & (y < years[-1])).sum())))
D = pd.DataFrame(rows)
print("TABLE 1 (HS-8 panel)")
print(D.to_string(index=False))
D.to_csv("/kaggle/working/table1_descriptives.csv", index=False)
V.reset_index().to_csv("/kaggle/working/hs8_value_panel.csv.gz", index=False)
BMIN, GSTAR = 1e5, 0.20
TOPCH = list(pd.Series(Va[:, :3].sum(axis=1)).groupby(chap).sum().sort_values(ascending=False).index[:12])
def feats(Va, NMa, TSa, t, H):
    n = len(Va)
    v = Va[:, t]
    def lagv(k):
        return Va[:, t - k] if t - k >= 0 else np.zeros(n)
    with np.errstate(all="ignore"):
        lg = lambda x: np.log(np.where(x > 0, x, np.nan))
        lv, l1, l2, l3 = lg(v), lg(lagv(1)), lg(lagv(2)), lg(lagv(3))
        g1, g2, g3 = lv - l1, l1 - l2, l2 - l3
        cagr3 = np.exp((lv - l3) / 3) - 1
        G = np.vstack([g1, g2, g3])
        ng = np.sum(~np.isnan(G), axis=0)
        vol = np.where(ng >= 2, np.nanstd(G, axis=0), np.nan)
        X = np.array([0.0, 1.0, 2.0, 3.0])
        Lm = np.vstack([l3, l2, l1, lv]).T
        m = ~np.isnan(Lm)
        cnt = m.sum(axis=1)
        xm = np.where(m, X, 0).sum(axis=1) / np.maximum(cnt, 1)
        ym = np.where(m, np.nan_to_num(Lm), 0).sum(axis=1) / np.maximum(cnt, 1)
        cov = np.where(m, (X - xm[:, None]) * (np.nan_to_num(Lm) - ym[:, None]), 0).sum(axis=1)
        var = np.where(m, (X - xm[:, None]) ** 2, 0).sum(axis=1)
        slope = np.where((cnt >= 3) & (var > 0), cov / np.where(var > 0, var, 1), np.nan)
        tot_t = Va[:, t].sum()
        share = v / tot_t
        rank_pct = pd.Series(v).rank(pct=True).values
        nm = NMa[:, t]
        nm1 = NMa[:, t - 1] if t >= 1 else np.zeros(n)
        hist = Va[:, :t + 1] > 0
        first_idx = np.where(hist.any(axis=1), hist.argmax(axis=1), t)
        age = t - first_idx + 1
        npos5 = hist[:, max(0, t - 4):].sum(axis=1)
        chs = pd.Series(v).groupby(chap).transform("sum").values
        chs1 = pd.Series(lagv(1)).groupby(chap).transform("sum").values
        ch_growth = np.where(chs1 > 0, chs / chs1 - 1, np.nan)
        tot1 = lagv(1).sum()
        macro = tot_t / tot1 - 1 if tot1 > 0 else np.nan
        if t - H >= 0:
            v0 = Va[:, t - H]
            okp = np.ones(n, bool)
            for k in range(1, H + 1):
                okp &= Va[:, t - H + k] >= v0
            prev_hg = ((v0 >= BMIN) & ((v / v0) ** (1 / H) - 1 >= GSTAR) & okp).astype(float)
        else:
            prev_hg = np.zeros(n)
    F = pd.DataFrame(dict(lv=lv, g1=g1, g2=g2, cagr3=np.clip(cagr3, -1, 10), vol=vol, slope=slope, share=share, rank_pct=rank_pct,
                          n_markets=nm, d_markets=nm - nm1, top_share=TSa[:, t], age=age, npos5=npos5, ch_growth=ch_growth,
                          macro=np.full(n, macro), prev_hg=prev_hg))
    for c in TOPCH:
        F["ch_" + c] = (chap == c).astype(float)
    return F
def label(Va, t, h):
    v0, vh = Va[:, t], Va[:, t + h]
    with np.errstate(all="ignore"):
        cagr = (vh / v0) ** (1 / h) - 1
    ok = np.ones(len(v0), bool)
    for k in range(1, h + 1):
        ok &= Va[:, t + k] >= v0
    return ((v0 >= BMIN) & (cagr >= GSTAR) & ok).astype(int), cagr
def build(h):
    parts = []
    for t in range(2, T - h):
        F = feats(Va, NMa, TSa, t, h)
        y, cagr = label(Va, t, h)
        elig = (Va[:, t] >= BMIN) & (F.age.values >= 3) & (Va[:, t - 1] > 0)
        F.insert(0, "code", codes); F.insert(1, "chapter", chap); F.insert(2, "origin", years[t])
        F["y"] = y; F["cagr_fwd"] = cagr
        parts.append(F[elig])
    return pd.concat(parts, ignore_index=True)
H = 2
DS = build(H)
FEATS = [c for c in DS.columns if c not in ("code", "chapter", "origin", "y", "cagr_fwd")]
bal = DS.groupby("origin").agg(n=("y", "size"), pos=("y", "sum"), prevalence=("y", "mean")).round(3)
print("\nCLASS BALANCE, horizon", H, "B_min", BMIN, "g*", GSTAR)
print(bal.to_string())
ok_all = True
rng = np.random.default_rng(0)
for t in range(2, T - H):
    A = feats(Va, NMa, TSa, t, H)
    V2, N2, T2 = Va.copy(), NMa.copy(), TSa.copy()
    if t + 1 < T:
        V2[:, t + 1:] = rng.random(V2[:, t + 1:].shape) * 1e9; N2[:, t + 1:] = 99; T2[:, t + 1:] = 0.5
    B = feats(V2, N2, T2, t, H)
    same = bool(np.allclose(A.values.astype(float), B.values.astype(float), equal_nan=True))
    ok_all &= same
print("\nLEAKAGE TEST (features unchanged when all data after the origin is replaced):", "PASS" if ok_all else "FAIL")
print("features:", len(FEATS), FEATS)
print("rows", len(DS), "origins", sorted(DS.origin.unique()))
DS.to_csv("/kaggle/working/train_hs8_h2.csv.gz", index=False)
