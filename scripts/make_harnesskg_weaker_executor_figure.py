#!/usr/bin/env python3
"""Render the two-panel figure for the HarnessKG weaker-executor report.

Left: every fully evaluated candidate of each search run on its selection fold (100 items).
Right: the two seed builds and the winner of each run on the 240 held-out test items, against the
zero-shot and Haiku-selected-graph reference lines for the same executor.

    uv run --no-project --with matplotlib python make_harnesskg_weaker_executor_figure.py <run-dir> <out.svg>

<run-dir> holds out-seed{0,1,2}/{search_result.json,progress.jsonl} and test-summary.json.
"""
import json
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

GREEN, ORANGE, GREY, BLUE = "#2f6f4f", "#b4642f", "#7a7a7a", "#3b6ea5"
ORNITH = "ollama/hf.co/ornith-ai/Ornith-1.5-9B-GGUF:Q8_0"


def main():
    run_dir, out = Path(sys.argv[1]), Path(sys.argv[2])
    summary = json.loads((run_dir / "test-summary.json").read_text())
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.4), sharey=True)
    win_marker = {}

    for s in (0, 1, 2):
        res = json.loads((run_dir / f"out-seed{s}" / "search_result.json").read_text())
        promoted = set()
        for line in (run_dir / f"out-seed{s}" / "progress.jsonl").read_text().splitlines():
            m = re.match(r"promoted \w+ (\w{8})", json.loads(line)["message"])
            if m:
                promoted.add(m.group(1))
        cands = res["diagnostics"]["candidates"]
        full_n = max(c["vSel"]["items"] for c in cands)
        winner = res["specHash"][:8]
        win_marker[s] = "s" if winner in promoted else "^"
        # Slight horizontal offsets keep coincident points readable; every full evaluation is drawn.
        full = [c for c in cands if c["vSel"]["items"] == full_n]
        for k, c in enumerate(full):
            h, y = c["specHash"][:8], 100 * c["vSel"]["score"]
            x = s + (k - (len(full) - 1) / 2) * 0.11
            if c["generation"] == 0:
                ax1.scatter(x, y, s=70, facecolors="none", edgecolors=GREY, linewidths=1.6, zorder=3)
            else:
                ax1.scatter(x, y, s=46, marker="s" if h in promoted else "^", color=BLUE, zorder=3)
            if h == winner:
                ax1.scatter(x, y, s=190, marker="o", facecolors="none", edgecolors=GREEN, linewidths=2.2, zorder=4)

    run = {r["run"]: r for r in summary["runs"]}
    for s, r in run.items():
        t = r["test"]
        ax2.scatter(s - 0.13, 100 * t[r["other_seed"]]["acc"], s=70, facecolors="none", edgecolors=GREY, linewidths=1.6, zorder=3)
        ax2.scatter(s, 100 * t[r["better_seed"]]["acc"], s=70, facecolors="none", edgecolors=GREY, linewidths=1.6, zorder=3)
        ax2.scatter(s + 0.13, 100 * t[r["winner"]]["acc"], s=46, marker=win_marker[s], color=BLUE, zorder=3)
        ax2.scatter(s + 0.13, 100 * t[r["winner"]]["acc"], s=190, facecolors="none", edgecolors=GREEN, linewidths=2.2, zorder=4)

    arms = summary["arms"]
    zs = arms.get(f"{ORNITH}|zeroshot")
    hg = arms.get(f"{ORNITH}|haiku-graph")
    if zs:
        ax2.axhline(100 * zs["acc"], color=ORANGE, linestyle="--", linewidth=1.3, label=f"zero-shot ({100*zs['acc']:.1f}%)")
    if hg:
        ax2.axhline(100 * hg["acc"], color=GREY, linestyle=":", linewidth=1.5, label=f"Haiku-selected graph ({100*hg['acc']:.1f}%)")

    ax1.scatter([], [], s=70, facecolors="none", edgecolors=GREY, linewidths=1.6, label="generation-0 seed build")
    ax1.scatter([], [], s=46, marker="s", color=BLUE, label="promoted candidate")
    ax1.scatter([], [], s=46, marker="^", color=BLUE, label="completed by end top-up")
    ax1.scatter([], [], s=190, facecolors="none", edgecolors=GREEN, linewidths=2.2, label="run's winner")
    ax1.set_title("Selection fold V_sel (100 items, own partition per run)", fontsize=11)
    ax1.set_ylabel("accuracy (%)")
    ax1.legend(fontsize=8, loc="lower right")
    ax2.set_title("Held-out test (240 items): seeds and winner", fontsize=11)
    ax2.legend(fontsize=8, loc="lower right")
    for ax in (ax1, ax2):
        ax.set_xticks([0, 1, 2])
        ax.set_xticklabels(["seed 0", "seed 1", "seed 2"])
        ax.set_xlim(-0.5, 2.5)
        ax.grid(axis="y", alpha=0.25)
        ax.spines[["top", "right"]].set_visible(False)
    ax1.set_ylim(50, 92)

    fig.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, format="svg")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
