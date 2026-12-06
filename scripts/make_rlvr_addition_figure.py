#!/usr/bin/env python3
"""Render the two-panel figure for the RLVR addition smoke report.

Left: paired held-out outcomes (both correct / gained / lost / both wrong).
Right: per-step mean reward, with steps whose groups all scored identically marked.

    uv run --no-project --with matplotlib python make_figure.py <run-dir> <out.svg>
"""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def per_step_rewards(log_path):
    steps = []
    for line in Path(log_path).read_text(errors="ignore").split("\n"):
        line = line.strip()
        if line.startswith("{") and "'reward':" in line:
            try:
                steps.append(json.loads(line.replace("'", '"')))
            except json.JSONDecodeError:
                continue
    return steps


def main():
    run_dir, out = Path(sys.argv[1]), Path(sys.argv[2])
    base = json.loads((run_dir / "baseline.json").read_text())
    post = json.loads((run_dir / "post.json").read_text())
    steps = per_step_rewards(run_dir / "train.log")

    b = {(r["a"], r["b"]): r["correct"] for r in base["records"]}
    p = {(r["a"], r["b"]): r["correct"] for r in post["records"]}
    both = sum(1 for k in b if b[k] and p[k])
    gained = sum(1 for k in b if not b[k] and p[k])
    lost = sum(1 for k in b if b[k] and not p[k])
    neither = sum(1 for k in b if not b[k] and not p[k])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))
    colors = ["#2f6f4f", "#4f9d69", "#b4642f", "#7a7a7a"]
    labels = ["correct before and after", "wrong before, correct after",
              "correct before, wrong after", "wrong in both"]
    values = [both, gained, lost, neither]
    bars = ax1.bar(range(4), values, color=colors)
    ax1.set_xticks(range(4))
    ax1.set_xticklabels(["both", "gained", "lost", "neither"], fontsize=9)
    ax1.set_ylabel("held-out pairs (of 64)")
    ax1.set_title("Paired outcome on the same 64 pairs", fontsize=11)
    ax1.set_ylim(0, 60)
    for bar, v in zip(bars, values):
        ax1.text(bar.get_x() + bar.get_width() / 2, v + 0.8, str(v),
                 ha="center", fontsize=10, fontweight="bold")

    xs = [i + 1 for i in range(len(steps))]
    means = [s["reward"] for s in steps]
    ax2.plot(xs, means, color="#2f6f4f", marker="o", markersize=4, linewidth=1.6)
    zero_var = [x for x, s in zip(xs, steps) if s.get("frac_reward_zero_std") == 1.0]
    zero_means = [s["reward"] for s in steps if s.get("frac_reward_zero_std") == 1.0]
    ax2.scatter(zero_var, zero_means, s=70, facecolors="none", edgecolors="#b4642f",
                linewidths=1.4, zorder=5, label="all 4 completions scored the same")
    ax2.set_xlabel("GRPO step")
    ax2.set_ylabel("mean reward in step")
    ax2.set_ylim(-0.05, 1.1)
    ax2.set_xticks(range(1, len(steps) + 1, 3))
    ax2.set_title("Training reward per step (16 steps)", fontsize=11)
    ax2.grid(alpha=0.25)
    ax2.legend(fontsize=8, loc="lower right")

    for ax in (ax1, ax2):
        ax.spines[["top", "right"]].set_visible(False)

    fig.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, format="svg")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
