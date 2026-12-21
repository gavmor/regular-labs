#!/usr/bin/env python3
"""Summarize bench.json from bench_driver.py into per-cell statistics and arm ratios."""
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

DECISION_DECODE_RATIO = 2.0
DECISION_PREFILL_RATIO = 1.5


def cell_key(stage, req):
    return (stage["ctx"], req["prompt"], stage["arm"])


def summarize(result):
    """-> {"cells": [...], "ratios": [...], "stages": [...]}"""
    runs = defaultdict(list)
    stage_runs = defaultdict(list)
    parity = defaultdict(set)
    for st in result["stages"]:
        for rq in st["requests"]:
            if not rq.get("ok") or rq.get("decode_tok_s") in (None, 0.0):
                continue
            runs[cell_key(st, rq)].append({**rq, "stage": st["id"]})
            stage_runs[(st["id"], rq["prompt"])].append(rq)
            parity[(st["ctx"], rq["prompt"], st["arm"])].add(rq["content_sha256"])
    cells = []
    for (ctx, prompt, arm), rs in sorted(runs.items()):
        dec = [r["decode_tok_s"] for r in rs]
        pre = [r["prefill_tok_s"] for r in rs]
        first = [r["decode_tok_s"] for r in rs if r["rep"] == 1]
        later = [r["decode_tok_s"] for r in rs if r["rep"] > 1]
        acc = [r["draft_n_accepted"] / r["draft_n"] for r in rs if r.get("draft_n")]
        cells.append({
            "ctx": ctx, "prompt": prompt, "arm": arm, "n": len(rs),
            "decode_median": statistics.median(dec), "decode_min": min(dec), "decode_max": max(dec),
            "decode_first_rep_median": statistics.median(first) if first else None,
            "decode_later_reps_median": statistics.median(later) if later else None,
            "prefill_median": statistics.median(pre), "prefill_min": min(pre), "prefill_max": max(pre),
            "ttft_ms_median": statistics.median([r["ttft_ms"] for r in rs]),
            "draft_accept_median": statistics.median(acc) if acc else None,
            "distinct_outputs": len(parity[(ctx, prompt, arm)]),
        })
    index = {(c["ctx"], c["prompt"], c["arm"]): c for c in cells}
    ratios = []
    for (ctx, prompt, arm), c in sorted(index.items()):
        if arm != "chonk" or (ctx, prompt, "stock") not in index:
            continue
        s = index[(ctx, prompt, "stock")]
        dr = c["decode_median"] / s["decode_median"]
        pr = c["prefill_median"] / s["prefill_median"]
        ratios.append({
            "ctx": ctx, "prompt": prompt, "decode_ratio": round(dr, 3), "prefill_ratio": round(pr, 3),
            "ranges_overlap_decode": c["decode_min"] <= s["decode_max"] and s["decode_min"] <= c["decode_max"],
            "ranges_overlap_prefill": c["prefill_min"] <= s["prefill_max"] and s["prefill_min"] <= c["prefill_max"],
            "decode_effect": dr >= DECISION_DECODE_RATIO,
            "prefill_effect": pr >= DECISION_PREFILL_RATIO,
            "outputs_identical_across_arms": (
                _outputs(result, ctx, prompt, "chonk") == _outputs(result, ctx, prompt, "stock")),
        })
    stages = []
    for st in result["stages"]:
        stages.append({"id": st["id"], "arm": st["arm"], "ctx": st["ctx"], "status": st["status"],
                       "load_s": st.get("load_s"), "abort_reason": st.get("abort_reason"),
                       "n_requests": len(st["requests"]),
                       "peak_rss_gib": _gib((st.get("load_phase") or {}).get("peak_rss_bytes")),
                       "min_mem_avail_gib": _gib((st.get("load_phase") or {}).get("min_mem_available_bytes"))})
    return {"cells": cells, "ratios": ratios, "stages": stages}


def _outputs(result, ctx, prompt, arm):
    out = set()
    for st in result["stages"]:
        if st["ctx"] == ctx and st["arm"] == arm:
            for rq in st["requests"]:
                if rq["prompt"] == prompt and rq.get("ok"):
                    out.add(rq["content_sha256"])
    return out


def _gib(v):
    return round(v / 1024 ** 3, 2) if isinstance(v, (int, float)) else None


def main(argv=None):
    argv = argv or sys.argv[1:]
    src = Path(argv[0])
    summary = summarize(json.loads(src.read_text()))
    dest = Path(argv[1]) if len(argv) > 1 else src.with_name("analysis.json")
    dest.write_text(json.dumps(summary, indent=2))
    for c in summary["cells"]:
        print(f"{c['ctx']//1024}k {c['prompt']:<18} {c['arm']:<5} n={c['n']} decode {c['decode_median']:.1f} "
              f"[{c['decode_min']:.1f}-{c['decode_max']:.1f}] prefill {c['prefill_median']:.0f} "
              f"[{c['prefill_min']:.0f}-{c['prefill_max']:.0f}] accept={c['draft_accept_median']}")
    for r in summary["ratios"]:
        print(r)
    return 0


if __name__ == "__main__":
    sys.exit(main())
