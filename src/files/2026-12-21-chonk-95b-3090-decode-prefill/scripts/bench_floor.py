#!/usr/bin/env python3
"""Instrument repeatability floor: how far two independent loads of the SAME arm differ.

For each (arm, ctx=16K, prompt) there are two stages (ABBA). The floor is the larger of the
two arms' |median_load1 / median_load2 - 1| for decode and prefill.
"""
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path


def floors(result):
    by = defaultdict(list)  # (arm, ctx, prompt) -> [(stage_id, [decode], [prefill])]
    for st in result["stages"]:
        per = defaultdict(lambda: ([], []))
        for rq in st["requests"]:
            if rq.get("ok") and rq.get("decode_tok_s"):
                per[rq["prompt"]][0].append(rq["decode_tok_s"])
                per[rq["prompt"]][1].append(rq["prefill_tok_s"])
        for prompt, (dec, pre) in per.items():
            by[(st["arm"], st["ctx"], prompt)].append((st["id"], dec, pre))
    out = []
    for (arm, ctx, prompt), stages in sorted(by.items()):
        if len(stages) < 2:
            continue
        a, b = stages[0], stages[1]
        d1, d2 = statistics.median(a[1]), statistics.median(b[1])
        p1, p2 = statistics.median(a[2]), statistics.median(b[2])
        out.append({"arm": arm, "ctx": ctx, "prompt": prompt,
                    "decode_load_diff_pct": round(abs(d1 / d2 - 1) * 100, 2),
                    "prefill_load_diff_pct": round(abs(p1 / p2 - 1) * 100, 2)})
    return out


def main(argv=None):
    argv = argv or sys.argv[1:]
    result = json.loads(Path(argv[0]).read_text())
    rows = floors(result)
    for r in rows:
        print(r)
    print("max decode floor %:", max(r["decode_load_diff_pct"] for r in rows),
          "max prefill floor %:", max(r["prefill_load_diff_pct"] for r in rows))
    if len(argv) > 1:
        Path(argv[1]).write_text(json.dumps(rows, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
