#!/usr/bin/env python3
"""Summarize bench.json (qwen3next-engine-ab run 2) and draw the decode figure.

Statistic everywhere: per load, the median over that load's 3 requests of a prompt; the table
reports the median of the two loads, the figure plots both loads.
Usage: make_figure.py data/bench.json summary.json decode.svg
"""
import json
import statistics as st
import sys
from collections import defaultdict

ARMS = ["stock", "chonk", "chonk-prefetch"]
COLORS = {"stock": "#6b7280", "chonk": "#2563eb", "chonk-prefetch": "#d97706"}
PROMPTS = ["P1-diverse-4k", "P3-diverse-14k", "P2-repeated-14k", "P3L-diverse-31k", "P2L-repeated-31k"]


def per_load(bench):
    out = defaultdict(lambda: {"decode": [], "prefill": [], "tokens": set()})
    for s in bench["stages"]:
        if s["arm"] not in ARMS or s["status"] != "ok":
            continue
        for p in {q["prompt"] for q in s["requests"]}:
            rs = [q for q in s["requests"] if q["prompt"] == p and q.get("ok")]
            cell = out[(s["arm"], p)]
            cell["decode"].append(st.median(q["decode_tok_s"] for q in rs))
            cell["prefill"].append(st.median(q["prefill_tok_s"] for q in rs))
            cell["tokens"].update(q["content_sha256"] for q in rs)
    return out


def summarize(bench):
    cells = per_load(bench)
    rows = []
    for p in PROMPTS:
        row = {"prompt": p}
        for a in ARMS:
            c = cells[(a, p)]
            row[a] = {"decode_loads": [round(x, 2) for x in c["decode"]],
                      "decode": round(st.median(c["decode"]), 2),
                      "prefill": round(st.median(c["prefill"]), 1),
                      "floor_pct": round(abs(c["decode"][0] - c["decode"][1]) / min(c["decode"]) * 100, 2)}
        for a in ("chonk", "chonk-prefetch"):
            row[f"{a}_vs_stock_decode"] = round(row[a]["decode"] / row["stock"]["decode"], 3)
            row[f"{a}_vs_stock_prefill"] = round(row[a]["prefill"] / row["stock"]["prefill"], 3)
        row["identical_text_across_llamacpp_arms"] = len(
            set().union(*(cells[(a, p)]["tokens"] for a in ARMS))) == 1
        rows.append(row)
    oll = defaultdict(list)
    for s in bench["stages"]:
        if s["arm"] != "ollama":
            continue
        for q in s["requests"]:
            if q.get("ok"):
                oll[q["prompt"]].append((q["prefill_tok_s"], q["predicted_n"]))
    ollama = {p: {"prefill_median": round(st.median(x for x, _ in v), 1), "n": len(v),
                  "predicted_tokens_max": max(n for _, n in v)} for p, v in oll.items()}
    return {"rows": rows, "ollama": ollama}


def svg(summary):
    W, H, L, B, T = 980, 420, 70, 60, 40
    vmax = 130
    gw = (W - L - 20) / len(PROMPTS)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="sans-serif" font-size="12">',
           f'<rect width="{W}" height="{H}" fill="white"/>',
           f'<text x="{L}" y="22" font-size="14" font-weight="bold">Decode tok/s at 32K context, Qwen3-Next-80B-A3B Q4_K_M, one RTX 3090 (both loads plotted)</text>']
    for v in range(0, vmax + 1, 20):
        y = H - B - (H - B - T) * v / vmax
        out.append(f'<line x1="{L}" y1="{y:.1f}" x2="{W - 20}" y2="{y:.1f}" stroke="#e5e7eb"/>')
        out.append(f'<text x="{L - 8}" y="{y + 4:.1f}" text-anchor="end">{v}</text>')
    for i, row in enumerate(summary["rows"]):
        x0 = L + i * gw + gw * 0.12
        bw = gw * 0.22
        for j, a in enumerate(ARMS):
            x = x0 + j * (bw + 6)
            m = row[a]["decode"]
            h = (H - B - T) * m / vmax
            out.append(f'<rect x="{x:.1f}" y="{H - B - h:.1f}" width="{bw:.1f}" height="{h:.1f}" fill="{COLORS[a]}" opacity="0.85"/>')
            out.append(f'<text x="{x + bw / 2:.1f}" y="{H - B - h - 6:.1f}" text-anchor="middle">{m:.1f}</text>')
            for k, d in enumerate(row[a]["decode_loads"]):
                cy = H - B - (H - B - T) * d / vmax
                out.append(f'<circle cx="{x + bw * (0.3 + 0.4 * k):.1f}" cy="{cy:.1f}" r="3" fill="black"/>')
        out.append(f'<text x="{x0 + 1.5 * bw:.1f}" y="{H - B + 18}" text-anchor="middle">{row["prompt"]}</text>')
    for j, a in enumerate(ARMS):
        lx = L + j * 150
        out.append(f'<rect x="{lx}" y="{H - 24}" width="12" height="12" fill="{COLORS[a]}"/>')
        out.append(f'<text x="{lx + 18}" y="{H - 14}">{a}</text>')
    out.append("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    bench = json.load(open(sys.argv[1]))
    summary = summarize(bench)
    json.dump(summary, open(sys.argv[2], "w"), indent=1)
    open(sys.argv[3], "w").write(svg(summary))
    print(json.dumps(summary, indent=1))
