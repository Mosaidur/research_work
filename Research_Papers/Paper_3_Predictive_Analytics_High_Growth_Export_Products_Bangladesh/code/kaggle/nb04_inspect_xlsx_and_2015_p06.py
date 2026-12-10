# Notebook 04: inspect the layouts that notebook 03 could not parse (xlsx years, FY2015 8-digit part, FY2018 r92_01).
import glob, os, re
import pandas as pd
fs = sorted(glob.glob("/kaggle/input/**/*.*", recursive=True))
J = "জুলাই-জুন"
want = [f for f in fs if J in os.path.basename(f) and re.match(r"(2015-16.*_06_|2017-18|2018-19|2019-20|2023-24|2025-26)", os.path.basename(f))]
for f in want:
    b = os.path.basename(f)
    xl = pd.ExcelFile(f)
    print("\n###", b[:40], "sheets:", xl.sheet_names)
    for nm in xl.sheet_names[:6]:
        df = xl.parse(nm, header=None, nrows=14)
        full = xl.parse(nm, header=None)
        print("--", nm, "dims", full.shape)
        if re.search(r"8\s*dig", nm, re.I) or len(xl.sheet_names) == 1:
            for r in df.head(12).itertuples(index=False):
                print([str(x)[:34] for x in r[:6]])
