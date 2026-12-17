#!/usr/bin/env python3
"""Prequential stream on the 9B executor: accuracy as the stream goes, and over the whole stream.

Left panel: accuracy over a trailing window of stream items, one line per arm. Every arm answers the
same items in the same order, each before its label is revealed. Right panel: accuracy over the whole
stream with 95% Wilson intervals.

    uv run --no-project --with matplotlib python make_harnesskg_stream_figure.py <files-dir> <out.svg>

<files-dir> holds stream-items.json and stream-order.json.
"""
import json
import sys
from math import sqrt
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

GREEN, ORANGE, BLUE, PURPLE = "#2f6f4f", "#b4642f", "#3b6ea5", "#7b5ea7"
WINDOW = 40
# name in stream-items.json -> (label, colour, line style, line width)
ARMS = {
    "none": ("empty context", ORANGE, "-", 1.3),
    "pi-none": ("Pi agent, no tools", ORANGE, "--", 1.3),
    "nn-label": ("nearest neighbour's label, no executor", GREEN, ":", 1.5),
    "knn": ("nearest-neighbour examples", GREEN, "--", 1.5),
    "fewshot": ("few-shot, every revealed case", GREEN, "-", 1.5),
    "pi-memory": ("Pi agent + pi-memory", PURPLE, "-", 1.5),
    "pi-mem": ("Pi agent + pi-mem", PURPLE, "--", 1.5),
    "pi-mem0": ("Pi agent + pi-mem0", PURPLE, ":", 1.7),
    "hkg-online": ("HarnessKG online", BLUE, "-", 2.4),
}


def wilson(k, n, z=1.96):
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half


def pct(k, n):
    return f"{int(1000 * k / n + 0.5) / 10:.1f}"


def main():
    files, out = Path(sys.argv[1]), Path(sys.argv[2])
    scores = {a["mode"]: [bool(r["score"]) for r in a["rows"]] for a in json.loads((files / "stream-items.json").read_text())}
    order = json.loads((files / "stream-order.json").read_text())
    n = len(order["labels"])
    seen, last_new = set(), 0
    for i, label in enumerate(order["labels"]):
        if label not in seen:
            seen.add(label)
            last_new = i + 1

    fig, (curve, bars) = plt.subplots(1, 2, figsize=(13, 6.4), gridspec_kw={"width_ratios": [1.55, 1]})
    for name, (label, colour, style, width) in ARMS.items():
        s = scores[name]
        xs = list(range(WINDOW, n + 1))
        ys = [100 * sum(s[i - WINDOW:i]) / WINDOW for i in xs]
        curve.plot(xs, ys, color=colour, linestyle=style, linewidth=width, label=label, zorder=3 if name == "hkg-online" else 2)
    curve.axvline(last_new, color="black", linewidth=0.8, alpha=0.5)
    curve.text(last_new + 2, 3, f"all {len(seen)} diagnoses revealed", fontsize=8.5, alpha=0.8)
    curve.set_xlim(WINDOW, n)
    curve.set_ylim(0, 100)
    curve.set_xlabel(f"stream position (accuracy over the {WINDOW} items up to it)")
    curve.set_ylabel("accuracy (%)")
    curve.set_title("As the stream goes", fontsize=11, loc="left")
    curve.grid(alpha=0.25)
    curve.spines[["top", "right"]].set_visible(False)
    curve.legend(fontsize=8.5, loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=3, frameon=False)

    ranked = sorted(ARMS, key=lambda a: sum(scores[a]))
    for y, name in enumerate(ranked):
        label, colour, style, _ = ARMS[name]
        k = sum(scores[name])
        lo, hi = wilson(k, n)
        hollow = name == "nn-label"
        bars.barh(y, 100 * k / n, height=0.7, color="none" if hollow else colour, edgecolor=colour, hatch="///" if hollow else None, alpha=0.85, zorder=2)
        bars.errorbar(100 * k / n, y, xerr=[[100 * (k / n - lo)], [100 * (hi - k / n)]], color="black", capsize=3, linewidth=1.1, zorder=3)
        bars.text(102, y, f"{k}/{n}  {pct(k, n)}%", va="center", fontsize=9, clip_on=False)
        print(f"{label:40s} {k}/{n} {pct(k, n)}%  CI {100 * lo:.1f}-{100 * hi:.1f}")
    bars.set_yticks(range(len(ranked)))
    bars.set_yticklabels([ARMS[a][0] for a in ranked], fontsize=9)
    bars.set_xlim(0, 100)
    bars.set_xlabel(f"accuracy over all {n} stream items (%), 95% Wilson interval")
    bars.set_title("Over the whole stream", fontsize=11, loc="left")
    bars.grid(axis="x", alpha=0.25)
    bars.spines[["top", "right"]].set_visible(False)

    fig.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, format="svg", bbox_inches="tight")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
