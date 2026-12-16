#!/usr/bin/env python3
"""Accuracy against cost for the 9B executor, with the Pareto frontier of each cost.

Left panel: accuracy on the 240 held-out test items against median seconds per query, measured on
the same 48 items with the card to itself. Right panel: the same accuracy against the time it takes
to build the memory. The frontier in each panel joins the arms that no cheaper arm matches or beats.
Whiskers are 95% Wilson intervals.

    uv run --no-project --with matplotlib python make_harnesskg_cost_frontier_figure.py <files-dir> <out.svg>

<files-dir> holds test-items.json, costs.json and test-summary.json.
"""
import json
import sys
from math import sqrt
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

GREEN, ORANGE, GREY, BLUE, PURPLE = "#2f6f4f", "#b4642f", "#7a7a7a", "#3b6ea5", "#7b5ea7"
ORNITH = "ollama/hf.co/ornith-ai/Ornith-1.5-9B-GGUF:Q8_0"
NO_EXECUTOR = "none"

GROUPS = [
    ("no memory", ORANGE, "o"),
    ("training items, no graph", GREEN, "s"),
    ("Pi memory extension", PURPLE, "D"),
    ("generation-0 graph", GREY, "o"),
    ("search winner", BLUE, "^"),
]
NAMES = {
    "zeroshot": ("zero-shot prompt", 0),
    "pi-none": ("Pi, no tools", 0),
    "nn-label": ("nearest neighbour's label", 1),
    "knn": ("nearest-neighbour examples", 1),
    "fewshot": ("few-shot, all 120", 1),
    "pi-memory": ("pi-memory", 2),
    "pi-mem": ("pi-mem", 2),
    "pi-mem0": ("pi-mem0", 2),
    "haiku-graph": ("graph selected under Haiku", 3),
}


# Offset in points and horizontal anchor of each frontier label, per panel.
LABELS = {
    ("query_s", "nn-label"): ((8, 7), "left"),
    ("query_s", "fewshot"): ((-8, 8), "right"),
    ("query_s", "seed0:5c0cec00"): ((-9, 9), "right"),
    ("query_s", "pi-mem0"): ((0, 12), "center"),
    ("build_s", "fewshot"): ((9, 8), "left"),
    ("build_s", "seed0:5c0cec00"): ((-9, 9), "right"),
    ("build_s", "pi-memory"): ((16, -30), "left"),
    ("build_s", "pi-mem0"): ((-4, 14), "right"),
}


def wilson(k, n, z=1.96):
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half


def frontier(points):
    """Arms that no arm of equal or lower cost matches or beats, cheapest first."""
    best, out = -1.0, []
    for p in sorted(points, key=lambda p: (p["x"], -p["acc"])):
        if p["acc"] > best:
            out.append(p)
            best = p["acc"]
    return out


def minutes(s):
    return f"{s:.0f} s" if s < 90 else f"{s / 60:.0f} min" if s < 5400 else f"{s / 3600:.1f} h"


def main():
    files, out = Path(sys.argv[1]), Path(sys.argv[2])
    costs = json.loads((files / "costs.json").read_text())["arms"]
    winners = {f"seed{r['run']}:{r['winner']}" for r in json.loads((files / "test-summary.json").read_text())["runs"]}
    # A call that errors or does not parse has no usable score and counts as wrong.
    hits = {
        arm["mode"]: [bool(r.get("score")) for r in arm["rows"]]
        for arm in json.loads((files / "test-items.json").read_text())
        if arm["model"] in (ORNITH, NO_EXECUTOR)
    }

    arms = []
    for mode, c in costs.items():
        h = hits[mode]
        k, n = sum(h), len(h)
        lo, hi = wilson(k, n)
        if mode in NAMES:
            label, group = NAMES[mode]
        else:
            run, spec = mode.split(":")
            group = 4 if mode in winners else 3
            label = f"{run.replace('seed', 'seed ')} {'winner' if group == 4 else 'build'} {spec}"
        arms.append({"mode": mode, "label": label, "group": group, "acc": 100 * k / n, "lo": 100 * lo, "hi": 100 * hi, "query_s": c["query_s"], "build_s": c["build_s"]})

    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.6), sharey=True)
    panels = [
        (axes[0], "query_s", "median seconds per query, card to itself", "Cost of answering one query"),
        (axes[1], "build_s", "time to build the memory", "Cost of building the memory"),
    ]
    for ax, key, xlabel, title in panels:
        pts = [dict(a, x=a[key]) for a in arms]
        front = frontier(pts)
        on = {p["mode"] for p in front}
        ax.step([p["x"] for p in front] + [max(p["x"] for p in pts) * 1.15], [p["acc"] for p in front] + [front[-1]["acc"]], where="post", color="black", linewidth=1.3, zorder=2)
        for p in pts:
            _, colour, marker = GROUPS[p["group"]]
            ax.errorbar(p["x"], p["acc"], yerr=[[p["acc"] - p["lo"]], [p["hi"] - p["acc"]]], color=colour, alpha=0.35, linewidth=1, capsize=0, zorder=1)
            ax.scatter(p["x"], p["acc"], s=70 if p["mode"] in on else 42, marker=marker, color=colour, edgecolor="black" if p["mode"] in on else "none", linewidth=1.2, zorder=3)
        for p in front:
            offset, anchor = LABELS.get((key, p["mode"]), ((7, 8), "left"))
            far = abs(offset[1]) > 20
            ax.annotate(p["label"], (p["x"], p["acc"]), textcoords="offset points", xytext=offset, ha=anchor, fontsize=8.5, arrowprops={"arrowstyle": "-", "color": "black", "linewidth": 0.6} if far else None)
        print(f"{title}: frontier")
        for p in front:
            print(f"  {p['label']:32s} {p['acc']:.1f}%  {p['x']:.2f}" + (f"  ({minutes(p['x'])})" if key == "build_s" else " s"))
        dominated = sorted((p for p in pts if p["mode"] not in on), key=lambda p: p["x"])
        print("  off the frontier: " + "; ".join(f"{p['label']} {p['acc']:.1f}% at {p['x']:.2f}" for p in dominated))
        ax.set_xlabel(xlabel)
        ax.set_title(title, fontsize=11, loc="left")
        ax.grid(alpha=0.25)
        ax.spines[["top", "right"]].set_visible(False)

    axes[0].set_ylabel("accuracy on the 240 held-out test items (%)")
    axes[0].set_ylim(48, 92)
    axes[0].set_xlim(-0.3, max(a["query_s"] for a in arms) * 1.12)
    # Build time spans zero to hours: linear to one minute, logarithmic beyond.
    axes[1].set_xscale("symlog", linthresh=60, linscale=0.3)
    axes[1].set_xlim(-12, max(a["build_s"] for a in arms) * 1.6)
    ticks = [0, 60, 180, 300, 1800, 7200]
    axes[1].set_xticks(ticks)
    axes[1].set_xticklabels(["0", "1 min", "3 min", "5 min", "30 min", "2 h"])
    axes[1].minorticks_off()
    handles = [plt.Line2D([], [], marker=m, color=c, linestyle="none", markersize=7, label=name) for name, c, m in GROUPS]
    handles.append(plt.Line2D([], [], color="black", linewidth=1.3, label="Pareto frontier"))
    axes[1].legend(handles=handles, loc="lower right", fontsize=8.5, frameon=True)

    fig.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, format="svg")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
