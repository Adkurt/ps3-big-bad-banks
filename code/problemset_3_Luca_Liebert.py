from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import statsmodels.formula.api as smf

# Paths relative to the script directory (works on any machine)
BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "macro_workfile.dta"
if not DATA_PATH.exists():
    DATA_PATH = BASE_DIR / "Daten" / "macro_workfile.dta"
if not DATA_PATH.exists():
    DATA_PATH = BASE_DIR.parent / "data" / "macro_workfile.dta"   # repository structure
OUT_DIR = BASE_DIR

# Load and clean panel dataset
df = pd.read_stata(DATA_PATH).dropna(
    subset=["statefip", "wrkyr", "_intra", "gini", "branch_reform"]
).copy()
df["statefip"] = df["statefip"].astype(int).astype(str)
df["wrkyr"] = df["wrkyr"].astype(int)
df["branch_reform"] = df["branch_reform"].astype(int)

# Construct inequality outcome measures
g = df["gini"].astype(float).clip(1e-5, 1.0 - 1e-5)
df["log_gini"] = np.log(g)
df["logit_gini"] = np.log(g / (1.0 - g))
if "theil" in df.columns:
    df["log_theil"] = np.log(df["theil"].astype(float).clip(lower=1e-5))

# 1. Table II Replication: Main DiD regressions (clustered SE by state)
controls = [
    c
    for c in [
        "gsp_pc_growth",
        "prop_blacks",
        "prop_dropouts",
        "prop_female_headed",
        "unemploymentrate",
    ]
    if c in df.columns
]

lines = ["=== TABLE II SUMMARY (CLUSTERED BY STATE) ==="]
for y in [c for c in ["logit_gini", "log_gini", "log_theil"] if c in df.columns]:
    sub = df.dropna(subset=[y]).copy()
    m1 = smf.ols(f"{y} ~ _intra + C(statefip) + C(wrkyr)", data=sub).fit(
        cov_type="cluster", cov_kwds={"groups": sub["statefip"]}
    )
    lines.append(
        f"{y} | Baseline FE | N={int(m1.nobs)} | R2={m1.rsquared:.4f} | "
        f"coef={m1.params['_intra']:.5f} | se={m1.bse['_intra']:.5f} | p={m1.pvalues['_intra']:.4f}"
    )
    if controls:
        sub2 = sub.dropna(subset=controls).copy()
        m2 = smf.ols(
            f"{y} ~ _intra + " + " + ".join(controls) + " + C(statefip) + C(wrkyr)",
            data=sub2,
        ).fit(cov_type="cluster", cov_kwds={"groups": sub2["statefip"]})
        lines.append(
            f"{y} | Controls+FE | N={int(m2.nobs)} | R2={m2.rsquared:.4f} | "
            f"coef={m2.params['_intra']:.5f} | se={m2.bse['_intra']:.5f} | p={m2.pvalues['_intra']:.4f}"
        )

summary_txt = "\n".join(lines)
print(summary_txt)
with open(OUT_DIR / "table2_summary.txt", "w", encoding="utf-8") as f:
    f.write(summary_txt)

# 2. Event-Study Plots: Window [-8, +8], reference year t = -1 omitted
ev = df.copy()
ev["rel_time"] = (ev["wrkyr"] - ev["branch_reform"]).clip(-8, 8)
rel_vals = [t for t in range(-8, 9) if t != -1]

cols, cmap = [], {}
for t in rel_vals:
    cn = f"ev_m{abs(t)}" if t < 0 else f"ev_p{t}"
    ev[cn] = (ev["rel_time"] == t).astype(int)
    cols.append(cn)
    cmap[t] = cn


def plot_event_study(outcome_col, title, filename):
    fit = smf.ols(
        f"{outcome_col} ~ " + " + ".join(cols) + " + C(statefip) + C(wrkyr)",
        data=ev,
    ).fit(cov_type="cluster", cov_kwds={"groups": ev["statefip"]})

    xs = list(range(-8, 9))
    ys, los, his = [], [], []
    for t in xs:
        if t == -1:
            ys.append(0.0)
            los.append(0.0)
            his.append(0.0)
        else:
            b = float(fit.params.get(cmap[t], np.nan))
            se = float(fit.bse.get(cmap[t], np.nan))
            ys.append(b)
            los.append(b - 1.96 * se)
            his.append(b + 1.96 * se)

    ys, los, his = np.array(ys), np.array(los), np.array(his)
    plt.figure(figsize=(9, 5))
    plt.axhline(0, linestyle="--", linewidth=1)
    plt.axvline(-0.5, linestyle=":", linewidth=1.2)
    plt.errorbar(xs, ys, yerr=[ys - los, his - ys], fmt="o-", capsize=3)
    plt.title(title)
    plt.xlabel("Years Relative to Branch Deregulation (t = -1 omitted)")
    plt.ylabel("Coefficient Estimate (95% CI)")
    plt.xticks(range(-8, 9, 2))
    plt.grid(True, linestyle="--", alpha=0.35)
    plt.tight_layout()
    plt.savefig(OUT_DIR / filename, dpi=300)
    plt.close()
    print(f"Saved {filename}")


# Figure 1 in report: Log(Gini) event study
plot_event_study(
    "log_gini",
    "Dynamic Effect of Bank Branch Deregulation on Log(Gini)",
    "figure3_log_gini_event_study.png",
)

# Figure 2 in report: Logit(Gini) event study
plot_event_study(
    "logit_gini",
    "Dynamic Effect of Bank Branch Deregulation on Logit(Gini)",
    "figure3_event_study.png",
)
