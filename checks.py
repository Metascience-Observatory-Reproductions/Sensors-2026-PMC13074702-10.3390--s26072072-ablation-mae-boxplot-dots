"""Consistency checks for Figure 6 that need no knowledge of the generator beyond the recipe.

Reads the plotted dots and box geometry read out of the PDF (extract_figure_points.py) and the
transcribed Table 5 (transcribe_table5.py). Run:  python checks.py
"""

import csv
import re
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
NAME = "Sensors-2026-PMC13074702-10.3390--s26072072-ablation-mae-boxplot-dots"
dots = list(csv.DictReader(open(HERE / f"{NAME}.csv", encoding="utf-8")))
axes = list(csv.DictReader(open(HERE / "axes.csv", encoding="utf-8")))
table5 = list(csv.DictReader(open(HERE / "table5_ablation.csv", encoding="utf-8")))
mae = np.array([[float(r["MAE"]) for r in dots if int(r["box"]) == k] for k in range(1, 7)])
xcat = np.array([[float(r["x_category"]) for r in dots if int(r["box"]) == k] for k in range(1, 7)])
names = [r["Model configuration"] for r in dots[::30]]
t5 = {r["Configuration"].replace(" (point only)", ""): r["MAE"].replace(" ", "") for r in table5}  # Table 5 adds "(point only)" to one name
t5_mean = [float(t5[n].split("±")[0]) for n in names]
t5_sd = [float(t5[n].split("±")[1]) for n in names]
MEANS = [0.089, 0.097, 0.094, 0.091, 0.093, 0.095]
z = np.random.RandomState(42).standard_normal(180).reshape(6, 30)

print("1. Dots per box against the runs the paper describes")
print(f"   dots per box: {[len(r) for r in mae]}; the Figure 6 caption and Table 5 describe 5 independent runs per configuration")

print("2. Per box, MAE = mean + sd * z with z the seed-42 standard normals 0-179 (least-squares fit of the plotted values)")
for k in range(6):
    sd, mu = np.polyfit(z[k], mae[k], 1)
    print(f"   box {k + 1} {names[k]}: mean {mu:.7f}, sd {sd:.7f}; Table 5 MAE mean {t5_mean[k]:.3f}")

print("3. Other seeds (control): seeds 0-999, MAE = recipe means + 0.0015 * standard normals, 180 dots")
ok = []
for s in range(1000):
    zz = np.random.RandomState(s).standard_normal(180).reshape(6, 30)
    gen = np.array(MEANS)[:, None] + 0.0015 * zz
    if np.abs(gen - mae).max() < 2e-7:
        ok.append(s)
print(f"   seeds that reproduce all 180 dots to 2e-7: {ok}")

print("4. Sample mean and SD of the 30 plotted values per box against Table 5 (mean ± SD)")
for k in range(6):
    m, s = mae[k].mean(), mae[k].std(ddof=1)
    print(f"   box {k + 1}: dots mean {m:.5f} (rounds to {m:.3f}; Table 5 {t5_mean[k]:.3f}), "
          f"dots SD {s:.5f} (rounds to {s:.3f}; Table 5 {t5_sd[k]:.3f})")

print("5. Box, median and whisker positions drawn in the figure against the 30 plotted values")
geo = {(r["kind"], int(r["box"])): float(r["label"]) for r in axes if r["kind"] in ("q1", "median", "q3", "whisker_low", "whisker_high")}
worst = 0.0
for k in range(6):
    v = mae[k]
    q1, med, q3 = np.percentile(v, [25, 50, 75])
    iqr = q3 - q1
    wl = v[v >= q1 - 1.5 * iqr].min()
    wh = v[v <= q3 + 1.5 * iqr].max()
    d = max(abs(geo[("q1", k + 1)] - q1), abs(geo[("median", k + 1)] - med), abs(geo[("q3", k + 1)] - q3),
            abs(geo[("whisker_low", k + 1)] - wl), abs(geo[("whisker_high", k + 1)] - wh))
    worst = max(worst, d)
    print(f"   box {k + 1}: Q1 {q1:.5f} median {med:.5f} Q3 {q3:.5f}, whiskers {wl:.5f} to {wh:.5f}; largest difference to the drawn box {d:.1e}")
print(f"   largest difference over all boxes: {worst:.1e} MAE units ({worst * 5778:.4f} pt)")

print("6. Paired t-tests of each box against the Full model (n = 30 pairs, in dot order) against the printed stars")
stars = {int(r["box"]): r["label"] for r in axes if r["kind"] == "bracket_stars"}
for k in range(1, 6):
    t, p = stats.ttest_rel(mae[0], mae[k])
    mark = "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else "ns"
    print(f"   Full model vs {names[k]}: t = {t:.2f}, p = {p:.1e} -> {mark}; figure prints {stars[k + 1]}")

print("7. Jitter of the x positions")
u_after = np.random.RandomState(42)
u_after.standard_normal(180)
ua = u_after.uniform(-0.1, 0.1, 180)
uf = np.random.RandomState(42).uniform(-0.1, 0.1, 180)
off = (xcat - np.arange(6)[:, None]).ravel()
print(f"   offsets span {off.min():.4f} to {off.max():.4f} category units; "
      f"max |offset - uniform(-0.1, 0.1) drawn after the 180 normals| = {np.abs(off - ua).max():.1e}; "
      f"drawn from a fresh seed-42 stream: {np.abs(off - uf).max():.2f}")
