# Notebook 09 (runs after nb05; uses Va, codes, years, T, DS): HS-8 code continuity and edition-change check.
import numpy as np
import pandas as pd
yrs = list(years)
pre6 = pd.Series(codes).str[:6].values
pre4 = pd.Series(codes).str[:4].values
first_i = np.array([int(np.argmax(r > 0)) for r in Va])
last_i = np.array([T - 1 - int(np.argmax(r[::-1] > 0)) for r in Va])
rows = []
for j in range(1, T):
    born = first_i == j
    died = last_i == j - 1
    bv = Va[born, j].sum() / Va[:, j].sum()
    dv = Va[died, j - 1].sum() / Va[:, j - 1].sum()
    s6, s4 = set(pre6[died]), set(pre4[died])
    b6 = float(np.mean([p in s6 for p in pre6[born]])) if born.any() else np.nan
    b4 = float(np.mean([p in s4 for p in pre4[born]])) if born.any() else np.nan
    rows.append(dict(fy=yrs[j], present=int((Va[:, j] > 0).sum()), births=int(born.sum()), births_val_pct=round(100 * bv, 2),
                     deaths_prev=int(died.sum()), deaths_val_pct=round(100 * dv, 2), births_in_dead_6dig=round(b6, 2), births_in_dead_4dig=round(b4, 2)))
C = pd.DataFrame(rows)
print("CODE CONTINUITY BY YEAR (births = first year seen, deaths = last year seen was previous year)")
print(C.to_string(index=False))
C.to_csv("/kaggle/working/code_continuity.csv", index=False)
npos = (Va > 0).sum(axis=1)
span = last_i - first_i + 1
print("codes", len(codes), "with gaps (absent between first and last year):", int((npos < span).sum()),
      "| seen in only 1 year:", int((npos == 1).sum()), "| seen in all", T, "years:", int((npos == T).sum()))
edition = [y for y in (2012, 2017, 2022) if y in yrs]
fy_first = np.array([yrs[i] for i in first_i])
DS2 = DS.copy()
m = DS2.merge(pd.DataFrame(dict(code=codes, first_fy=fy_first)), on="code")
m["edition_birth"] = m.first_fy.isin(edition).astype(int)
m["age_bin"] = pd.cut(m.age, [2, 3, 5, 8, 20])
print("\nEDITION YEARS checked:", edition)
print("positive rate, codes first seen in an edition year vs others:")
print(m.groupby("edition_birth").agg(rows=("y", "size"), pos=("y", "sum"), rate=("y", "mean")).round(3).to_string())
print("\nPOSITIVE RATE BY AGE (years since first seen):")
print(m.groupby("age_bin", observed=True).agg(rows=("y", "size"), pos=("y", "sum"), rate=("y", "mean")).round(3).to_string())
print("\nSHARE OF POSITIVES THAT ARE EDITION-BIRTH CODES, by origin:")
print(m[m.y == 1].groupby("origin").edition_birth.mean().round(3).to_string())
excl = m[m.edition_birth == 0]
print("\nROWS without edition-birth codes:", len(excl), "of", len(m), "| prevalence", round(float(excl.y.mean()), 3), "vs", round(float(m.y.mean()), 3))
