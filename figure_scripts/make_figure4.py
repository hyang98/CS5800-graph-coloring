"""Figure 4: how often each greedy algorithm matches the chromatic number.

Recreates Hong's ColoringQuality.png from Chris's benchmark results
(data/colorings.csv), limited to the 48 contiguous states plus DC so it uses
the same map set as Figure 1 (AK, HI and PR are dropped).

Run from the repo root:
    .venv/bin/python -I figure_scripts/make_figure4.py
Writes Figure4_coloring_quality_48DC.png next to CS5800.tex.
"""
import csv
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

HERE = Path(__file__).parent
DATA = HERE / "data" / "colorings.csv"
OUT = HERE.parent / "Figure4_coloring_quality_48DC.png"

EXCLUDE = {"AK", "HI", "PR"}

# top to bottom, as in the original
ALGORITHMS = [
    ("smallest_last", "Smallest-Last"),
    ("dsatur", "DSATUR"),
    ("largest_first", "Largest-First"),
    ("independent_set", "Independent Set"),
]
# (label, color sampled from Hong's figure, text color)
BUCKETS = [
    ("Optimal (No Extra Colors)", "#23877d", "white"),
    ("1 Extra Color", "#e9b45b", "black"),
    ("2+ Extra Colors", "#cc7561", "black"),
]
MIN_LABEL_PCT = 5  # segments narrower than this get no label, like Smallest-Last's sliver


def load_gaps():
    """{algorithm: Counter(bucket index -> map count)} using gap = colors - chromatic number."""
    gaps = {a: Counter() for a, _ in ALGORITHMS}
    states = set()
    with open(DATA, newline="") as f:
        for row in csv.DictReader(f):
            if (row["family"], row["layer"], row["source"], row["mode"]) != ("map", "county", "census", "queen"):
                continue
            if row["state"] in EXCLUDE or row["algorithm"] not in gaps or row["status"] != "ok":
                continue
            gaps[row["algorithm"]][min(int(row["gap"]), 2)] += 1
            states.add(row["state"])
    return gaps, states


def main():
    gaps, states = load_gaps()
    assert len(states) == 49, f"expected 48 states + DC, got {len(states)}"

    fig, ax = plt.subplots(figsize=(8.9, 3.78))
    ys = range(len(ALGORITHMS))[::-1]
    for y, (algo, _) in zip(ys, ALGORITHMS):
        total = sum(gaps[algo].values())
        left = 0.0
        for b, (label, color, text_color) in enumerate(BUCKETS):
            pct = 100 * gaps[algo][b] / total
            ax.barh(y, pct, left=left, height=0.55, color=color, label=label if y == ys[0] else None)
            if pct >= MIN_LABEL_PCT:
                ax.text(left + pct / 2, y, f"{pct:.0f}%", ha="center", va="center", color=text_color, fontsize=11)
            left += pct
        print(f"{algo}: " + ", ".join(f"{gaps[algo][b]}/{total}" for b in range(3)))

    ax.set_yticks(list(ys), [name for _, name in ALGORITHMS], fontsize=11)
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.xaxis.set_major_formatter(PercentFormatter(decimals=0))
    ax.tick_params(axis="x", labelsize=11)
    ax.set_xlabel("Percentage of State Graphs", fontsize=11)
    ax.set_title("Coloring Quality Relative to Optimal Solution", fontsize=13)
    ax.grid(True, axis="x", color="#eeeeee", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.22), frameon=False, fontsize=11)

    fig.subplots_adjust(left=0.155, right=0.965, top=0.92, bottom=0.27)
    fig.savefig(OUT, dpi=300)
    print(f"wrote {OUT} ({len(states)} maps)")


if __name__ == "__main__":
    main()
