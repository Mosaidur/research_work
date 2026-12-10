# Notebook 13 (stage R0): panel and leakage checks for base and rich feature sets, using kernel globals from cells 1-3 (+ nb07 for rich).
import numpy as np
import pandas as pd
need = ["Va", "NMa", "TSa", "feats", "build", "codes", "years", "T", "H", "BMIN", "GSTAR", "DS", "chap"]
print("missing globals:", [n for n in need if n not in globals()])
print("rich globals present:", {n: (n in globals()) for n in ["extra", "M", "EX", "c6", "c4"]})
print("panel", Va.shape, "years", years[0], "-", years[-1], "| totals bn:", [round(x / 1e9, 2) for x in Va.sum(0)])
print("label rule BMIN", BMIN, "GSTAR", GSTAR, "H", H)
b = DS.groupby("origin").agg(n=("y", "size"), pos=("y", "sum"), prev=("y", "mean")).round(3)
print(b.T.to_string())
print("rows", len(DS), "overall prevalence", round(DS.y.mean(), 4), "| duplicate (code,origin):", int(DS.duplicated(["code", "origin"]).sum()))
print("NaN share in base features (top 6):")
FE0 = [c for c in DS.columns if c not in ("code", "chapter", "origin", "y", "cagr_fwd")]
print(DS[FE0].isna().mean().sort_values(ascending=False).head(6).round(3).to_string())
ok = True
rng = np.random.default_rng(5)
for t in range(2, T - H):
    A = feats(Va, NMa, TSa, t, H).values.astype(float)
    V2, N2, T2 = Va.copy(), NMa.copy(), TSa.copy()
    V2[:, t + 1:] = rng.random(V2[:, t + 1:].shape) * 1e9
    N2[:, t + 1:] = 99
    T2[:, t + 1:] = 0.5
    ok &= bool(np.allclose(A, feats(V2, N2, T2, t, H).values.astype(float), equal_nan=True))
print("LEAKAGE base features:", "PASS" if ok else "FAIL")
oklab = True
for o in DS.origin.unique():
    t = years.index(o)
    d = DS[DS.origin == o]
    r = d.set_index("code")
    ix = pd.Series(range(len(codes)), index=codes)[r.index].values
    y2 = ((Va[ix, t] >= BMIN) & ((Va[ix, t + H] / Va[ix, t]) ** (1 / H) - 1 >= GSTAR) & (Va[ix, t + 1:t + H + 1] >= Va[ix, t][:, None]).all(1)).astype(int)
    oklab &= bool((y2 == r.y.values).all())
print("LABEL recomputed independently from raw values:", "PASS" if oklab else "FAIL")
if all(n in globals() for n in ["extra", "M", "EX"]):
    ok2 = True
    for t in range(2, T - H):
        A = extra(Va, M, t, H, BMIN, GSTAR).drop(columns="code").values.astype(float)
        V2, M2 = Va.copy(), M.copy()
        V2[:, t + 1:] = rng.random(V2[:, t + 1:].shape) * 1e9
        M2[:, :, t + 1:] = rng.random(M2[:, :, t + 1:].shape).astype(np.float32) * 1e6
        ok2 &= bool(np.allclose(A, extra(V2, M2, t, H, BMIN, GSTAR).drop(columns="code").values.astype(float), equal_nan=True))
    print("LEAKAGE rich features:", "PASS" if ok2 else "FAIL", "| n rich", len(EX))
else:
    print("rich features not in kernel: run nb07 up to the leakage test first")
