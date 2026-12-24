#!/usr/bin/env python3
"""Rows for the cross-model comparison charts, from the three published datasets.

relative.json: one row per (model, engine, prompt): decode and prefill as a ratio to stock llama.cpp.
absolute.json: one row per (model, engine): median decode/prefill tok/s over the five prompts.
Only 32K-context cells. Ollama on Qwen3-Next is excluded (one token per request: no decode rate).
"""
import json
import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, "/home/user/code/genops-pipelines/.worktrees/t_997819b9/experiments/qwen3next-engine-ab/ci")
from summarize_ab import summarize  # noqa: E402

NEMO = Path("/home/user/code/regular-labs/src/files/2026-12-21-chonk-95b-3090-decode-prefill/data/analysis.json")
Q3 = Path("/home/user/code/genops-pipelines/.worktrees/t_997819b9/experiments/qwen3next-engine-ab/results-run2/bench.json")
Q4 = Path("/home/user/code/genops-pipelines/.worktrees/t_997819b9/experiments/qwen3next-engine-ab/results-qwen4/bench.json")
OUT = Path(sys.argv[1])

M_NEMO, M_Q3, M_Q4 = "NemoChonk 95B (53 GB)", "Qwen3-Next 80B (49 GB)", "Qwen4 35B (36 GB)"
rel, ab = [], []

cells = [c for c in json.loads(NEMO.read_text())["cells"] if c["ctx"] == 32768]
by = {(c["prompt"], c["arm"]): c for c in cells}
for p in sorted({c["prompt"] for c in cells}):
    s, c = by[(p, "stock")], by[(p, "chonk")]
    rel.append({"model": M_NEMO, "engine": "chonk", "prompt": p,
                "decode_vs_stock": round(c["decode_median"] / s["decode_median"], 3),
                "prefill_vs_stock": round(c["prefill_median"] / s["prefill_median"], 3)})
for eng in ("stock", "chonk"):
    ab.append({"model": M_NEMO, "engine": eng,
               "decode": round(st.median(by[(p, eng)]["decode_median"] for p in {c["prompt"] for c in cells}), 1),
               "prefill": round(st.median(by[(p, eng)]["prefill_median"] for p in {c["prompt"] for c in cells}))})

for model, path, engines in ((M_Q3, Q3, ("stock", "chonk", "chonk-prefetch")), (M_Q4, Q4, ("stock", "chonk", "ollama"))):
    summ = summarize(json.loads(path.read_text()))
    for eng in engines:
        ab.append({"model": model, "engine": eng,
                   "decode": round(st.median(r["arms"][eng]["decode"] for r in summ["rows"]), 1),
                   "prefill": round(st.median(r["arms"][eng]["prefill"] for r in summ["rows"]))})
        if eng == "stock":
            continue
        for r in summ["rows"]:
            a = r["arms"][eng]
            rel.append({"model": model, "engine": eng, "prompt": r["prompt"],
                        "decode_vs_stock": a["decode_vs_stock"], "prefill_vs_stock": a["prefill_vs_stock"]})

# the author's own claim for NemoChonk: ~108 tok/s decode against ~28 tok/s for stock offload (HN, 2026-12-19)
rel.append({"model": M_NEMO + ", author's claim", "engine": "chonk (claimed)", "prompt": "claim",
            "decode_vs_stock": round(107.9 / 28, 3), "prefill_vs_stock": None})

(OUT / "relative.json").write_text(json.dumps(rel, indent=1))
(OUT / "absolute.json").write_text(json.dumps(ab, indent=1))
print(json.dumps(rel))
print(json.dumps(ab))
