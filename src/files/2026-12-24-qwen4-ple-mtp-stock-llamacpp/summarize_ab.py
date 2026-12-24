#!/usr/bin/env python3
"""Per-prompt summary of an engine A/B bench.json for any set of arms.

Per load: median over that load's requests for a prompt. Per arm: both loads listed, plus their
median and the load-to-load gap (the repeatability floor). Ratios are arm / stock.
Usage: summarize_ab.py bench.json [out.json]
"""
import json
import statistics as st
import sys
from collections import defaultdict

PROMPTS = ["P1-diverse-4k", "P3-diverse-14k", "P2-repeated-14k", "P3L-diverse-31k", "P2L-repeated-31k"]


def summarize(bench):
    cells = defaultdict(lambda: {"decode": [], "prefill": [], "pred": [], "texts": set(), "stages": []})
    for s in bench["stages"]:
        for p in {q["prompt"] for q in s["requests"]}:
            rs = [q for q in s["requests"] if q["prompt"] == p and q.get("ok")]
            if not rs:
                continue
            c = cells[(s["arm"], p)]
            c["decode"].append(st.median(q["decode_tok_s"] for q in rs))
            c["prefill"].append(st.median(q["prefill_tok_s"] for q in rs))
            c["pred"].append(max(q["predicted_n"] for q in rs))
            c["texts"].update(q["content_sha256"] for q in rs)
            c["stages"].append(s["id"])
    arms = sorted({a for a, _ in cells})
    rows = []
    for p in PROMPTS:
        row = {"prompt": p, "arms": {}}
        for a in arms:
            c = cells.get((a, p))
            if not c:
                continue
            gap = abs(c["decode"][0] - c["decode"][-1]) / min(c["decode"]) * 100 if len(c["decode"]) > 1 else None
            row["arms"][a] = {"decode_loads": [round(x, 1) for x in c["decode"]], "decode": round(st.median(c["decode"]), 1),
                              "prefill": round(st.median(c["prefill"])), "floor_pct": None if gap is None else round(gap, 1),
                              "predicted_n_max": max(c["pred"]), "distinct_texts": len(c["texts"])}
        base = row["arms"].get("stock")
        for a, v in row["arms"].items():
            if base and a != "stock":
                v["decode_vs_stock"] = round(v["decode"] / base["decode"], 3)
                v["prefill_vs_stock"] = round(v["prefill"] / base["prefill"], 3)
        rows.append(row)
    return {"arms": arms, "rows": rows}


if __name__ == "__main__":
    out = summarize(json.load(open(sys.argv[1])))
    text = json.dumps(out, indent=1)
    if len(sys.argv) > 2:
        open(sys.argv[2], "w").write(text)
    for row in out["rows"]:
        print(row["prompt"])
        for a, v in row["arms"].items():
            print(f"  {a:<15} decode {v['decode']:>6} {v['decode_loads']} floor {v['floor_pct']}%  prefill {v['prefill']:>5}  "
                  f"pred_n<={v['predicted_n_max']}  texts={v['distinct_texts']}  "
                  f"dec/stock={v.get('decode_vs_stock')} pre/stock={v.get('prefill_vs_stock')}")
