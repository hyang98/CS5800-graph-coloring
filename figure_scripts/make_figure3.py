"""Figure 3: graph size and runtime of every algorithm, one row per state plus US48.

Recreates algorithms_by_state.png (Chris's style, from utils/plot_algorithms_by_state.py on
chris_branch) with only the six methods in the paper (no random_sequential or
connected_sequential BFS/DFS), and only the 48 contiguous states plus DC, the same map set as
Figures 1 and 4 (AK, HI and PR are dropped).

Data
  data/colorings.csv                          median runtimes per state (Chris's benchmark)
  ../read_folder/data/county_adjacency_cleanedRL.txt   Census County Adjacency File 2024,
                                              used for n, m and the largest clique (omega)
  US48 runtimes are the Table 1 values in CS5800.tex.

Run from the repo root:
    .venv/bin/python -I figure_scripts/make_figure3.py
Writes Figure3_algorithms_by_state_48DC.png next to CS5800.tex.
"""
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import networkx as nx
from matplotlib.ticker import FixedLocator, NullLocator

HERE = Path(__file__).parent
DATA = HERE / "data" / "colorings.csv"
ADJ = HERE.parent / "read_folder" / "data" / "county_adjacency_cleanedRL.txt"
OUT = HERE.parent / "Figure3_algorithms_by_state_48DC.png"

EXCLUDE = {"AK", "HI", "PR"}
# csv name -> (legend label, color, marker); colors and markers match Chris's figure
ALGORITHMS = {
    "largest_first": ("Largest-First", "#2a78d6", "o"),
    "smallest_last": ("Smallest-Last", "#1baf7a", "^"),
    "sat": ("SAT (PySAT)", "#7a5230", "*"),
    "dsatur": ("DSATUR", "#eb6834", "s"),
    "exact": ("Backtracking", "#e87ba4", "h"),
    "independent_set": ("Independent Set", "#eda100", "v"),
}
# Table 1 (US48), in ms
US48_MS = {"largest_first": 1.8, "smallest_last": 12.5, "sat": 32.8,
           "dsatur": 2520, "exact": 2760, "independent_set": 5570}
INK, MUTED, GRID = "#2b2b2a", "#6b6b66", "#e4e3df"
SIZE_XMAX = 830


def load_graphs():
    """{state: graph} from within-state adjacency, plus "US48" with cross-state edges."""
    graphs, us48 = {}, nx.Graph()
    with open(ADJ) as f:
        next(f)
        for line in f:
            a, ga, b, gb, _ = line.rstrip("\n").split("|")
            sa, sb = a.rsplit(", ", 1)[1], b.rsplit(", ", 1)[1]
            if sa in EXCLUDE or sb in EXCLUDE:
                continue
            for s, g in ((sa, ga), (sb, gb)):
                graphs.setdefault(s, nx.Graph()).add_node(g)
            us48.add_nodes_from([ga, gb])
            if ga != gb:
                us48.add_edge(ga, gb)
                if sa == sb:
                    graphs[sa].add_edge(ga, gb)
    graphs["US48"] = us48
    return graphs


def load_runtimes():
    """{algorithm: {state: median ms}} for the Census (queen) county maps."""
    t = {a: {} for a in ALGORITHMS}
    with open(DATA, newline="") as f:
        for row in csv.DictReader(f):
            if (row["family"], row["layer"], row["source"], row["mode"]) != ("map", "county", "census", "queen"):
                continue
            if row["state"] in EXCLUDE or row["algorithm"] not in t or row["status"] != "ok":
                continue
            t[row["algorithm"]][row["state"]] = float(row["runtime_ms_median"])
    for a, ms in US48_MS.items():
        t[a]["US48"] = ms
    return t


def main():
    graphs = load_graphs()
    times = load_runtimes()
    assert len(graphs) == 50, f"expected 48 states + DC + US48, got {len(graphs)}"
    stats = {s: (g.number_of_nodes(), g.number_of_edges(), max(len(c) for c in nx.find_cliques(g)))
             for s, g in graphs.items()}
    # smallest at the bottom, US48 on top
    order = sorted(stats, key=lambda s: (stats[s][0], stats[s][1]))
    row = {s: i for i, s in enumerate(order)}
    nrows = len(order)

    fig, (a_size, a_time) = plt.subplots(
        1, 2, figsize=(13, 0.28 * nrows + 2.6), sharey=True,
        gridspec_kw={"width_ratios": [1.3, 3.0], "wspace": 0.05})
    for ax in (a_size, a_time):
        for i in range(nrows - 2, -1, -2):
            ax.axhspan(i - 0.5, i + 0.5, color="#f4f3ef", zorder=0, linewidth=0)

    # left: graph size
    h = 0.36
    ys = [row[s] for s in order]
    a_size.barh([y + h / 2 for y in ys], [stats[s][1] for s in order], height=h,
                color="#9cc3ef", label="edges (m)", zorder=2)
    a_size.barh([y - h / 2 for y in ys], [stats[s][0] for s in order], height=h,
                color="#2a78d6", label="counties (n)", zorder=2)
    a_size.set_xlim(0, SIZE_XMAX)
    a_size.text(SIZE_XMAX * 0.98, row["US48"] + h / 2, "off scale ▸", ha="right", va="center",
                fontsize=7.5, color="white", fontweight="bold", zorder=3)
    labels = [f"{s}  n={stats[s][0]} m={stats[s][1]} ω={stats[s][2]}" for s in order]
    a_size.set_yticks(ys, labels, fontsize=7.5, color=INK)
    a_size.tick_params(axis="y", length=0, pad=6)
    a_size.set_title("graph size (Census adjacency)", loc="left", fontsize=9.5, color=INK, pad=10)
    a_size.legend(loc="lower right", frameon=False, fontsize=8)

    # right: runtime
    for a, (label, color, marker) in ALGORITHMS.items():
        pts = [(ms, row[s]) for s, ms in times[a].items()]
        a_time.scatter([p[0] for p in pts], [p[1] for p in pts], s=60 if marker == "*" else 34,
                       color=color, marker=marker, edgecolor="white", linewidth=0.6,
                       label=label, zorder=3)
    a_time.set_xscale("log")
    ticks = [0.001, 0.01, 0.1, 1, 10, 100, 1000, 10000]
    a_time.xaxis.set_major_locator(FixedLocator(ticks))
    a_time.set_xticklabels(["0.001 ms", "0.01 ms", "0.1 ms", "1 ms", "10 ms", "100 ms", "1 s", "10 s"])
    a_time.xaxis.set_minor_locator(NullLocator())
    a_time.set_xlim(0.0007, 12000)
    a_time.tick_params(axis="y", length=0)
    a_time.set_title("runtime of one coloring (log scale, median of repeated runs)",
                     loc="left", fontsize=9.5, color=INK, pad=10)
    a_time.legend(loc="upper center", bbox_to_anchor=(0.5, -0.03), ncol=6, frameon=False,
                  fontsize=8)

    for ax in (a_size, a_time):
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.grid(True, axis="x", color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)
        ax.tick_params(axis="x", colors=MUTED, labelsize=8)
    a_size.set_ylim(-0.7, nrows - 0.3)

    H = fig.get_figheight()
    fig.suptitle("Coloring algorithms by state and for the contiguous US",
                 y=1 - 0.25 / H, x=0.01, ha="left", fontsize=13, color=INK)
    fig.text(0.01, 1 - 0.62 / H,
             "Census County Adjacency File 2024 (queen rule), within-state borders. Sorted by "
             "number of counties; ω = largest clique. Runtime = median of repeated runs.\n"
             "US48 = the 48 contiguous states + DC as one graph (cross-state borders are edges); "
             "AK, HI, PR left out.",
             ha="left", va="top", fontsize=8.5, color=MUTED)
    fig.subplots_adjust(left=0.14, right=0.99, top=1 - 1.25 / H, bottom=0.8 / H)
    fig.savefig(OUT, dpi=150)
    print(f"wrote {OUT} ({nrows} rows); US48 n={stats['US48'][0]} m={stats['US48'][1]}")


if __name__ == "__main__":
    main()
