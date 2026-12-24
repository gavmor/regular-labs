#!/usr/bin/env python3
"""Grouped-bar SVG of decode tok/s per prompt from summarize_ab.py output; both loads plotted as dots.
Usage: make_ab_figure.py summary.json out.svg "title"
"""
import json
import sys

COLORS = {"stock": "#6b7280", "chonk": "#2563eb", "chonk-prefetch": "#d97706", "ollama": "#16a34a",
          "stock-ple": "#0891b2", "stock-ple-mtp": "#dc2626"}
ORDER = ["stock", "stock-ple", "stock-ple-mtp", "chonk", "chonk-prefetch", "ollama"]


def svg(summary, title):
    arms = [a for a in ORDER if a in summary["arms"]]
    rows = summary["rows"]
    vmax = max(v["decode"] for r in rows for v in r["arms"].values()) * 1.15
    vmax = float(int(vmax / 20 + 1) * 20)
    W, H, L, B, T = 980, 420, 70, 60, 40
    gw = (W - L - 20) / len(rows)
    bw = gw * 0.8 / len(arms) - 4
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="sans-serif" font-size="12">',
           f'<rect width="{W}" height="{H}" fill="white"/>',
           f'<text x="{L}" y="22" font-size="14" font-weight="bold">{title}</text>']
    v = 0.0
    while v <= vmax:
        y = H - B - (H - B - T) * v / vmax
        out.append(f'<line x1="{L}" y1="{y:.1f}" x2="{W - 20}" y2="{y:.1f}" stroke="#e5e7eb"/>')
        out.append(f'<text x="{L - 8}" y="{y + 4:.1f}" text-anchor="end">{v:.0f}</text>')
        v += 20
    for i, row in enumerate(rows):
        x0 = L + i * gw + gw * 0.1
        for j, a in enumerate(arms):
            cell = row["arms"][a]
            x = x0 + j * (bw + 4)
            h = (H - B - T) * cell["decode"] / vmax
            out.append(f'<rect x="{x:.1f}" y="{H - B - h:.1f}" width="{bw:.1f}" height="{h:.1f}" fill="{COLORS[a]}" opacity="0.85"/>')
            out.append(f'<text x="{x + bw / 2:.1f}" y="{H - B - h - 6:.1f}" text-anchor="middle">{cell["decode"]:.1f}</text>')
            for k, d in enumerate(cell["decode_loads"]):
                cy = H - B - (H - B - T) * d / vmax
                out.append(f'<circle cx="{x + bw * (0.3 + 0.4 * k):.1f}" cy="{cy:.1f}" r="3" fill="black"/>')
        out.append(f'<text x="{x0 + len(arms) * (bw + 4) / 2:.1f}" y="{H - B + 18}" text-anchor="middle">{row["prompt"]}</text>')
    for j, a in enumerate(arms):
        lx = L + j * 150
        out.append(f'<rect x="{lx}" y="{H - 24}" width="12" height="12" fill="{COLORS[a]}"/>')
        out.append(f'<text x="{lx + 18}" y="{H - 14}">{a}</text>')
    out.append("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    open(sys.argv[2], "w").write(svg(json.load(open(sys.argv[1])), sys.argv[3]))
