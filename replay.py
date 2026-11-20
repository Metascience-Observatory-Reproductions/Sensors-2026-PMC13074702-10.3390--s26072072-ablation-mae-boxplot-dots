"""Regenerate the plotted dots of Figure 6 (box plot of MAE per ablation configuration) with NumPy only.

Reads the dots read out of the article PDF (Sensors-2026-PMC13074702-10.3390--s26072072-ablation-mae-boxplot-dots.csv,
written by extract_figure_points.py), draws the stream below and compares every dot's y value
(MAE) and x position (category units) with it. Writes compare.csv (published, generated,
diff = published - generated) and exits non-zero unless every dot is reproduced.

The published values are read off a vector figure, so they carry no printed digits. A dot counts
as reproduced when it agrees within 0.001 pt on the page (2e-7 MAE units on the y axis, 2e-5
category units on the x axis); the PDF stores coordinates as 32-bit floats, so the actual
differences are smaller (see the summary line).
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
NAME = "Sensors-2026-PMC13074702-10.3390--s26072072-ablation-mae-boxplot-dots"
TOL_Y = 2e-7   # MAE units (0.0012 pt)
TOL_X = 2e-5   # category units (0.0012 pt)

# --- the recipe -------------------------------------------------------------------------
np.random.seed(42)
MEANS = [0.089, 0.097, 0.094, 0.091, 0.093, 0.095]   # the "MAE" means of Table 5, in box order
mae = [np.random.normal(m, 0.0015, 30) for m in MEANS]             # draws 0-179 (normal stream)
xpos = [k + np.random.uniform(-0.1, 0.1, 30) for k in range(6)]    # jitter drawn straight after

rows = list(csv.DictReader(open(HERE / f"{NAME}.csv", encoding="utf-8")))
out, bad, max_y, max_x = [], 0, 0.0, 0.0
for r in rows:
    k, i = int(r["box"]) - 1, int(r["dot"]) - 1
    py, px = float(r["MAE"]), float(r["x_category"])
    gy, gx = float(mae[k][i]), float(xpos[k][i])
    dy, dx = py - gy, px - gx
    max_y, max_x = max(max_y, abs(dy)), max(max_x, abs(dx))
    bad += abs(dy) > TOL_Y or abs(dx) > TOL_X
    out.append({"box": k + 1, "Model configuration": r["Model configuration"], "dot": i + 1,
                "MAE_published": r["MAE"], "MAE_generated": repr(gy), "MAE_diff": "0" if dy == 0 else f"{dy:.2e}",
                "x_category_published": r["x_category"], "x_category_generated": repr(gx),
                "x_category_diff": "0" if dx == 0 else f"{dx:.2e}"})
with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]))
    w.writeheader()
    w.writerows(out)

n = len(rows)
print(f"largest |published - generated|: {max_y:.2e} MAE units ({max_y * 5778:.5f} pt) on y, "
      f"{max_x:.2e} category units ({max_x * 57.52:.5f} pt) on x")
print(f"{n - bad} of {n} dots reproduced (MAE and jitter position, tolerance 0.001 pt)")
sys.exit(1 if bad else 0)
