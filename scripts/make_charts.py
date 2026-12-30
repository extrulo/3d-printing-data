#!/usr/bin/env python3
"""Draw the two charts of the README from the CSV files. Needs matplotlib.

    python3 scripts/make_charts.py
"""
import pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import summary

OUT = pathlib.Path(__file__).resolve().parent.parent / "charts"
INK, SOFT, GRID, ORANGE, BLUE = "#0E1525", "#4A5568", "#DDE1E7", "#E0641A", "#2F6FB3"
NAMES = {"adaptivecubic": "Adaptive cubic", "hilbertcurve": "Hilbert curve", "3dhoneycomb": "3D honeycomb",
         "stars": "Stars (tri-hexagon)"}
plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "font.size": 12, "text.color": INK, "axes.edgecolor": GRID,
                     "xtick.color": SOFT, "ytick.color": INK, "axes.labelcolor": SOFT, "figure.facecolor": "white"})


def frame(ax, title, sub, page):
    tall = ax.figure.get_size_inches()[1]
    ax.figure.text(.03, 1 - .26 / tall, title, fontsize=17, fontweight="bold", va="top")
    ax.figure.text(.03, 1 - .64 / tall, sub, fontsize=11.5, color=SOFT, va="top")
    ax.figure.text(.97, .16 / tall, f"Extrulo, CC BY 4.0 · extrulo.com/{page}", fontsize=9.5, color=SOFT, ha="right")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(length=0, pad=7)
    ax.set_axisbelow(True)


def printers():
    data = summary.printers()[::-1]
    fig, ax = plt.subplots(figsize=(10, 5.2))
    fig.subplots_adjust(left=.255, right=.94, top=.80, bottom=.135)
    frame(ax, "Hours to print the same 28 models", "Slicer estimates: 0.2 mm layers, 2 walls, 15% infill, each printer's own profile",
          "3d-printer-speed-comparison")
    ax.barh([d[0] for d in data], [d[1] for d in data], height=.52, color=ORANGE)
    for i, d in enumerate(data):
        ax.text(d[1] + 1.2, i, f"{d[1]:.1f}", va="center", fontweight="bold")
    ax.set_xlim(0, 112)
    ax.xaxis.grid(True, color=GRID, lw=1)
    fig.savefig(OUT / "printers.png", dpi=160)


def patterns():
    data = [r for r in summary.infill()[1] if r[0] != "grid"][::-1]
    fig, ax = plt.subplots(figsize=(10, 7.4))
    fig.subplots_adjust(left=.22, right=.95, top=.82, bottom=.1)
    frame(ax, "What an infill pattern does to print time",
          "Change against grid at the same 15% infill, median of eight models, slicer estimates",
          "guides/3d-print-infill")
    h = .34
    for i, (_, _, slow, fast) in enumerate(data):
        for v, dy, c in ((slow, h / 2 + .02, ORANGE), (fast, -h / 2 - .02, BLUE)):
            ax.barh(i + dy, v, height=h, color=c)
            ax.text(v + (.5 if v >= 0 else -.5), i + dy, summary.signed(v), va="center", ha="left" if v >= 0 else "right", fontsize=10.5)
    ax.set_yticks(range(len(data)), [NAMES.get(d[0], d[0].capitalize()) for d in data])
    ax.axvline(0, color=SOFT, lw=1)
    ax.set_xlim(-18, 33)
    ax.set_xticks(range(-10, 31, 10), [summary.signed(x) for x in range(-10, 31, 10)])
    ax.xaxis.grid(True, color=GRID, lw=1)
    fig.legend(handles=[Patch(color=ORANGE, label="Creality Ender-3"), Patch(color=BLUE, label="Prusa MK4 Input Shaper")],
               loc="upper left", bbox_to_anchor=(.022, .885), ncols=2, frameon=False, handlelength=1, handleheight=1)
    fig.savefig(OUT / "infill-patterns.png", dpi=160)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    printers()
    patterns()
