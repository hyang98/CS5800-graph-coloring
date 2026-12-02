"""Figure 1: median runtime vs. number of counties, one point per state.

Recreates Hong's ScalabilityRuntimeMS.png from Chris's benchmark results
(data/colorings.csv, copied from results/colorings.csv on chris_branch), with
the checklist fixes: runtime axis labeled in ms, and only the 48 contiguous
states plus DC (AK, HI and PR are dropped).

Run from the repo root:
    .venv/bin/python figure_scripts/make_figure1.py
Writes Figure1_runtime_vs_counties_48DC.png next to CS5800.tex.
"""
import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FixedFormatter

HERE = Path(__file__).parent
DATA = HERE / "data" / "colorings.csv"
OUT = HERE.parent / "Figure1_runtime_vs_counties_48DC.png"

EXCLUDE = {"AK", "HI", "PR"}

# csv algorithm name -> (legend label, color sampled from Hong's figure, marker)
ALGORITHMS = {
    "largest_first": ("Largest-First", "#528dcf", "o"),
    "smallest_last": ("Smallest-Last", "#449990", "^"),
    "sat": ("SAT (PySAT)", "#946ec0", "P"),
    "dsatur": ("DSATUR", "#dc9d59", "s"),
    "exact": ("Backtracking", "#cc83ab", "D"),
    "independent_set": ("Independent Set", "#8d6e63", "v"),
}
# matplotlib fills legend columns top to bottom, so this gives Hong's rows:
# Largest-First / SAT / Backtracking, then Smallest-Last / DSATUR / Independent Set
LEGEND_ORDER = ["largest_first", "smallest_last", "sat", "dsatur", "exact", "independent_set"]


def load_points():
    """{algorithm: [(n, runtime_ms, state), ...]} for county maps from the Census adjacency file."""
    points = {a: [] for a in ALGORITHMS}
    with open(DATA, newline="") as f:
        for row in csv.DictReader(f):
            if (row["family"], row["layer"], row["source"], row["mode"]) != ("map", "county", "census", "queen"):
                continue
            if row["state"] in EXCLUDE or row["algorithm"] not in points or row["status"] != "ok":
                continue
            points[row["algorithm"]].append((int(row["n"]), float(row["runtime_ms_median"]), row["state"]))
    return points


def main():
    points = load_points()
    states = {s for pts in points.values() for _, _, s in pts}
    assert len(states) == 49, f"expected 48 states + DC, got {len(states)}"

    fig, ax = plt.subplots(figsize=(8.9, 4.9))
    for algo in LEGEND_ORDER:
        label, color, marker = ALGORITHMS[algo]
        xs = [n for n, _, _ in points[algo]]
        ys = [t for _, t, _ in points[algo]]
        size = 30 if marker == "P" else 20
        ax.scatter(xs, ys, label=label, color=color, marker=marker, s=size, alpha=0.9, linewidths=0)

    # call out the Missouri backtracking outlier, as in the original
    n_mo, t_mo, _ = next(p for p in points["exact"] if p[2] == "MO")
    ax.annotate("Missouri (MO)", xy=(n_mo, t_mo), xytext=(n_mo, t_mo / 2.2), ha="center", va="top",
                fontsize=10, arrowprops=dict(arrowstyle="-", color="gray", lw=1.2))

    ax.set_xscale("log")
    ax.set_yscale("log")
    ticks = [1, 5, 10, 25, 50, 100, 250]
    ax.xaxis.set_major_locator(FixedLocator(ticks))
    ax.xaxis.set_major_formatter(FixedFormatter([str(t) for t in ticks]))
    ax.set_xlabel("Number of Counties (log scale)", fontsize=11)
    ax.set_ylabel("Median Runtime (ms, log scale)", fontsize=11)
    ax.set_title("Runtime vs. County Graph Size", fontsize=13)
    ax.grid(True, which="major", color="#eeeeee", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(ncol=3, loc="upper left", frameon=False, fontsize=10)
    ymin, _ = ax.get_ylim()
    ax.set_ylim(ymin, 1.5e3)  # end just above 10^3, like the original

    fig.tight_layout()
    fig.savefig(OUT, dpi=300)
    print(f"wrote {OUT} ({len(states)} maps)")


if __name__ == "__main__":
    main()
