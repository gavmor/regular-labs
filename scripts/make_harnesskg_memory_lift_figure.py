#!/usr/bin/env python3
"""Render the memory-against-no-memory figure for the HarnessKG weaker-executor report.

One bar per context given to the 9B executor on the 240 held-out test items: no memory, three
baselines that use the training items without a graph (one of them with no executor call), Pi with
no tools and with each of three general memory extensions, the graph selected under Haiku 4.5, and
each search run's two seed builds and winner. Whiskers are 95% Wilson intervals; the right-hand
column is the paired count against no memory on the same items.

    uv run --no-project --with matplotlib python make_harnesskg_memory_lift_figure.py <files-dir> <out.svg>

<files-dir> holds the report's published test-items.json and test-summary.json.
"""
import json
import sys
from math import comb, sqrt
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

GREEN, ORANGE, GREY, BLUE, PURPLE = "#2f6f4f", "#b4642f", "#7a7a7a", "#3b6ea5", "#7b5ea7"
ORNITH = "ollama/hf.co/ornith-ai/Ornith-1.5-9B-GGUF:Q8_0"
NO_EXECUTOR = "none"
OPS = {"mutate": "mutation", "crossover": "crossover"}


def wilson(k, n, z=1.96):
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half


def pct(k, n):
    # Round half up so 195/240 reads 81.3, as in the report's tables.
    return f"{int(1000 * k / n + 0.5) / 10:.1f}"


def sign_test(gained, lost):
    n, k = gained + lost, min(gained, lost)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2**n) if n else 1.0


def main():
    files, out = Path(sys.argv[1]), Path(sys.argv[2])
    summary = json.loads((files / "test-summary.json").read_text())
    # A call that errors or does not parse has no usable score and counts as wrong.
    hits = {
        arm["mode"]: {r["index"]: bool(r.get("score")) for r in arm["rows"]}
        for arm in json.loads((files / "test-items.json").read_text())
        if arm["model"] in (ORNITH, NO_EXECUTOR)
    }
    base = hits["zeroshot"]

    arms = [
        ("no memory", "zeroshot", ORANGE),
        ("nearest neighbour's label, no executor", "nn-label", GREEN),
        ("nearest-neighbour examples, same budget", "knn", GREEN),
        ("few-shot, all 120 training items", "fewshot", GREEN),
        ("Pi agent, no tools", "pi-none", ORANGE),
        ("Pi agent + pi-memory", "pi-memory", PURPLE),
        ("Pi agent + pi-mem", "pi-mem", PURPLE),
        ("Pi agent + pi-mem0", "pi-mem0", PURPLE),
        ("graph selected under Haiku 4.5", "haiku-graph", GREY),
    ]
    breaks = {1, 4, 8, 9}
    for r in summary["runs"]:
        s = r["run"]
        arms += [
            (f"seed {s} · build {r['other_seed']}", f"seed{s}:{r['other_seed']}", GREY),
            (f"seed {s} · build {r['better_seed']}", f"seed{s}:{r['better_seed']}", GREY),
            (f"seed {s} · winner {r['winner']} ({OPS[r['winner_op']]})", f"seed{s}:{r['winner']}", BLUE),
        ]
        breaks.add(len(arms))

    fig, ax = plt.subplots(figsize=(10.5, 8.2))
    y, ticks = 0.0, []
    for i, (label, mode, colour) in enumerate(arms):
        if i in breaks:
            y += 0.55
        h = hits[mode]
        n, k = len(h), sum(h.values())
        lo, hi = wilson(k, n)
        gained = sum(h[j] and not base[j] for j in h)
        lost = sum(base[j] and not h[j] for j in h)
        # The one arm that makes no executor call is drawn hollow.
        hollow = mode == "nn-label"
        ax.barh(y, 100 * k / n, height=0.72, color="none" if hollow else colour, edgecolor=colour, hatch="///" if hollow else None, alpha=0.85, zorder=2)
        ax.errorbar(100 * k / n, y, xerr=[[100 * (k / n - lo)], [100 * (hi - k / n)]], color="black", capsize=3, linewidth=1.1, zorder=3)
        paired = "" if mode == "zeroshot" else f"    +{gained} / −{lost}"
        ax.text(102, y, f"{k}/{n}  {pct(k, n)}%{paired}", va="center", fontsize=9, clip_on=False)
        print(f"{label:46s} {k}/{n} {pct(k, n)}%  CI {100*lo:.1f}-{100*hi:.1f}  +{gained}/-{lost}  p={sign_test(gained, lost):.1e}")
        ticks.append((y, label))
        y += 1.0

    zs = 100 * sum(base.values()) / len(base)
    ax.axvline(zs, color=ORANGE, linestyle="--", linewidth=1.2, zorder=1)
    ax.text(102, -0.95, "correct          gained / lost against no memory", fontsize=8.5, color=GREY, clip_on=False)
    ax.set_yticks([t for t, _ in ticks])
    ax.set_yticklabels([lab for _, lab in ticks], fontsize=9)
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("accuracy on the 240 held-out test items (%), 95% Wilson interval")
    ax.set_title("Ornith 1.5 9B: no memory, the training items alone, Pi's memory extensions, and each HarnessKG graph", fontsize=11, loc="left")
    ax.grid(axis="x", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)

    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, format="svg", bbox_inches="tight")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
