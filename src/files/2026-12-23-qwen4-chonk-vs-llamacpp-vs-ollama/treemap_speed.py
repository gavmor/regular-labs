#!/usr/bin/env python3
"""Treemap of decode tok/s: groups = model, tiles = engine; one area scale across the whole chart.

Run: uv run --with squarify --with matplotlib python treemap_speed.py absolute.json out.png
absolute.json rows: {"model", "engine", "decode"} (32K context, median over prompts), plus the author's claim.
"""
import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import squarify  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

W, H = 100.0, 60.0
COLORS = {"stock": "#9ca3af", "chonk": "#2563eb", "chonk+prefetch": "#d97706", "Ollama": "#16a34a"}
CLAIM = {"stock": "#d1d5db", "chonk": "#93c5fd"}

rows = json.load(open(sys.argv[1]))
NAMES = {"chonk-prefetch": "chonk+prefetch", "ollama": "Ollama"}
groups = {}
for r in rows:
    groups.setdefault(r["model"], []).append({"engine": NAMES.get(r["engine"], r["engine"]), "v": r["decode"], "claim": False})
groups["NemoChonk 95B: author's claim"] = [{"engine": "stock", "v": 28.0, "claim": True},
                                           {"engine": "chonk", "v": 107.9, "claim": True}]

order = sorted(groups, key=lambda g: -sum(t["v"] for t in groups[g]))
sizes = squarify.normalize_sizes([sum(t["v"] for t in groups[g]) for g in order], W, H)
boxes = squarify.squarify(sizes, 0, 0, W, H)

fig, ax = plt.subplots(figsize=(12, 7.6))
ax.set_xlim(0, W)
ax.set_ylim(H, 0)
ax.axis("off")
HEADER = 3.2
for g, b in zip(order, boxes):
    x, y, dx, dy = b["x"], b["y"], b["dx"], b["dy"]
    tiles = sorted(groups[g], key=lambda t: -t["v"])
    inner_h = dy - HEADER
    tsizes = squarify.normalize_sizes([t["v"] for t in tiles], dx, inner_h)
    # areas inside a group are proportional to tok/s; box sizes across groups follow each group's summed tok/s,
    # less a fixed-height header strip, so cross-group area comparison is approximate (the caption says so).
    stock = next((t["v"] for t in tiles if t["engine"] == "stock"), None)
    for t, tb in zip(tiles, squarify.squarify(tsizes, x, y + HEADER, dx, inner_h)):
        color = (CLAIM if t["claim"] else COLORS)[t["engine"]]
        ax.add_patch(Rectangle((tb["x"], tb["y"]), tb["dx"], tb["dy"], facecolor=color, edgecolor="white", linewidth=3,
                               hatch="//" if t["claim"] else None, alpha=0.95))
        ratio = t["v"] / stock
        txt = f"{t['engine']}\n{t['v']:.0f} tok/s\n{ratio:.2f}\u00d7" if t["engine"] != "stock" else f"stock\n{t['v']:.0f} tok/s"
        small = min(tb["dx"], tb["dy"]) < 9
        ax.text(tb["x"] + tb["dx"] / 2, tb["y"] + tb["dy"] / 2, txt, ha="center", va="center",
                color="black" if t["engine"] == "stock" or t["claim"] else "white",
                fontsize=9 if small else 12, fontweight="bold" if t["engine"] != "stock" else "normal")
    ax.text(x + 0.6, y + HEADER / 2, g, ha="left", va="center", fontsize=11, fontweight="bold", color="#111827")
    ax.add_patch(Rectangle((x, y), dx, dy, fill=False, edgecolor="#111827", linewidth=1.2))

fig.suptitle("chonk's lead over stock llama.cpp: 1.7\u00d7 on NemoChonk, 1.02\u20131.04\u00d7 on Qwen; Ollama 0.73\u00d7", fontsize=15,
             fontweight="bold", x=0.02, ha="left", y=0.985)
fig.text(0.02, 0.925, "Within each model box, tile area is proportional to decode tok/s. Labelled \u00d7 = speed relative to stock llama.cpp on the same model.\n"
         "32K context, one RTX 3090, median over five prompts. Hatched = the chonk author's own claim (108 vs 28 tok/s), not measured here.",
         fontsize=10, color="#4b5563", ha="left", va="top")
fig.subplots_adjust(left=0.02, right=0.98, top=0.86, bottom=0.02)
fig.savefig(sys.argv[2], dpi=140)
