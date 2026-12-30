"""Build results-table.csv and the figure from results-q3k.json / results-q4km.json.

Plots every request (3 per arm per length): prefill and decode tok/s against the
prompt length actually tokenized. Vega-Lite via vl-convert-python.
"""
import csv
import json
import sys
from pathlib import Path

import vl_convert as vlc

here = Path(__file__).parent
ARMS = {"q4km": ("results-q4km.json", "Q4_K_M (production pack)"),
        "q3k": ("results-q3k.json", "Q3_K (GSQ-RCO)")}

rows = []
for key, (fname, label) in ARMS.items():
    d = json.load(open(here / fname))
    for r in d["records"]:
        rows.append({
            "arm": label, "target_tokens": r["target_tokens"], "rep": r["rep"],
            "depth": r["depth"], "prompt_tokens": r["prompt_tokens"],
            "correct": int(r["correct"]), "ttft_s": r["ttft_s"],
            "prefill_tps": r["prefill_tps"], "decode_tps": r["decode_tps"],
            "vram_peak_mib": r["vram_peak_mib"],
            "mem_available_min_mib": r["mem_available_min_mib"],
        })

with open(here / "results-table.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)


def panel(field, title, domain):
    return {
        "width": 300, "height": 220, "title": title,
        "mark": {"type": "point", "filled": True, "size": 70, "opacity": 0.85},
        "encoding": {
            "x": {"field": "prompt_tokens", "type": "quantitative",
                  "title": "prompt tokens", "scale": {"type": "log", "domain": [20000, 300000]},
                  "axis": {"values": [32000, 130000, 250000], "format": "~s"}},
            "y": {"field": field, "type": "quantitative", "title": "tokens / second",
                  "scale": {"domain": domain}},
            "color": {"field": "arm", "type": "nominal", "title": None,
                      "scale": {"range": ["#4c78a8", "#e45756"]}},
        },
    }


spec = {
    "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
    "data": {"values": rows},
    "hconcat": [panel("prefill_tps", "Prefill speed", [0, 6000]),
                panel("decode_tps", "Decode speed", [0, 300])],
}
(here / "figure.vl.json").write_text(json.dumps(spec, indent=1))
png = vlc.vegalite_to_png(spec, scale=2.0)
(here / "context-speed.png").write_bytes(png)
print("rows", len(rows), "png bytes", len(png), file=sys.stderr)
