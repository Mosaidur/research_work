# Notebook 10 (after nb05; uses Va, P, codes, chap, years, T, BMIN): why the number of HS-8 codes drops at FY2017-18.
import numpy as np
import pandas as pd
yrs = list(years)
A = Va > 0
rows = []
for j in range(1, T):
    drop = A[:, j - 1] & ~A[:, j]
    later = A[:, j + 1:].any(axis=1) if j + 1 < T else np.zeros(len(codes), bool)
    new = A[:, j] & ~A[:, j - 1]
    back = new & A[:, :j - 1].any(axis=1)
    big_prev = int((Va[:, j - 1] >= BMIN).sum())
    big_now = int((Va[:, j] >= BMIN).sum())
    rows.append(dict(fy=yrs[j], present=int(A[:, j].sum()), dropped=int(drop.sum()), dropped_val_pct=round(100 * Va[drop, j - 1].sum() / Va[:, j - 1].sum(), 3),
                     dropped_return_later=round(float(later[drop].mean()) if drop.any() else np.nan, 2), reappeared=int(back.sum()),
                     codes_ge_100k_prev=big_prev, codes_ge_100k=big_now))
print("DROPPED CODES BY YEAR (present last year, absent this year)")
print(pd.DataFrame(rows).to_string(index=False))
j16, j17 = yrs.index(2016), yrs.index(2017)
d = A[:, j16] & ~A[:, j17]
v16 = Va[d, j16]
print("\nFY2016-17 codes absent in FY2017-18:", int(d.sum()), "| value US$", round(float(v16.sum()) / 1e6, 2), "m of", round(float(Va[:, j16].sum()) / 1e9, 2), "bn")
print("their FY2016-17 value, percentiles 10/50/90/99:", [int(x) for x in np.percentile(v16, [10, 50, 90, 99])], "| count >= 100k:", int((v16 >= BMIN).sum()))
print("share present in FY2015-16:", round(float(A[d, j16 - 1].mean()), 2), "| return in a later year:", round(float(A[d, j17 + 1:].any(axis=1).mean()), 2), "| return in FY2018-19:", round(float(A[d, j17 + 1].mean()), 2))
print("top chapters among them:", pd.Series(chap[d]).value_counts().head(8).to_dict())
q = P.groupby("fy_start").value_usd.agg(n="size", min="min", p01=lambda s: s.quantile(0.01), p10=lambda s: s.quantile(0.10), median="median").round(0)
print("\nSMALLEST LISTED VALUES PER YEAR (US$) - a cutoff would show as a jump in min/p01")
print(q.to_string())
c = (P.groupby("fy_start").value_usd.apply(lambda s: int((s < 1000).sum())))
print("\nrows with value below US$1,000 per year:", c.to_dict())
