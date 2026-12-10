# Notebook 19 (R2): classical time-series baselines. Each product's own log-value history up to the origin is extended 2 years;
# the forecast growth rate is the ranking score. Compared with the label at the same test origins (2017-2023) and the same eligible products as R1.
import time, warnings
import numpy as np
import pandas as pd
warnings.filterwarnings("ignore")
from sklearn.metrics import roc_auc_score, average_precision_score as AP
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.arima.model import ARIMA
T = len(years)
pi = {c: i for i, c in enumerate(codes)}
t0 = time.time()
rows, fails = [], {"drift": 0, "ets": 0, "arima": 0}
tot = 0
for o in origins:
    t = list(years).index(o)
    idx = W[o].index
    y = Y[o]
    sc = {"drift_all": [], "drift3": [], "ets_damped": [], "arima110": []}
    for c in idx:
        s = Va[pi[c], :t + 1].astype(float)
        nz = np.nonzero(s > 0)[0]
        s = s[nz[0]:] if len(nz) else s
        l = np.log(np.maximum(s, 1.0))
        tot += 1
        sc["drift_all"].append((l[-1] - l[0]) / max(1, len(l) - 1))
        sc["drift3"].append((l[-1] - l[-4]) / 3 if len(l) >= 4 else np.nan)
        try:
            f = ExponentialSmoothing(l, trend="add", damped_trend=True, initialization_method="estimated").fit()
            sc["ets_damped"].append((f.forecast(2)[-1] - l[-1]) / 2)
        except Exception:
            fails["ets"] += 1
            sc["ets_damped"].append(np.nan)
        try:
            f = ARIMA(l, order=(1, 1, 0), trend="t").fit()
            sc["arima110"].append((f.forecast(2)[-1] - l[-1]) / 2)
        except Exception:
            fails["arima"] += 1
            sc["arima110"].append(np.nan)
    for k, v in sc.items():
        v = np.array(v, float)
        ok = ~np.isnan(v)
        v2 = np.where(ok, v, np.nanmedian(v))
        rows.append(dict(model=k, origin=o, n=len(y), nan_share=1 - ok.mean(), lift=AP(y, v2) / y.mean(), auc=roc_auc_score(y, v2), p50=y[np.argsort(-v2, kind="stable")[:50]].mean() / y.mean()))
    print("origin", o, "done", round(time.time() - t0), "s")
R2 = pd.DataFrame(rows)
R2.to_csv("/kaggle/working/r2_timeseries_runs.csv", index=False)
print("\nR2: classical time-series models, mean over", len(origins), "test origins")
print(R2.groupby("model")[["lift", "auc", "p50", "nan_share"]].mean().round(3).to_string())
print("\nlift by origin")
print(R2.pivot(index="origin", columns="model", values="lift").round(2).to_string())
print("fit failures (count of fits):", fails, "of", tot, "series-origin pairs")
print("reference: A2 rule 1.008, ridge rich 1.159, CatBoost rich 1.155-1.161; shuffle ~1.026")
print("elapsed s", round(time.time() - t0))
