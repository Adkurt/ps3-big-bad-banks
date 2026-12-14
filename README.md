# Replication: Beck, Levine & Levkov (2010), "Big Bad Banks?"

Empirical Methods (UZH, HS 2026), Problem Sets 3 and 4.
Group: Bachmann Livio, Bechtiger Robin Chris, Kurti Adnan, Liebert Luca.

## Folder structure

```
data/
  macro_workfile.dta              state-year panel (49 states, 1976-2006) from the authors' replication package
code/
  make_website_data.py            PS4, Python: computes all numbers shown on the website, writes docs/data.js
  problemset_3_Luca_Liebert.py    part (c), Python: main results (Table 1, Figures 1 and 2)
  PS3_e_robustness.Rmd            part (e), R: robustness checks (Table 2, Figure 3)
docs/                             PS4 website (served with GitHub Pages)
  index.html                      the page: text, charts (Plotly) and exam questions
  data.js                         results used by the page, created by make_website_data.py
  usa_map.js                      US state shapes for the map (from the sane-topojson package used by Plotly)
```

## How to run

All scripts read `data/macro_workfile.dta` with a path relative to the `code/` folder
and are independent of each other, so they can be run in any order.

- Part (c): `python code/problemset_3_Luca_Liebert.py`
  Prints Table 1 and saves the two event-study figures in `code/`.
  Python packages: numpy, pandas, matplotlib, statsmodels
- Part (e): open `code/PS3_e_robustness.Rmd` in RStudio and run all chunks (or knit it).
  R packages: haven, lmtest, sandwich, modelsummary
- Website (PS4): `python code/make_website_data.py` recreates `docs/data.js`.
  Python packages: numpy, pandas, scipy. The page itself is static HTML and needs no build step:
  open `docs/index.html` in a browser, or see the live version on GitHub Pages
  (Settings > Pages > Deploy from branch `main`, folder `/docs`).

## Data source

The data come from the authors' replication package (their code is not included here):
Beck, T., Levine, R. and Levkov, A. (2010), DataverseNL, https://doi.org/10.34894/B1K9OU
