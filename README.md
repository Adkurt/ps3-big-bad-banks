# Replication: Beck, Levine & Levkov (2010), "Big Bad Banks?"

Empirical Methods (UZH, HS 2026), Problem Set 3.
Group: Bachmann Livio, Bechtiger Robin Chris, Kurti Adnan, Liebert Luca.

## Folder structure

```
data/
  macro_workfile.dta              state-year panel (49 states, 1976-2006) from the authors' replication package
code/
  problemset_3_Luca_Liebert.py    part (c), Python: main results (Table 1, Figures 1 and 2)
  PS3_e_robustness.Rmd            part (e), R: robustness checks (Table 2, Figure 3)
```

## How to run

Both scripts read `data/macro_workfile.dta` with a path relative to the `code/` folder
and are independent of each other, so they can be run in any order.

- Part (c): `python code/problemset_3_Luca_Liebert.py`
  Prints Table 1 and saves the two event-study figures in `code/`.
  Python packages: numpy, pandas, matplotlib, statsmodels
- Part (e): open `code/PS3_e_robustness.Rmd` in RStudio and run all chunks (or knit it).
  R packages: haven, lmtest, sandwich, modelsummary

## Data source

The data come from the authors' replication package (their code is not included here):
Beck, T., Levine, R. and Levkov, A. (2010), DataverseNL, https://doi.org/10.34894/B1K9OU
