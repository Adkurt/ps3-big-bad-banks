# Problem Set 4: computes all numbers shown on the website and writes docs/data.js
# Run from the repository root:  python code/make_website_data.py
# Packages: numpy, pandas, scipy

import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
df = pd.read_stata(ROOT / "data" / "macro_workfile.dta")

# outcomes (one zero value in p10, set to 1 as in the authors' code)
df.loc[df.p10 == 0, "p10"] = 1
df["log_gini"] = np.log(df.gini)
df["log_theil"] = np.log(df.theil)
df["log_9010"] = np.log(df.p90 / df.p10)
df["log_7525"] = np.log(df.p75 / df.p25)
df["st"] = df.statefip.astype(int)
df["yr"] = df.wrkyr.astype(int)

controls = ["gsp_pc_growth", "prop_blacks", "prop_dropouts", "prop_female_headed", "unemploymentrate"]
measures = ["log_gini", "log_theil", "log_9010", "log_7525"]


def twfe(d, y, xs):
    """OLS with state and year fixed effects, standard errors clustered by state."""
    d = d.dropna(subset=[y] + xs)
    X = pd.concat([d[xs].astype(float),
                   pd.get_dummies(d.st, prefix="s", drop_first=True, dtype=float),
                   pd.get_dummies(d.yr, prefix="y", drop_first=True, dtype=float)], axis=1)
    X.insert(0, "const", 1.0)
    Xv, yv = X.values, d[y].values
    XtXi = np.linalg.pinv(Xv.T @ Xv)
    b = XtXi @ Xv.T @ yv
    e = yv - Xv @ b
    N, K = Xv.shape
    g = d.st.values
    G = len(np.unique(g))
    meat = np.zeros((K, K))
    for s in np.unique(g):
        u = Xv[g == s].T @ e[g == s]
        meat += np.outer(u, u)
    V = XtXi @ meat @ XtXi * G / (G - 1) * (N - 1) / (N - K)   # same correction as vcovCL in R
    se = np.sqrt(np.diag(V))
    p = 2 * stats.t.sf(np.abs(b / se), N - K)
    return pd.DataFrame({"b": b, "se": se, "p": p}, index=X.columns), N


samples = {"all": df, "late": df[df.branch_reform >= 1976]}   # late = without the 12 early states

# table: average effect
table = []
for sn, d in samples.items():
    for m in measures:
        for c in [False, True]:
            r, N = twfe(d, m, ["_intra"] + (controls if c else []))
            table.append(dict(sample=sn, measure=m, controls=c, b=round(r.loc["_intra", "b"], 5),
                              se=round(r.loc["_intra", "se"], 5), p=round(r.loc["_intra", "p"], 5), N=int(N)))

# event study: years relative to the reform, binned at -10 and +15, reference = reform year
ks = [k for k in range(-10, 16) if k != 0]
es = []
for sn, d in samples.items():
    d = d.copy()
    rel = (d.yr - d.branch_reform).clip(-10, 15)
    names = []
    for k in ks:
        nm = f"k{k}".replace("-", "m")
        d[nm] = (rel == k).astype(float)
        names.append(nm)
    for m in measures:
        r, _ = twfe(d, m, names)
        for k, nm in zip(ks, names):
            b, se = r.loc[nm, "b"], r.loc[nm, "se"]
            es.append(dict(sample=sn, measure=m, k=k, b=round(b, 5),
                           lo=round(b - 1.96 * se, 5), hi=round(b + 1.96 * se, 5)))

# state series for the explorer
fips = {1: "Alabama", 2: "Alaska", 4: "Arizona", 5: "Arkansas", 6: "California", 8: "Colorado", 9: "Connecticut",
        10: "Delaware", 11: "District of Columbia", 12: "Florida", 13: "Georgia", 15: "Hawaii", 16: "Idaho",
        17: "Illinois", 18: "Indiana", 19: "Iowa", 20: "Kansas", 21: "Kentucky", 22: "Louisiana", 23: "Maine",
        24: "Maryland", 25: "Massachusetts", 26: "Michigan", 27: "Minnesota", 28: "Mississippi", 29: "Missouri",
        30: "Montana", 31: "Nebraska", 32: "Nevada", 33: "New Hampshire", 34: "New Jersey", 35: "New Mexico",
        36: "New York", 37: "North Carolina", 38: "North Dakota", 39: "Ohio", 40: "Oklahoma", 41: "Oregon",
        42: "Pennsylvania", 44: "Rhode Island", 45: "South Carolina", 46: "South Dakota", 47: "Tennessee",
        48: "Texas", 49: "Utah", 50: "Vermont", 51: "Virginia", 53: "Washington", 54: "West Virginia",
        55: "Wisconsin", 56: "Wyoming"}
states = []
for s in sorted(df.st.unique()):
    d = df[df.st == s].sort_values("yr")
    states.append(dict(fips=int(s), name=fips[s], reform=int(d.branch_reform.iloc[0]),
                       gini=[round(float(v), 4) for v in d.gini], theil=[round(float(v), 4) for v in d.theil]))

out = dict(years=[int(y) for y in sorted(df.yr.unique())], states=states,
           avg_gini=[round(float(v), 4) for v in df.groupby("yr").gini.mean()],
           table=table, es=es)

(ROOT / "docs").mkdir(exist_ok=True)
(ROOT / "docs" / "data.js").write_text("window.DATA = " + json.dumps(out, separators=(",", ":")) + ";\n")
print(pd.DataFrame(table).round(4).to_string())
