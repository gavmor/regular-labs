#!/usr/bin/env python3
"""Held-out test pass: accuracy per arm and exact two-sided sign tests on paired items.

Reads the gate outputs (one JSON list of {model, mode, rows[{index, score, parseOk, error?}]}) and the
three search results. Writes test-summary.json and prints the tables. Usage: test-stats.py
"""
import json
import os
from math import comb

BASE = os.path.dirname(os.path.abspath(__file__))
ORNITH = "ollama/hf.co/ornith-ai/Ornith-1.5-9B-GGUF:Q8_0"
HAIKU = "anthropic/claude-haiku-4-5"
GROQ = "groq/openai/gpt-oss-20b"


def sign_p(b, c):
    n = b + c
    return 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2**n)


def load(*files):
    arms = {}
    for f in files:
        p = os.path.join(BASE, f)
        if not os.path.exists(p):
            continue
        for r in json.load(open(p)):
            arms[(r["model"], r["mode"])] = {x["index"]: x for x in r["rows"]}
    return arms


def acc(rows):
    n = len(rows)
    k = sum(x["score"] for x in rows.values())
    return {
        "n": n,
        "correct": k,
        "acc": k / n,
        "parsed": sum(1 for x in rows.values() if x["parseOk"]),
        "errors": sum(1 for x in rows.values() if x.get("error")),
    }


def pair(a, b):
    """b against a: items b gains, items b loses."""
    assert a.keys() == b.keys(), "arms cover different items"
    gain = sum(1 for i in a if not a[i]["score"] and b[i]["score"])
    loss = sum(1 for i in a if a[i]["score"] and not b[i]["score"])
    return {"gained": gain, "lost": loss, "p": sign_p(gain, loss)}


arms = load(
    "test-ornith-a.json", "test-ornith-b.json", "test-ornith-c.json", "test-haiku.json", "test-haiku-rev.json", "test-groq.json",
    "test-ornith-baselines.json", "test-nn-label.json", "plugins/test-plugins.json",
)
# A call that errors (two 9B calls run past the 180 s limit, and do so again on a repeat) scores 0, as in the search.
out = {"arms": {}, "transfer": [], "runs": [], "reverse": None, "baselines": [], "extensions": []}

print("arm accuracy on test (240):")
for (model, mode), rows in arms.items():
    a = acc(rows)
    out["arms"][f"{model}|{mode}"] = a
    print(f"  {model.split('/')[-1][:24]:24} {mode:18} {a['correct']:3}/{a['n']} ({100*a['acc']:.1f}%)  parsed {a['parsed']}  errors {a['errors']}")

print("\ntransfer of the Haiku-selected graph (graph vs zero-shot):")
for model in (HAIKU, GROQ, ORNITH):
    if (model, "zeroshot") in arms and (model, "haiku-graph") in arms:
        p = pair(arms[(model, "zeroshot")], arms[(model, "haiku-graph")])
        out["transfer"].append({"model": model, **p})
        print(f"  {model.split('/')[-1][:24]:24} gained {p['gained']} lost {p['lost']} p={p['p']:.1e}")

print("\nevolution against generation 0 (9B executor, per run):")
for s in (0, 1, 2):
    res = json.load(open(os.path.join(BASE, f"out-seed{s}", "search_result.json")))
    cands = {c["specHash"][:8]: c for c in res["diagnostics"]["candidates"]}
    seeds = [h for h, c in cands.items() if c["generation"] == 0]
    seeds.sort(key=lambda h: -cands[h]["vSel"]["score"])  # better seed by selection fold first
    win = res["specHash"][:8]
    key = lambda h: (ORNITH, f"seed{s}:{h}")
    if not all(key(h) in arms for h in seeds + [win]):
        print(f"  seed {s}: arms missing")
        continue
    better, other = seeds
    row = {
        "run": s,
        "winner": win,
        "winner_op": res["lineage"]["operator"],
        "winner_gen": res["lineage"]["generation"],
        "better_seed": better,
        "other_seed": other,
        "vsel": {h: cands[h]["vSel"]["score"] for h in seeds + [win]},
        "f0": {h: cands[h]["f0"]["score"] for h in seeds + [win]},
        "test": {h: acc(arms[key(h)]) for h in seeds + [win]},
        "winner_vs_better_seed": pair(arms[key(better)], arms[key(win)]),
        "winner_vs_other_seed": pair(arms[key(other)], arms[key(win)]),
        "seed_spread": pair(arms[key(other)], arms[key(better)]),
        "winner_vs_zeroshot": pair(arms[(ORNITH, "zeroshot")], arms[key(win)]) if (ORNITH, "zeroshot") in arms else None,
    }
    out["runs"].append(row)
    t = row["test"]
    w = row["winner_vs_better_seed"]
    sp = row["seed_spread"]
    print(
        f"  seed {s}: better seed {better} V_sel {100*row['vsel'][better]:.0f} test {100*t[better]['acc']:.1f} | other seed {other} V_sel {100*row['vsel'][other]:.0f} test {100*t[other]['acc']:.1f}"
        f" | winner {win} ({row['winner_op']}, gen {row['winner_gen']}) V_sel {100*row['vsel'][win]:.0f} test {100*t[win]['acc']:.1f}"
    )
    print(f"          winner vs better seed: +{w['gained']} / -{w['lost']} p={w['p']:.2f};  better seed vs other seed (null spread): +{sp['gained']} / -{sp['lost']} p={sp['p']:.2f}")

rev = (HAIKU, "seed2:4f947afa")
if rev in arms and (HAIKU, "zeroshot") in arms:
    out["reverse"] = {
        "graph": "seed2:4f947afa",
        "acc": acc(arms[rev]),
        "vs_zeroshot": pair(arms[(HAIKU, "zeroshot")], arms[rev]),
        "vs_haiku_graph": pair(arms[(HAIKU, "haiku-graph")], arms[rev]),
    }
    r = out["reverse"]
    print(f"\nreverse transfer, 9B-selected graph on Haiku: {r['acc']['correct']}/{r['acc']['n']} ({100*r['acc']['acc']:.1f}%)  vs zero-shot +{r['vs_zeroshot']['gained']}/-{r['vs_zeroshot']['lost']} p={r['vs_zeroshot']['p']:.1e}  vs Haiku-selected graph +{r['vs_haiku_graph']['gained']}/-{r['vs_haiku_graph']['lost']} p={r['vs_haiku_graph']['p']:.2f}")

print("\nmemory against baselines that use the training items without a graph (9B executor's test items):")
zs = arms[(ORNITH, "zeroshot")]
for name, key in (("fewshot", (ORNITH, "fewshot")), ("knn", (ORNITH, "knn")), ("nn-label", ("none", "nn-label"))):
    if key not in arms:
        print(f"  {name}: arm missing")
        continue
    # winner against baseline: items the winner gains and loses relative to the baseline
    vs = {f"seed{r['run']}:{r['winner']}": pair(arms[key], arms[(ORNITH, f"seed{r['run']}:{r['winner']}")]) for r in out["runs"]}
    wins = [v for v in vs.values() if v["p"] < 0.05 and v["gained"] > v["lost"]]
    losses = [v for v in vs.values() if v["p"] < 0.05 and v["lost"] > v["gained"]]
    verdict = "memory beats baseline" if len(wins) == len(vs) else "baseline beats memory" if len(losses) == len(vs) else "indeterminate"
    row = {
        "baseline": name,
        "acc": acc(arms[key]),
        "vs_zeroshot": pair(zs, arms[key]),
        "haiku_graph_vs_baseline": pair(arms[key], arms[(ORNITH, "haiku-graph")]),
        "winner_vs_baseline": vs,
        "verdict": verdict,
    }
    out["baselines"].append(row)
    a, z = row["acc"], row["vs_zeroshot"]
    print(f"  {name:9} {a['correct']}/{a['n']} ({100*a['acc']:.1f}%) parsed {a['parsed']} errors {a['errors']}  vs zero-shot +{z['gained']}/-{z['lost']} p={z['p']:.1e}  -> {verdict}")
    for w, v in vs.items():
        print(f"            winner {w} vs {name}: +{v['gained']} / -{v['lost']} p={v['p']:.2g}")
if (ORNITH, "fewshot") in arms and (ORNITH, "knn") in arms:
    out["fewshot_vs_knn"] = pair(arms[(ORNITH, "knn")], arms[(ORNITH, "fewshot")])
    print(f"  few-shot against nearest-neighbour examples: +{out['fewshot_vs_knn']['gained']} / -{out['fewshot_vs_knn']['lost']} p={out['fewshot_vs_knn']['p']:.2g}")

print("\nPi memory extensions (9B executor reading through each extension's tools):")
null = arms.get((ORNITH, "pi-none"))
for name in ("pi-none", "pi-memory", "pi-mem", "pi-mem0"):
    key = (ORNITH, name)
    if key not in arms or null is None:
        print(f"  {name}: arm missing")
        continue
    rows = arms[key]
    vs = {f"seed{r['run']}:{r['winner']}": pair(rows, arms[(ORNITH, f"seed{r['run']}:{r['winner']}")]) for r in out["runs"]}
    wins = [v for v in vs.values() if v["p"] < 0.05 and v["gained"] > v["lost"]]
    losses = [v for v in vs.values() if v["p"] < 0.05 and v["lost"] > v["gained"]]
    row = {
        "arm": name,
        "acc": acc(rows),
        "with_memory_call": sum(1 for x in rows.values() if x.get("memoryCalls", 0) > 0),
        "median_ms": sorted(x["ms"] for x in rows.values())[len(rows) // 2],
        "mean_input_tokens": round(sum(x.get("inputTokens", 0) for x in rows.values()) / len(rows)),
        "vs_zeroshot": pair(zs, rows),
        "vs_pi_none": pair(null, rows) if name != "pi-none" else None,
        "vs_fewshot": pair(arms[(ORNITH, "fewshot")], rows),
        "vs_knn": pair(arms[(ORNITH, "knn")], rows),
        "winner_vs_arm": vs,
        "verdict": "memory beats extension" if len(wins) == len(vs) else "extension beats memory" if len(losses) == len(vs) else "indeterminate",
    }
    if name != "pi-none":
        h = row["vs_pi_none"]
        row["helps"] = h["p"] < 0.05 and h["gained"] > h["lost"]
    out["extensions"].append(row)
    a = row["acc"]
    print(f"  {name:9} {a['correct']}/{a['n']} ({100*a['acc']:.1f}%) parsed {a['parsed']} errors {a['errors']}  memory call in {row['with_memory_call']}  median {row['median_ms']} ms  input tokens {row['mean_input_tokens']}")
    if name != "pi-none":
        h = row["vs_pi_none"]
        print(f"            vs Pi with no tools: +{h['gained']} / -{h['lost']} p={h['p']:.2g}  helps={row['helps']}  -> {row['verdict']}")
    for label, v in (("zero-shot", row["vs_zeroshot"]), ("few-shot", row["vs_fewshot"]), ("nearest-neighbour examples", row["vs_knn"])):
        print(f"            {name} vs {label}: +{v['gained']} / -{v['lost']} p={v['p']:.2g}")
    for w, v in vs.items():
        print(f"            winner {w} vs {name}: +{v['gained']} / -{v['lost']} p={v['p']:.2g}")

json.dump(out, open(os.path.join(BASE, "test-summary.json"), "w"), indent=1)
