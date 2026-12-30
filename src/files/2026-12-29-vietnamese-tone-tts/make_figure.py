"""Render tone-accuracy figure from results-table.csv via Vega-Lite (vl-convert)."""
import csv
import sys
from pathlib import Path

import vl_convert as vlc

here = Path(__file__).parent
rows = list(csv.DictReader(open(here / "results-table.csv", encoding="utf-8")))
names = {"kanti": "Kanti Tiny", "kokoro": "Kokoro-82M", "loudkit": "loudkit/LoudR",
         "mms": "MMS-vie", "sano": "SanoTTS"}
data = []
for r in rows:
    c, d = int(r["tone_correct"]), int(r["tone_denominator"])
    data.append({"engine": names[r["engine"]], "acc": c / d, "label": f"{c}/{d}"})

spec = {
    "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
    "width": 460, "height": 220,
    "title": "Six-class tone accuracy on isolated syllables (chance = 16.7%)",
    "data": {"values": data},
    "layer": [
        {"mark": {"type": "bar", "color": "#4c78a8"},
         "encoding": {
             "x": {"field": "engine", "type": "nominal", "sort": None, "axis": {"labelAngle": 0, "title": None}},
             "y": {"field": "acc", "type": "quantitative", "axis": {"format": "%", "title": "classifier accuracy"}, "scale": {"domain": [0, 0.6]}}}},
        {"mark": {"type": "text", "dy": -6},
         "encoding": {"x": {"field": "engine", "type": "nominal", "sort": None},
                      "y": {"field": "acc", "type": "quantitative"}, "text": {"field": "label"}}},
        {"mark": {"type": "rule", "color": "#e45756", "strokeDash": [4, 3]},
         "encoding": {"y": {"datum": 1 / 6}}},
    ],
}
png = vlc.vegalite_to_png(spec, scale=2.0)
(here.parent.parent / "files" / here.name / "tone-accuracy.png").write_bytes(png)
print("wrote", len(png), file=sys.stderr)
