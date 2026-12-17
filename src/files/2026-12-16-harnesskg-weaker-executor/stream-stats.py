#!/usr/bin/env python3
"""Prequential stream: accuracy per arm over the stream and exact two-sided sign tests on paired items.

Every arm answers the same items in the same order, each before its label is revealed. Reads
  stream/out-online/online_result.json   HarnessKG online (/hkg-online)
  stream/stream-baselines.json           empty context, few-shot, nearest-neighbour examples, nearest label
  plugins/stream-<arm>.json              Pi with no tools and the three memory extensions
and writes stream/stream-summary.json and stream/stream-items.json. Usage: stream-stats.py
"""
import json
import os
from math import comb

BASE = os.path.dirname(os.path.abspath(__file__))
QUARTERS = 4


def sign_p(b, c):
    n = b + c
    return 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2**n)


def load(path):
    p = os.path.join(BASE, path)
    return json.load(open(p)) if os.path.exists(p) else None


order = [json.loads(line)["index"] for line in open(os.path.join(BASE, "stream/stream.jsonl"))]
arms = {}  # name -> rows in stream order: {index, score, parseOk, error?}

if (hkg := load("stream/out-online/online_result.json")) is not None:
    arms["hkg-online"] = [{"index": p["index"], "score": p["score"], "predicted": p["predicted"], "parseOk": p["parseOk"],
                           **({"error": p["error"]} if "error" in p else {})} for p in hkg["predictions"]]
for arm in load("stream/stream-baselines.json") or []:
    arms[arm["mode"].removeprefix("stream-")] = [
        {"index": r["index"], "score": r["score"], "predicted": r["predicted"], "parseOk": r["parseOk"],
         **({"error": r["error"]} if "error" in r else {})} for r in arm["rows"]]
for name in ("pi-none", "pi-memory", "pi-mem", "pi-mem0"):
    if (rows := load(f"plugins/stream-{name}.json")) is not None:
        arms[name] = [{"index": r["index"], "score": r["score"], "predicted": r["predicted"], "parseOk": r["parseOk"],
                       "memoryCalls": r["memory_calls"], "ms": r["ms"],
                       **({"error": r["error"]} if "error" in r else {}),
                       **({"write": r["write"]} if "write" in r else {})} for r in sorted(rows, key=lambda r: r["position"])]

SKIP_INCOMPLETE = os.environ.get("STREAM_STATS_SKIP_INCOMPLETE") == "1"  # interim look only; the published run sets nothing
for name in list(arms):
    if [r["index"] for r in arms[name]] != order:
        assert SKIP_INCOMPLETE and [r["index"] for r in arms[name]] == order[:len(arms[name])], f"{name}: not the stream order, or incomplete ({len(arms[name])}/{len(order)})"
        print(f"SKIPPED {name}: {len(arms[name])}/{len(order)} items, still running")
        del arms[name]


def pair(a, b):
    """b against a on the same stream items: items b gains, items b loses."""
    gain = sum(1 for x, y in zip(a, b) if not x["score"] and y["score"])
    loss = sum(1 for x, y in zip(a, b) if x["score"] and not y["score"])
    return {"gained": gain, "lost": loss, "p": sign_p(gain, loss)}


n = len(order)
step = n // QUARTERS
out = {"n": n, "arms": {}, "helps": [], "hkg_against": []}
print(f"prequential accuracy over {n} stream items; quarters of {step}")
for name, rows in arms.items():
    k = sum(r["score"] for r in rows)
    quarters = [sum(r["score"] for r in rows[q * step:(q + 1) * step]) for q in range(QUARTERS)]
    writes = [r["write"] for r in rows if "write" in r]
    out["arms"][name] = {
        "correct": k, "acc": k / n, "quarters": quarters, "second_half": sum(quarters[QUARTERS // 2:]),
        "parsed": sum(1 for r in rows if r["parseOk"]), "errors": sum(1 for r in rows if "error" in r),
        **({"writes_stored": sum(1 for w in writes if w.get("memory_calls", 0) > 0),
            "write_failures": sum(1 for w in writes if "error" in w),
            "writer_seconds": round(sum(w.get("seconds", 0) for w in writes)),
            "writer_output_tokens": sum(w.get("output_tokens", 0) for w in writes)} if writes else {}),
    }
    a = out["arms"][name]
    print(f"  {name:10} {k:3}/{n} ({100 * k / n:.1f}%)  quarters {quarters}  second half {a['second_half']}/{n // 2}"
          f"  parsed {a['parsed']}  errors {a['errors']}" + (f"  writes {a['writes_stored']}/{len(writes)} failed {a['write_failures']}" if writes else ""))

if hkg is not None:
    revs = hkg["revisions"]
    out["hkg_revisions"] = {"turns": len(revs), "applied": sum(1 for r in revs if r["returned"]), "seconds": round(sum(r["ms"] for r in revs) / 1000),
                            "failed": sum(1 for r in revs if "error" in r)}
    print(f"  hkg-online builder: {out['hkg_revisions']}")

print("\nmemory against its own empty arm:")
for name, null in (("hkg-online", "none"), ("fewshot", "none"), ("knn", "none"), ("pi-memory", "pi-none"), ("pi-mem", "pi-none"), ("pi-mem0", "pi-none")):
    if name in arms and null in arms:
        r = {"arm": name, "null": null, **pair(arms[null], arms[name])}
        r["helps"] = r["p"] < 0.05 and r["gained"] > r["lost"]
        out["helps"].append(r)
        print(f"  {name:10} vs {null:8} +{r['gained']} / -{r['lost']}  p={r['p']:.2g}  helps={r['helps']}")

print("\nHarnessKG online against each other arm (items HarnessKG gains / loses):")
for name in ("fewshot", "knn", "nn-label", "pi-memory", "pi-mem", "pi-mem0"):
    if "hkg-online" in arms and name in arms:
        r = {"arm": name, **pair(arms[name], arms["hkg-online"])}
        r["verdict"] = ("HarnessKG beats it" if r["p"] < 0.05 and r["gained"] > r["lost"]
                        else "it beats HarnessKG" if r["p"] < 0.05 else "indeterminate")
        r["second_half"] = pair(arms[name][n // 2:], arms["hkg-online"][n // 2:])
        out["hkg_against"].append(r)
        s = r["second_half"]
        print(f"  vs {name:10} +{r['gained']} / -{r['lost']}  p={r['p']:.2g}  -> {r['verdict']}   (second half +{s['gained']} / -{s['lost']} p={s['p']:.2g})")

json.dump(out, open(os.path.join(BASE, "stream/stream-summary.json"), "w"), indent=1)
json.dump([{"mode": name, "rows": [{"position": i, **r} for i, r in enumerate(rows)]} for name, rows in arms.items()],
          open(os.path.join(BASE, "stream/stream-items.json"), "w"))
