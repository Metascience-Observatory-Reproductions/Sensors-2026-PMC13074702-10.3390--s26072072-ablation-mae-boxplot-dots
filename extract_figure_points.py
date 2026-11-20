"""Read the plotted dots, boxes and axis ticks of Figure 6 out of the article PDF.

Needs PyMuPDF (`pip install pymupdf`) and the article PDF saved as
sources/10.3390--s26072072.pdf (open access, not redistributed with this repository).
Writes two CSV files that the other scripts read:

  <name>.csv   one row per plotted dot: configuration, dot number, PDF x and y (pt), the x
               position in category units (box k is at k) and the y value read off the MAE axis
  axes.csv     the y-axis ticks (PDF y and label), the x-axis ticks (PDF x), and per box the PDF
               y of Q1, median, Q3 and of both whisker ends

How it works: every dot is a filled circle (four Bezier curves, 2.3 pt wide); its centre is the
centre of its bounding box. The MAE axis is calibrated from the seven tick marks next to the
labels 0.085 ... 0.115 (least squares, largest residual printed); the category axis from the six
x tick marks. Dots are kept in the order in which the PDF draws them.

Run:  python extract_figure_points.py
"""

import csv
import re
import sys
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--s26072072.pdf"
OUT = HERE / "Sensors-2026-PMC13074702-10.3390--s26072072-ablation-mae-boxplot-dots.csv"
AXES = HERE / "axes.csv"
PAGE = 20  # Figure 6
CONFIGS = ["Full model", "w/o probability-driven attention", "w/o multi-scale period modeling",
           "w/o quantile prediction head", "w/o time-slice GCN", "w/o channel-correlation GCN"]


def main():
    if not PDF.exists():
        sys.exit(f"missing {PDF}: save the open-access article PDF there first")
    page = fitz.open(str(PDF))[PAGE - 1]
    items = [d for d in page.get_drawings(extended=True) if "rect" in d and "items" in d]
    ops = lambda d: "".join(i[0] for i in d["items"])
    plot = [d for d in items if 180 < d["rect"].x0 < 560 and 480 < d["rect"].y0 < 680]

    # y axis: short horizontal tick marks left of the axis, labelled 0.085 ... 0.115
    words = page.get_text("words")
    yt = []
    for d in plot:
        r = d["rect"]
        if d["type"] == "fs" and ops(d) == "l" and r.height == 0 and r.x0 < 195:
            lab = [w[4] for w in words if abs((w[1] + w[3]) / 2 - r.y0) < 4 and w[2] < r.x0
                   and re.fullmatch(r"0\.\d{3}", w[4])]
            yt.append((r.y0, float(lab[0])))
    yt.sort()
    ypt = np.array([t[0] for t in yt])
    val = np.array([t[1] for t in yt])
    b, a = np.polyfit(ypt, val, 1)
    print(f"MAE axis: {len(yt)} ticks, value = {a:.6f} + {b:.9f} * y_pt, "
          f"largest tick residual {np.abs(a + b * ypt - val).max():.2e}")

    # x axis: short vertical tick marks below the plot, one per box
    xt = sorted(d["rect"].x0 for d in plot if d["type"] == "fs" and ops(d) == "l"
                and d["rect"].width == 0 and d["rect"].y0 > 670)
    assert len(xt) == 6, xt
    x0, dx = xt[0], (xt[-1] - xt[0]) / 5
    print(f"category axis: 6 ticks, {dx:.4f} pt per category, residual "
          f"{max(abs(t - (x0 + k * dx)) for k, t in enumerate(xt)):.2e}")

    dots = [d for d in plot if d["type"] == "fs" and ops(d) == "cccccccc"]
    rows = []
    count = [0] * 6
    for order, d in enumerate(dots, 1):
        r = d["rect"]
        x, y = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
        k = int(round((x - x0) / dx))
        count[k] += 1
        rows.append({"box": k + 1, "Model configuration": CONFIGS[k], "dot": count[k], "draw_order": order,
                     "x_pt": f"{x:.4f}", "y_pt": f"{y:.4f}", "x_category": f"{(x - x0) / dx:.6f}",
                     "MAE": f"{a + b * y:.9f}"})
    rows.sort(key=lambda r: (r["box"], r["dot"]))
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    # boxes: filled rectangle (Q3 top, Q1 bottom), median line, whisker caps (14.4 pt wide lines)
    ax_rows = [{"kind": "y_tick", "box": "", "pt": f"{p:.4f}", "label": f"{v:.3f}"} for p, v in yt]
    ax_rows += [{"kind": "x_tick", "box": k + 1, "pt": f"{t:.4f}", "label": CONFIGS[k]} for k, t in enumerate(xt)]
    boxes = [d for d in plot if d["type"] == "f" and ops(d) == "llll"]
    boxes.sort(key=lambda d: d["rect"].x0)
    lines = [d for d in plot if d["type"] == "s" and ops(d) == "l" and d["rect"].height == 0
             and 28 < d["rect"].width < 29 and d["rect"].x0 > 200]
    caps = [d for d in plot if d["type"] == "s" and ops(d) == "l" and d["rect"].height == 0
            and 14 < d["rect"].width < 15]
    for k, bx in enumerate(boxes):
        r = bx["rect"]
        med = [m["rect"].y0 for m in lines if r.x0 - 0.01 < m["rect"].x0 < r.x0 + 0.01][0]
        cp = sorted(c["rect"].y0 for c in caps if r.x0 < c["rect"].x0 + 7.2 < r.x1)
        for kind, v in (("q3", r.y0), ("median", med), ("q1", r.y1), ("whisker_high", cp[0]), ("whisker_low", cp[-1])):
            ax_rows.append({"kind": kind, "box": k + 1, "pt": f"{v:.4f}", "label": f"{a + b * v:.9f}"})
    # significance brackets (three-segment lines from the first box to box k) and their star labels
    brackets = sorted((d for d in plot if d["type"] == "s" and ops(d) == "lll"), key=lambda d: -d["rect"].y0)
    stars = [w for w in words if set(w[4]) == {"*"} and 480 < w[1] < 570 and len(w[4]) >= 2]
    for d in brackets:
        r = d["rect"]
        k = int(round((r.x1 - x0) / dx)) + 1
        st = min(stars, key=lambda w: abs(w[3] - r.y0))
        ax_rows.append({"kind": "bracket_stars", "box": k, "pt": f"{r.y0:.4f}", "label": st[4]})
    with open(AXES, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["kind", "box", "pt", "label"])
        w.writeheader()
        w.writerows(ax_rows)
    print(f"wrote {OUT.name}: {len(rows)} dots in {len(set(r['box'] for r in rows))} boxes "
          f"(dots per box {count}); wrote {AXES.name}")


if __name__ == "__main__":
    main()
