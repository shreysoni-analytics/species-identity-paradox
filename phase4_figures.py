"""Render six figures from the final result artifacts and the preserved pilot."""

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False,
    "axes.spines.right": False, "axes.labelcolor": "#263242", "xtick.color": "#344456",
    "ytick.color": "#344456", "axes.edgecolor": "#A3ABB5", "text.color": "#182838",
    "axes.titleweight": "bold", "axes.titlesize": 10, "svg.hashsalt": "mammoth-phase4-v1",
    "svg.fonttype": "none", "savefig.facecolor": "white", "figure.facecolor": "white",
})

LABELS = {"random": "Uniform random", "geographic": "Geographic", "chronological": "Chronological",
          "metadata_maximin": "Metadata maximin", "full_discovery": "Full pool (38)"}
COLORS = {"random": "#536879", "geographic": "#005F93", "chronological": "#AD4E00",
          "metadata_maximin": "#006D58", "full_discovery": "#253141"}
MARKERS = {"random": "o", "geographic": "s", "chronological": "^", "metadata_maximin": "D", "full_discovery": "P"}
STYLES = {"random": "--", "geographic": ":", "chronological": "-.", "metadata_maximin": "-"}
SIZES = (2, 3, 5)
ARMS = tuple(LABELS)[:4]
UNITS = "Mismatches per 1,000 callable sites"


def handle(arm):
    return Line2D([], [], color=COLORS[arm], marker=MARKERS[arm], linestyle=STYLES.get(arm, "-"),
                  markersize=5, linewidth=1.5, label=LABELS[arm])


def heading(fig, title, subtitle, note):
    fig.text(.02, .98, title, va="top", fontsize=15, fontweight="bold")
    fig.text(.02, .915, subtitle, va="top", fontsize=9, color="#46586A")
    fig.text(.02, .025, note, va="bottom", fontsize=8, color="#46586A")


def grid(ax, axis="y"):
    ax.set_axisbelow(True)
    ax.grid(axis=axis, color="#DDE4EA", linewidth=.65)


def save(fig, directory, name):
    fig.savefig(directory / f"{name}.svg", metadata={"Date": None, "Creator": "Species Identity Paradox"})
    fig.savefig(directory / f"{name}.png", dpi=320, metadata={"Software": "Species Identity Paradox"})
    plt.close(fig)


def main(input_dir, output):
    result = json.loads((input_dir / "FINAL_RESULTS.json").read_text(encoding="utf-8"))
    derived = result["derived_analysis"]
    primary = {(r["sample_size"], r["strategy"]): r for r in derived["summaries"] if r["analysis"] == "primary"}
    benchmark = next(r for r in derived["summaries"] if r["analysis"] == "benchmark")
    outcomes = defaultdict(list)
    with (input_dir / "SELECTION_MANIFEST.csv").open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["analysis"] == "primary":
                outcomes[int(row["sample_size"]), row["strategy"]].append(tuple(float(row[column]) for column in (
                    "heldout_mean_per_1000", "global_weight", "metadata_pairwise_mean", "within_discovery_mean_per_1000")))
    output.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    fig.subplots_adjust(left=.14, right=.97, top=.79, bottom=.21)
    heading(fig, "1  Held-out mismatch by strategy and sample size",
            "38 Eurasian discovery specimens; 11 North American validation specimens. Lower is better.",
            "Points are strategy-weighted means. Metadata maximin is one deterministic selection per size.")
    for arm in ARMS:
        ax.plot(SIZES, [primary[n, arm]["mean_nearest_mean_per_1000"] for n in SIZES],
                color=COLORS[arm], marker=MARKERS[arm], linestyle=STYLES[arm], linewidth=2, markersize=6)
    ax.axhline(benchmark["mean_nearest_mean_per_1000"], color=COLORS["full_discovery"], linewidth=1, linestyle=(0, (4, 3)))
    ax.annotate("Full pool (38)", (5, benchmark["mean_nearest_mean_per_1000"]), xytext=(0, 5),
                textcoords="offset points", ha="right", fontsize=8, color=COLORS["full_discovery"])
    ax.set(xlabel="Selected discovery specimens", ylabel=UNITS, xticks=SIZES, xlim=(1.78, 5.22), ylim=(3.86, 5.33))
    ax.legend(handles=[handle(a) for a in ARMS], loc="upper center", bbox_to_anchor=(.5, 1.15), ncol=4, frameon=False)
    grid(ax)
    save(fig, output, "01_strategy_by_size")

    fig, axes = plt.subplots(1, 3, figsize=(9.8, 4.3), sharey=True, sharex=True)
    fig.subplots_adjust(left=.105, right=.98, top=.75, bottom=.22, wspace=.15)
    heading(fig, "2  Distribution of sampling outcomes",
            "Weighted empirical cumulative distributions; leftward curves indicate lower mismatch.",
            "Curves retain equal stratum mass and Monte Carlo multiplicities. Maximin contributes one subset per size.")
    xmax = math.ceil(max(value for values in outcomes.values() for value, _, _, _ in values))
    for n, ax in zip(SIZES, axes, strict=True):
        for arm in ARMS:
            combined = defaultdict(float)
            for value, weight, _, _ in outcomes[n, arm]:
                combined[value] += weight
            x = [3.8, *sorted(combined), xmax]
            acc, y = 0, [0]
            for key in x[1:-1]:
                acc += combined[key]
                y.append(acc)
            y.append(1)
            ax.step(x, y, where="post", color=COLORS[arm], linestyle=STYLES[arm], linewidth=1.65)
        ax.set(title=f"n = {n}", xlim=(3.8, xmax), ylim=(-.025, 1.025))
        ax.xaxis.set_major_locator(MaxNLocator(5, integer=True))
        grid(ax)
    axes[0].set_ylabel("Cumulative selection weight")
    fig.supxlabel(UNITS, y=.11, fontsize=9)
    fig.legend(handles=[handle(a) for a in ARMS], loc="upper center", bbox_to_anchor=(.52, .865), ncol=4, frameon=False)
    save(fig, output, "02_sampling_distributions")

    fig, axes = plt.subplots(1, 3, figsize=(10, 5.1), sharex=True, sharey=True)
    fig.subplots_adjust(left=.211, right=.985, top=.755, bottom=.16, wspace=.18)
    heading(fig, "3  Paired specimen differences from uniform random",
            "Same North American specimens in every panel. Negative differences favor the named strategy.",
            "Regional blocks group collection localities for descriptive sensitivity. Points are paired expected differences.")
    blocks = result["results"]["target_blocks"]
    ids = sorted(blocks, key=lambda item: (blocks[item], item))
    low, high = 0, 0
    for n, ax in zip(SIZES, axes, strict=True):
        for index in range(len(ids)):
            if sorted(set(blocks.values())).index(blocks[ids[index]]) % 2 == 0:
                ax.axhspan(index - .5, index + .5, color="#EDF2F6", linewidth=0)
        ax.axvline(0, color="#647482", linewidth=.8)
        for i, arm in enumerate(ARMS[1:]):
            values = derived["paired_contrasts"][str(n)][f"{arm}_minus_random"]["per_specimen_per_1000"]
            x = [values[key] for key in ids]
            low, high = min(low, *x), max(high, *x)
            ax.scatter(x, [j + (i - 1) * .18 for j in range(len(ids))], s=21,
                       color=COLORS[arm], marker=MARKERS[arm], zorder=3)
        ax.set_title(f"n = {n}")
        grid(ax, "x")
    axes[0].set_yticks(range(len(ids)), [f"{blocks[id_]}  /  {id_}" for id_ in ids])
    axes[0].set_ylim(len(ids) - .4, -.6)
    axes[0].set_xlim(low - .45, high + .45)
    fig.supxlabel(f"Difference from random ({UNITS.lower()})", y=.075, fontsize=9)
    fig.legend(handles=[handle(a) for a in ARMS[1:]], loc="upper center", bbox_to_anchor=(.61, .87), ncol=3, frameon=False)
    save(fig, output, "03_specimen_paired_differences")

    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.6), sharey=True)
    fig.subplots_adjust(left=.13, right=.98, top=.77, bottom=.21, wspace=.14)
    heading(fig, "4  Exploratory relationships with held-out representation",
            "Primary size n = 5. Each plotted point is one scored subset within a stratum.",
            "Reported r uses equal strategy mass and frozen subset weights. The associations are descriptive.")
    exploratory = derived["exploratory_associations"]["5"]["pooled_equal_arm"]
    for ax, column, key, xlabel in zip(axes, (3, 2), ("within_discovery_mean_per_1000", "metadata_pairwise_mean"),
                                      ("Within-discovery mean mismatch per 1,000", "Mean pairwise metadata distance"), strict=True):
        for arm in ARMS:
            vals = outcomes[5, arm]
            ax.scatter([x[column] for x in vals], [x[0] for x in vals],
                       color=COLORS[arm], marker=MARKERS[arm], s=43 if arm == "metadata_maximin" else 9,
                       alpha=1 if arm == "metadata_maximin" else .30, linewidths=0,
                       zorder=4 if arm == "metadata_maximin" else 3)
        ax.set(xlabel=xlabel, title=f"Weighted r = {exploratory[key]['weighted_pearson_r']:+.3f}")
        grid(ax)
    axes[0].set_ylabel(f"Held-out {UNITS.lower()}")
    fig.legend(handles=[handle(a) for a in ARMS], loc="upper center", bbox_to_anchor=(.57, .865), ncol=4, frameon=False)
    save(fig, output, "04_proxy_associations")

    fig, ax = plt.subplots(figsize=(7.8, 4.5))
    fig.subplots_adjust(left=.24, right=.95, top=.78, bottom=.20)
    heading(fig, "5  Primary size versus the full-discovery benchmark",
            "Mean and worst specimen distances at n = 5; benchmark uses all 38 discovery specimens.",
            "Non-deterministic arms average the mean and maximum across their own subset distributions.")
    ordered = ("full_discovery", "metadata_maximin", "random", "chronological", "geographic")
    for i, arm in enumerate(ordered):
        row = benchmark if arm == "full_discovery" else primary[5, arm]
        lo = row["mean_nearest_mean_per_1000"]
        hi = row["worst_nearest_mean_per_1000"]
        ax.plot((lo, hi), (i, i), color=COLORS[arm], linewidth=1.5)
        ax.scatter(lo, i, s=44, color=COLORS[arm], zorder=3)
        ax.scatter(hi, i, s=44, facecolors="white", edgecolors=COLORS[arm], linewidths=1.5, zorder=3)
        ax.annotate(f"{lo:.2f}", (lo, i), xytext=(-8, 0), textcoords="offset points", ha="right", va="center", fontsize=8)
        ax.annotate(f"{hi:.2f}", (hi, i), xytext=(8, 0), textcoords="offset points", va="center", fontsize=8)
    ax.set(yticks=range(len(ordered)), yticklabels=[LABELS[a] for a in ordered], xlabel=UNITS, xlim=(3.05, 12.35), ylim=(4.55, -.55))
    grid(ax, "x")
    ax.legend(handles=[Line2D([], [], marker="o", color="#344456", linestyle="None", label="Mean nearest"),
                       Line2D([], [], marker="o", markerfacecolor="white", color="#344456", linestyle="None", label="Worst nearest")],
              loc="upper right", bbox_to_anchor=(1, 1.16), ncol=2, frameon=False)
    save(fig, output, "05_full_pool_benchmark")

    fig, ax = plt.subplots(figsize=(7.8, 4.6))
    fig.subplots_adjust(left=.15, right=.97, top=.76, bottom=.20)
    heading(fig, "6  Internal pilot and final holdout give different rankings",
            "Metadata maximin minus uniform random. Values below zero favor maximin.",
            "Pilot folds withheld Eurasian localities and shared training specimens. Final evaluation withheld North America.")
    pilot = json.loads(Path("PILOT_RESULTS.json").read_text(encoding="utf-8"))["folds"]
    overlays = [("Bykovsky pilot", "#9C4C2D", "s", [1000 * pilot["bykovsky"]["paired_metadata_minus_comparator"][str(n)]["random"]["specimen_weighted_mean"] for n in SIZES]),
                ("Pineyveem–Lyakhovsky pilot", "#725397", "^", [1000 * pilot["pineyveem_lyakhovsky"]["paired_metadata_minus_comparator"][str(n)]["random"]["specimen_weighted_mean"] for n in SIZES]),
                ("North American holdout", COLORS["metadata_maximin"], "D", [primary[n, "metadata_maximin"]["delta_vs_random_per_1000"] for n in SIZES])]
    ax.axhline(0, color="#7A8793", linewidth=1)
    for label, color, marker, values in overlays:
        ax.plot(SIZES, values, label=label, color=color, marker=marker, linewidth=2, markersize=5)
    ax.set(xlabel="Selected discovery specimens", ylabel="Difference per 1,000 callable sites", xticks=SIZES)
    ax.legend(loc="upper center", bbox_to_anchor=(.5, 1.19), ncol=3, frameon=False, fontsize=8)
    grid(ax)
    save(fig, output, "06_pilot_vs_final_holdout")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("."))
    parser.add_argument("--output", type=Path, default=Path("figures"))
    args = parser.parse_args()
    main(args.input, args.output)
