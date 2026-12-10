# Notebook 21: base-size robustness (minimum base value US$30k, 100k, 300k, 1m), horizon 2, growth 20%, base features, ridge/LightGBM/XGBoost/CatBoost + rules.
import time, warnings
import numpy as np
import pandas as pd
warnings.filterwarnings("ignore")
from sklearn.metrics import roc_auc_score, average_precision_score as AP
T = len(years)
t0 = time.time()
rec = []
for B in (3e4, 1e5, 3e5, 1e6):
    D = mkds(Va, 2, B, 0.2, True)
    cols = [c for c in D.columns if c not in ("origin", "y")]
    for o in sorted(D.origin.unique()):
        if o < 2017:
            continue
        r = one_origin(D, cols, o, 2)
        if r is None:
            continue
        yte, sc = r
        for nm, s in sc.items():
            rec.append(dict(B=B, model=nm, origin=o, prev=yte.mean(), n=len(yte), lift=AP(yte, s) / yte.mean(), auc=roc_auc_score(yte, s)))
    print("base", B, "done", round(time.time() - t0), "s")
R = pd.DataFrame(rec)
R.to_csv("/kaggle/working/r_base_size.csv", index=False)
print("\nBase-size robustness: mean over test origins")
print(R.pivot_table(index="B", columns="model", values="lift").round(3)[["ridge", "lgbm", "xgb", "cat", "A2_g1", "A1_cagr3"]].to_string())
print("\nAUC")
print(R.pivot_table(index="B", columns="model", values="auc").round(3)[["ridge", "lgbm", "xgb", "cat", "A2_g1", "A1_cagr3"]].to_string())
print("\nprevalence, rows per origin")
print(R[R.model == "ridge"].groupby("B")[["prev", "n"]].mean().round(3).to_string())
print("elapsed s", round(time.time() - t0))
