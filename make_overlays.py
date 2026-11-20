"""Overlay the generated values on Figure 6 of the article PDF.

Left: the figure as published. Right: the same crop with
  - a red ring around every dot that replay.py reproduces,
  - a black + at the generated value (y: MAE from np.random.normal(mean, 0.0015); x: box + jitter from
    np.random.uniform(-0.1, 0.1)), drawn at the dot's own position on the other axis,
  - a grey ring around every extracted dot that is not reproduced (none),
  - each box labelled with its stream positions and constants.
Also writes a close-up of one box. Needs PyMuPDF, NumPy and matplotlib; run replay.py first (it
writes compare.csv).  Writes overlays/figure_6_overlay.png and overlays/figure_6_zoom_box2.png.
"""
import csv
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = Path(__file__).resolve().parent
NAME = "Sensors-2026-PMC13074702-10.3390--s26072072-ablation-mae-boxplot-dots"
PDF = HERE / "sources" / "10.3390--s26072072.pdf"
OUT = HERE / "overlays"
ZOOM = 6  # pixels per pt
TOL_Y, TOL_X = 2e-7, 2e-5  # same tolerance as replay.py
MEANS = [0.089, 0.097, 0.094, 0.091, 0.093, 0.095]


def render(page, clip):
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]


def main():
    OUT.mkdir(exist_ok=True)
    comp = {(int(r["box"]), int(r["dot"])): r for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8"))}
    d = []
    for r in csv.DictReader(open(HERE / f"{NAME}.csv", encoding="utf-8")):
        c = comp.get((int(r["box"]), int(r["dot"])))
        d.append({"box": int(r["box"]), "x": float(r["x_pt"]), "y": float(r["y_pt"]), "mae": float(r["MAE"]),
                  "xc": float(r["x_category"]), "gen": float(c["MAE_generated"]) if c else None,
                  "genx": float(c["x_category_generated"]) if c else None,
                  "ok": bool(c) and abs(float(c["MAE_published"]) - float(c["MAE_generated"])) <= TOL_Y
                  and abs(float(c["x_category_published"]) - float(c["x_category_generated"])) <= TOL_X})
    # axis calibration of the extraction: y_pt = a + b * MAE ; x_pt = x0 + dx * category
    b, a = np.polyfit([r["mae"] for r in d], [r["y"] for r in d], 1)
    bx, ax0 = np.polyfit([r["xc"] for r in d], [r["x"] for r in d], 1)
    for r in d:
        r["y_gen"] = a + b * r["gen"]
        r["x_gen"] = ax0 + bx * r["genx"]
    ok = [r for r in d if r["ok"]]
    bad = [r for r in d if not r["ok"]]
    worst = max(abs(r["mae"] - r["gen"]) for r in ok)

    page = fitz.open(PDF)[19]
    clip = fitz.Rect(138, 462, 562, 719)
    img = render(page, clip)
    w_in = 7.0 * clip.width / clip.height
    fig, axes = plt.subplots(1, 2, figsize=(2 * w_in + 0.2, 7.0 + 0.9), dpi=170)
    for ax in axes:
        ax.imshow(img, extent=[clip.x0, clip.x1, clip.y1, clip.y0], interpolation="lanczos")
        ax.set_xlim(clip.x0, clip.x1)
        ax.set_ylim(clip.y1, clip.y0)
        ax.axis("off")
    axes[0].set_title("Figure 6 as published", fontsize=11)
    axes[1].set_title(f"Figure 6: {len(ok)} of {len(d)} dots reproduced by np.random.seed(42); np.random.normal()",
                      fontsize=10)
    ax = axes[1]
    ax.scatter([r["x"] for r in bad], [r["y"] for r in bad], s=30, facecolors="none", edgecolors="0.55", linewidths=0.7)
    ax.scatter([r["x"] for r in ok], [r["y"] for r in ok], s=34, facecolors="none", edgecolors="#d62728", linewidths=0.8)
    ax.scatter([r["x"] for r in ok], [r["y_gen"] for r in ok], s=16, marker="+", color="black", linewidths=0.7)
    for k in range(1, 7):
        col = [r for r in ok if r["box"] == k]
        ax.annotate(f"draws {30 * (k - 1)}-{30 * k - 1}\n{MEANS[k - 1]:.3f} + 0.0015 z",
                    (np.mean([r["x"] for r in col]), max(r["y"] for r in col) + 6), ha="center", va="top",
                    fontsize=5.2, color="#d62728",
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="#d62728", lw=0.4, alpha=0.9))
    handles = [Line2D([], [], ls="", marker="o", mfc="none", mec="#d62728", label="published dot, reproduced"),
               Line2D([], [], ls="", marker="+", color="black", label="generated value"),
               Line2D([], [], ls="", marker="o", mfc="none", mec="0.55", label="published dot, not reproduced")]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=8, frameon=False)
    fig.text(0.5, 0.045, f"largest |published - generated| in this figure: {worst:.1e} MAE units ({worst * abs(b):.4f} pt)",
             ha="center", fontsize=7.5, color="0.3")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.94, bottom=0.1, wspace=0.03)
    fig.savefig(OUT / "figure_6_overlay.png")
    plt.close(fig)

    col = [r for r in ok if r["box"] == 2]  # close-up of box 2
    zc = fitz.Rect(min(r["x"] for r in col) - 9, min(r["y"] for r in col) - 9,
                   max(r["x"] for r in col) + 9, max(r["y"] for r in col) + 9)
    fz, axz = plt.subplots(figsize=(4.2, 4.2 * zc.height / zc.width + 0.6), dpi=250)
    axz.imshow(render(page, zc), extent=[zc.x0, zc.x1, zc.y1, zc.y0], interpolation="lanczos")
    axz.scatter([r["x"] for r in col], [r["y"] for r in col], s=90, facecolors="none", edgecolors="#d62728", linewidths=0.8)
    axz.scatter([r["x"] for r in col], [r["y_gen"] for r in col], s=60, marker="+", color="black", linewidths=0.8)
    axz.set_xlim(zc.x0, zc.x1)
    axz.set_ylim(zc.y1, zc.y0)
    axz.axis("off")
    axz.set_title("Figure 6, box 2 (close-up)\nred ring = published dot, black + = 0.097 + 0.0015 z[30:60]", fontsize=7)
    fz.tight_layout()
    fz.savefig(OUT / "figure_6_zoom_box2.png")
    plt.close(fz)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
