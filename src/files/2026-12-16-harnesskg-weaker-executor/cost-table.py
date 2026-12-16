#!/usr/bin/env python3
"""Cost of each 9B-executor arm: seconds per query and seconds to build the memory.

Seconds per query is the median over the same 48 test items (the two lowest-index items of each
class), each measured with the card to itself: the single-call arms in a timing pass
(timing-ornith.json), the Pi conversation arms in their own test pass (plugins/test-reads.json).
The ten graphs render contexts of one size and their own medians lie within 0.11 s of each other,
so they share one value: the median over all their calls. Each arm's own median is kept as query_s_own.

Seconds to build is builder or writer time plus, where a search selects the memory, its executor
calls priced at the median call time measured here:
  no memory, training-item arms    0
  seed build                       its own builder turn
  search winner                    every builder turn of the run + executor calls spent x median graph call
  graph selected under Haiku 4.5   every builder turn of that run + its Haiku calls x median Haiku call
  Pi memory extension              the writer's twelve conversations

Writes costs.json and prints the table. Usage: cost-table.py
"""
import json
import os
import re
from statistics import median

BASE = os.path.dirname(os.path.abspath(__file__))
ORNITH = "ollama/hf.co/ornith-ai/Ornith-1.5-9B-GGUF:Q8_0"
HAIKU_RUN = "/tmp/hkg-s2d22/out-full3/search_result.json"


def load(name):
    return json.load(open(os.path.join(BASE, name)))


timing = {a["mode"]: a for a in load("timing-ornith.json")}
sample = sorted(r["index"] for r in timing["zeroshot"]["rows"])
keep = set(sample)
reads = load("plugins/test-reads.json")

arms = {}
for mode, a in timing.items():
    rows = a["rows"]
    assert sorted(r["index"] for r in rows) == sample, mode
    arms[mode] = {
        "query_s": median(r["ms"] for r in rows) / 1000,
        "prompt_chars": round(sum(r["promptChars"] for r in rows) / len(rows)),
        "timed_out": sum(1 for r in rows if r.get("error")),
    }
for mode, rows in reads.items():
    rows = [r for r in rows if r["index"] in keep]
    assert sorted(r["index"] for r in rows) == sample, mode
    arms[mode] = {
        "query_s": median(r["ms"] for r in rows) / 1000,
        "input_tokens": round(sum(r["input_tokens"] for r in rows) / len(rows)),
        "memory_calls": round(sum(r["memory_calls"] for r in rows) / len(rows), 2),
        "timed_out": sum(1 for r in rows if r.get("error")),
    }
graphs = [m for m in timing if m == "haiku-graph" or m.startswith("seed")]
pooled = median(r["ms"] for m in graphs for r in timing[m]["rows"]) / 1000
for m in graphs:
    arms[m]["query_s_own"] = arms[m]["query_s"]
    arms[m]["query_s"] = pooled
# The nearest neighbour's label makes no executor call; its ranker runs in under a millisecond.
arms["nn-label"] = {"query_s": median(r["ms"] for r in load("test-nn-label.json")[0]["rows"]) / 1000, "timed_out": 0}

for mode in ("zeroshot", "nn-label", "knn", "fewshot", "pi-none"):
    arms[mode]["build_s"] = 0.0

for s in (0, 1, 2):
    res = load(f"out-seed{s}/search_result.json")
    turns = res["diagnostics"]["builder"]["turns"]
    seeds = [c["specHash"][:8] for c in res["diagnostics"]["candidates"] if c["generation"] == 0]
    assert [t["operator"] for t in turns[:2]] == ["build", "build"] and len(seeds) == 2
    for h, t in zip(seeds, turns):
        arms[f"seed{s}:{h}"].update(build_s=t["ms"] / 1000, builder_s=t["ms"] / 1000, selection_calls=0)
    w = f"seed{s}:{res['specHash'][:8]}"
    builder_s = sum(t["ms"] for t in turns) / 1000
    calls = res["spentEvaluations"]
    arms[w].update(
        build_s=builder_s + calls * arms[w]["query_s"],
        builder_s=builder_s,
        builder_turns=len(turns),
        selection_calls=calls,
    )

res = json.load(open(HAIKU_RUN))
haiku_call_s = median(
    r["ms"] for a in load("test-haiku.json") if a["mode"] == "haiku-graph" for r in a["rows"]
) / 1000
builder_s = sum(t["ms"] for t in res["diagnostics"]["builder"]["turns"]) / 1000
arms["haiku-graph"].update(
    build_s=builder_s + res["spentEvaluations"] * haiku_call_s,
    builder_s=builder_s,
    builder_turns=len(res["diagnostics"]["builder"]["turns"]),
    selection_calls=res["spentEvaluations"],
    selection_call_s=haiku_call_s,
)

for line in open(os.path.join(BASE, "plugins/ingest.log")):
    m = re.match(r"\[ingest\] (\S+) frozen: (\{.*\})", line)
    if m:
        arms[m.group(1)].update(build_s=json.loads(m.group(2))["seconds"], builder_s=json.loads(m.group(2))["seconds"])

missing = [k for k, v in arms.items() if "build_s" not in v]
assert not missing, missing
json.dump({"model": ORNITH, "sample_indices": sample, "arms": arms}, open(os.path.join(BASE, "costs.json"), "w"), indent=1)

print(f"{len(sample)} items per arm")
print(f"{'arm':18} {'s/query':>8} {'build s':>9}  detail")
for k, v in sorted(arms.items(), key=lambda kv: kv[1]["query_s"]):
    detail = ", ".join(f"{n}={v[n]}" for n in ("prompt_chars", "input_tokens", "memory_calls", "selection_calls", "timed_out") if v.get(n))
    print(f"{k:18} {v['query_s']:8.2f} {v['build_s']:9.0f}  {detail}")
