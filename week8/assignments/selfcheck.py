"""
Week 8 self-check — run this first, once, and read nothing into the output.

It proves the four toolkits import, the five data files are readable, and
matplotlib can draw a scree plot on this machine. It deliberately reports
**nothing about the contents** of the files beyond their shape: the audit is
Task A, and this week the audit is most of the marks.

    python3 selfcheck.py

`python3 edalib.py` self-tests this week's new toolkit on made-up numbers.
`vizlib.py`, `geolib.py` and `dashlib.py` are Weeks 3, 5 and 7's, unchanged;
`geolib`'s own self-check looks for the Week 5 data folder, so run it there.
"""
from __future__ import annotations

import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import dashlib
import edalib
import geolib
import vizlib

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "data")
FILES = ["screening_panel.csv", "lab_batches.csv", "district_health.csv",
         "pca_five.csv", "regions.geojson"]

print(__doc__.strip().splitlines()[0])
print("-" * 70)
print(f"python {sys.version.split()[0]}  pandas {pd.__version__}  "
      f"numpy {np.__version__}  matplotlib {matplotlib.__version__}")
print(f"scikit-learn installed: {edalib.has_sklearn()}   "
      f"(Part E needs it; Parts A-D do not)")

# ---- the toolkits ------------------------------------------------------
print(f"vizlib   Week 3's      palette {vizlib.PALETTE['series']}")
print(f"geolib   Week 5's      {['breaks', 'choropleth', 'pcp']}")
print(f"dashlib  Week 7's      {['channel_conflicts', 'dashboard_grid', 'kpi_tile']}")
print(f"edalib   new this week {edalib.__all__[:6]} ... "
      f"{len(edalib.__all__)} functions")

# ---- the files are readable -------------------------------------------
for name in FILES:
    path = os.path.join(D, name)
    if not os.path.exists(path):
        raise SystemExit(f"missing: data/{name}")
    if name.endswith(".csv"):
        head = pd.read_csv(path, nrows=5)
        n = sum(1 for _ in open(path)) - 1
        cols = list(head.columns)
        shown = ", ".join(cols[:6]) + (f", ... (+{len(cols) - 6} more)"
                                       if len(cols) > 6 else "")
        print(f"{name:<22} readable, {n:>6,} rows, {len(cols):>2} columns: {shown}")
    else:
        feats = json.load(open(path))["features"]
        print(f"{name:<22} readable, {len(feats):>6,} features")

# ---- the geometry still joins the way Weeks 5-7 did -------------------
feats = geolib.read_geojson(os.path.join(D, "regions.geojson"))
codes = sorted(f["code"] for f in feats)
print(f"regions.geojson        {len(feats)} polygons, codes "
      f"{codes[0]}..{codes[-1]}, same file as Weeks 5-7")

# ---- matplotlib can draw -----------------------------------------------
five = pd.read_csv(os.path.join(D, "pca_five.csv"))
_, _, evr, _, _ = edalib.pca_fit(five[["bmi", "sbp_mmhg"]].values, standardise=True)
fig, ax = plt.subplots(figsize=(5.2, 3.0))
edalib.scree(ax, evr, target=0.95)
ax.set_title("pca_five.csv — the hand check")
out = vizlib.save_fig(fig, "_selfcheck.png",
                      note="Week 8 self-check — not a submission figure")
plt.close(fig)
print(f"matplotlib drew a scree plot and wrote {out} at 300 dpi")
print(f"pca_five.csv gives explained-variance ratios {np.round(evr, 6)} — "
      f"if that is not [0.95 0.05] something is wrong with this checkout")

print("-" * 70)
print("Toolkits import, data loads, figures export. Nothing above is a "
      "finding.\nStart with Task A: audit the three files before you believe "
      "a single column.")
