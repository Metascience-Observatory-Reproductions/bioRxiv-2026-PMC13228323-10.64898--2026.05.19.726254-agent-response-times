"""Draw the Supplementary Data 2 values ("Gemini 2.5 pro" sheet) on Supplementary Fig. S1b.

Fig. S1 is a raster image (1319 x 1648 px, 220 dpi) inside the Supplementary Information,
sources/media-1.docx (word/media/image1.tiff). Panel b, "Task-specific response time profiling
(Gemini 2.5 pro)", has nine horizontal bars, one per task, each on its own x axis, with the 20
runs as jittered dots and the mean +- s.e.m. as bar and error bar.

Axis calibration: each axis has tick labels but no tick marks. The pixel x of the centre of the
"0" label and of the right-most labelled tick are written below as constants (measured on the
image; the labels are centred on their ticks). Nothing is fitted to the data.

Writes overlays/figure_S1b_overlay.png and figure_comparison.csv, and prints the comparison.
"""

import csv
import io
import sys
import zipfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt   # noqa: E402
import numpy as np                # noqa: E402
from PIL import Image             # noqa: E402
from scipy import ndimage as nd   # noqa: E402

HERE = Path(__file__).resolve().parent
DOCX = HERE / "sources" / "media-1.docx"
SHEET = "Gemini 2.5 pro"
TOL_PX = 4.0          # pairing tolerance, in image pixels (converted to seconds per axis below)

# Panel b rows, top to bottom, as in the figure. For each: the task name in the file, the y pixel
# of its x-axis line, the pixel x of the "0" label centre, and the pixel x and value of the
# right-most labelled tick (label centre).
ROWS = [
    # task in Supplementary Data 2,              axis y, x of "0", x of far tick, far tick value
    ("Gene Function Search",                      955,  357.0, 1285.5, 5),     # ticks 0..5
    ("Gene Information Search",                   1035, 357.0, 1283.0, 5),     # ticks 0..5
    ("Sequence BLAST",                            1114, 357.0, 1286.5, 50),    # ticks 0..50
    ("Disease Gene Expression and Interperation", 1194, 357.0, 1277.0, 60),    # ticks 0, 20, 40, 60
    ("RNA Secondary Structure",                   1273, 357.0, 1190.0, 150),   # ticks 0, 50, 100, 150
    ("Differential Modification Ratio",           1353, 357.0, 1102.0, 75),    # ticks 0, 25, 50, 75
    ("Pathological Analysis",                     1433, 359.5, 1162.5, 75),    # ticks 0, 25, 50, 75
    ("Gene Fusion Analysis",                      1509, 357.0, 1085.5, 100),   # ticks 0, 50, 100
    ("Knockout Mechanistic Discovery",            1590, 357.0, 1121.5, 300),   # ticks 0, 100, 200, 300
]
CROP = (0, 835, 1319, 1648)   # panel b: left, top, right, bottom (pixels)
BAND = (45, 3)                # the bar and dots lie between axis_y - 45 and axis_y - 3


def load_figure():
    with zipfile.ZipFile(DOCX) as z:
        return Image.open(io.BytesIO(z.read("word/media/image1.tiff"))).convert("RGB")


def to_px(v, x0, x1, vmax):
    return x0 + v / vmax * (x1 - x0)


def to_val(x, x0, x1, vmax):
    return (x - x0) / (x1 - x0) * vmax


def bar_right_edge(gray, axis_y):
    """Right end of the bar's top outline: the longest dark run starting at the axis origin."""
    best = (0, None)
    for y in range(axis_y - BAND[0], axis_y - BAND[1]):
        row = gray[y] < 110
        if not row[355:362].any():
            continue
        xs = np.where(row[350:1310])[0] + 350
        end = xs[0]
        for v in xs[1:]:
            if v - end > 2:
                break
            end = v
        if end - xs[0] > best[0]:
            best = (end - xs[0], end)
    return best[1] - 0.5          # centre of the 2-px outline


def detect_dots(rgb, axis_y, bar_end):
    """Centres (x) of the plotted dots in one row: dark blobs that are not outline or error-bar lines."""
    gray = rgb.mean(2)
    y0, y1 = axis_y - BAND[0], axis_y - BAND[1]
    sub = gray[y0:y1, 365:1300]
    fill = np.median(gray[axis_y - 25, 400:450])          # the bar's own fill, left of every dot
    thr = np.where(np.arange(365, 1300)[None, :] < bar_end, min(150, fill - 25), 150)
    m = sub < thr

    def runs(mask, horizontal, n):
        k = np.ones((1, n), bool) if horizontal else np.ones((n, 1), bool)
        return nd.binary_dilation(nd.binary_erosion(mask, structure=k), structure=k)
    m &= ~(runs(m, True, 9) | runs(m, False, 13))
    lab, n = nd.label(m)
    out = []
    for i, sl in enumerate(nd.find_objects(lab), start=1):
        size = (lab[sl] == i).sum()
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if size >= 12 and h <= 16 and w <= 22:
            cy, cx = nd.center_of_mass(lab == i)
            out.append((cx + 365, cy + y0, int(size)))
    return out


def main():
    # file values and which cells replay.py reproduces
    vals = {}
    with open(HERE / "supplementary_data_2.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["Sheet"] == SHEET:
                vals[r["Task / Example"]] = [float(r[f"Run{i}"]) for i in range(1, 21)]
    repro = {}
    with open(HERE / "compare.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if round(float(r["generated"]), 2) == float(r["published"]):
                repro.setdefault(r["task"], set()).add(int(r["run"]) - 1)

    img = load_figure()
    rgb = np.asarray(img).astype(int)
    gray = rgb.mean(2)

    table = []
    marks = []
    for task, ay, x0, x1, vmax in ROWS:
        v = np.array(vals[task])
        tol = TOL_PX / (x1 - x0) * vmax
        bar_px = bar_right_edge(gray, ay)
        dots = detect_dots(rgb, ay, bar_px)
        dv = np.array([to_val(x, x0, x1, vmax) for x, _, _ in dots])
        near = [np.abs(dv - a).min() if len(dv) else np.inf for a in v]
        matched = [d <= tol for d in near]
        orphan = sum(np.abs(v - b).min() > tol for b in dv)
        mean, sem = v.mean(), v.std(ddof=1) / np.sqrt(len(v))
        bar = to_val(bar_px, x0, x1, vmax)
        rep = repro.get(task, set())
        table.append({
            "panel": "S1b", "task": task, "file_values": len(v), "reproduced_cells": len(rep),
            "dot_blobs_detected": len(dots),
            "file_values_with_dot": sum(matched),
            "reproduced_cells_with_dot": sum(matched[i] for i in rep),
            "dot_blobs_without_file_value": int(orphan),
            "tolerance_s": f"{tol:.3f}",
            "bar_published_s": f"{bar:.2f}", "mean_file_s": f"{mean:.2f}", "sem_file_s": f"{sem:.2f}",
            "bar_minus_mean_s": f"{bar - mean:+.2f}", "bar_minus_mean_px": f"{bar_px - to_px(mean, x0, x1, vmax):+.1f}",
        })
        marks.append((task, ay, x0, x1, vmax, v, rep, mean, sem))

    with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(table[0]))
        w.writeheader()
        w.writerows(table)

    n_vals = sum(t["file_values"] for t in table)
    n_dot = sum(t["file_values_with_dot"] for t in table)
    n_rep = sum(t["reproduced_cells"] for t in table)
    n_rep_dot = sum(t["reproduced_cells_with_dot"] for t in table)
    max_bar_px = max(abs(float(t["bar_minus_mean_px"])) for t in table)
    for t in table:
        print(f"{t['task'][:32]:32s} dots {t['dot_blobs_detected']:2d}; file values with a dot "
              f"{t['file_values_with_dot']:2d}/20 (+-{t['tolerance_s']} s); bar {t['bar_published_s']} "
              f"vs mean {t['mean_file_s']} ({t['bar_minus_mean_px']} px)")

    # ---- the image --------------------------------------------------------------------
    crop = img.crop(CROP)
    l, t_, r_, b_ = CROP
    fig, axes = plt.subplots(1, 2, figsize=(2 * (r_ - l) / 110, (b_ - t_) / 110 + 1.3), dpi=110)
    for ax in axes:
        ax.imshow(crop, extent=(l, r_, b_, t_), interpolation="lanczos")
        ax.set_xlim(l, r_)
        ax.set_ylim(b_, t_)
        ax.axis("off")
    axes[0].set_title("Fig. S1b as published", fontsize=11)
    ax = axes[1]
    for task, ay, x0, x1, vmax, v, rep, mean, sem in marks:
        ytop, ybot = ay - BAND[0] + 4, ay - BAND[1] - 4
        for i, a in enumerate(v):
            xp = to_px(a, x0, x1, vmax)
            ax.plot([xp, xp], [ytop, ybot], color="red" if i in rep else "#1f5fd6",
                    lw=1.0, alpha=0.9, solid_capstyle="butt")
        ym = ay - 25
        xm, xl, xh = (to_px(q, x0, x1, vmax) for q in (mean, mean - sem, mean + sem))
        ax.plot([xl, xh], [ym, ym], color="#00a000", lw=1.4)
        for xc in (xl, xh):
            ax.plot([xc, xc], [ym - 5, ym + 5], color="#00a000", lw=1.4)
        ax.plot([xm], [ym], marker="D", ms=6, mfc="none", mec="#00a000", mew=1.6)
    handles = [
        plt.Line2D([], [], color="red", lw=1.5, label=f"file value reproduced by seed 12 ({n_rep} cells)"),
        plt.Line2D([], [], color="#1f5fd6", lw=1.5, label="other file value"),
        plt.Line2D([], [], color="#00a000", marker="D", mfc="none", lw=1.4,
                   label="mean +- s.e.m. recomputed from the file"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=10, frameon=False)
    ax.set_title("with the Supplementary Data 2 values drawn on top", fontsize=11)
    fig.suptitle(f"Fig. S1b: {n_dot} of {n_vals} file values have a plotted dot within +-{TOL_PX:.0f} px "
                 f"({n_rep_dot} of {n_rep} reproduced cells); bars within {max_bar_px:.0f} px of the file means",
                 fontsize=12)
    fig.tight_layout(rect=(0, 0.05, 1, 0.96))
    (HERE / "overlays").mkdir(exist_ok=True)
    fig.savefig(HERE / "overlays" / "figure_S1b_overlay.png", dpi=110)
    print(f"\nFig. S1b: {n_dot} of {n_vals} file values have a plotted dot within +-{TOL_PX:.0f} px; "
          f"reproduced cells {n_rep_dot} of {n_rep}; largest bar - mean {max_bar_px:.1f} px")
    print("wrote overlays/figure_S1b_overlay.png and figure_comparison.csv")


if __name__ == "__main__":
    sys.exit(main())
