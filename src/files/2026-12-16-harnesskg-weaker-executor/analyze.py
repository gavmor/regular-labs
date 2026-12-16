#!/usr/bin/env python3
"""Offline read of /hkg-evolve outputs: promotions, their F0 / V_sel deltas against the parent, and
what a non-negative-V_sel gate would have rejected. Usage: analyze.py <outDir> [<outDir> ...]"""
import json, os, re, sys, glob


def load(out):
    p = os.path.join(out, "search_result.json")
    if os.path.exists(p):
        r = json.load(open(p))
        return r, r["diagnostics"], True
    return {}, json.load(open(os.path.join(out, "diagnostics.partial.json"))), False


def spec_files(work_root):
    """turn dir -> (parent spec or None, [output specs in variant order])."""
    turns = []
    for d in sorted(glob.glob(os.path.join(work_root, "[0-9]*-*"))):
        op = d.rsplit("-", 1)[1]
        rd = lambda f: json.load(open(f))
        variants = sorted(glob.glob(os.path.join(d, "kg_spec_variant_*.json")))
        base = os.path.join(d, "kg_spec.json")
        if op == "build":
            turns.append((op, None, [rd(base)] if os.path.exists(base) else []))
        else:
            turns.append((op, rd(base) if os.path.exists(base) else None, [rd(v) for v in variants]))
    return turns


def leaves(x):
    """String leaves of a spec, for matching a staged (normalized) parent spec to a builder output."""
    if isinstance(x, str):
        return {x.strip().lower()}
    if isinstance(x, dict):
        return set().union(*[leaves(v) for v in x.values()]) if x else set()
    if isinstance(x, list):
        return set().union(*[leaves(v) for v in x]) if x else set()
    return set()


def analyze(out):
    res, diag, finished = load(out)
    cands = diag["candidates"]
    by8 = {c["specHash"][:8]: c for c in cands}
    events = [json.loads(l) for l in open(os.path.join(out, "progress.jsonl"))]
    promoted = {}  # generation -> hash8
    for e in events:
        m = re.match(r"promoted (\w+) (\w{8})", e["message"])
        if m:
            promoted[e["generation"]] = m.group(2)

    # Parent per generation: the previous generation's promotion, else a frontier sample that is
    # identified by matching the staged parent spec against earlier builder outputs.
    parent_of_gen, unresolved = {}, []
    # Archive members carry their true lineage; every mutate/compress sibling of a generation shares it.
    archive_parent = {}
    for a in res.get("archive", []):
        if a["lineage"]["operator"] in ("mutate", "compress") and a["lineage"]["parentHashes"]:
            for c in cands:
                if c["generation"] == a["lineage"]["generation"] and c["operator"] == a["lineage"]["operator"]:
                    archive_parent[c["specHash"]] = a["lineage"]["parentHashes"][0]
    spec_owner = []  # (spec json, hash8)
    turns = spec_files(res.get("workRoot", "")) if res.get("workRoot") else []
    gens = sorted({c["generation"] for c in cands})
    builder_ops = [c for c in diag["builder"]["turns"]]
    by_gen = {g: [c for c in cands if c["generation"] == g] for g in gens}
    # Seed builds are the generation-0 candidates in order; later turns follow generation order.
    ti = 0
    for c in by_gen.get(0, []):
        if ti < len(turns) and turns[ti][0] == "build" and turns[ti][2]:
            spec_owner.append((turns[ti][2][0], c["specHash"][:8]))
        ti += 1
    # A generation has one mutate/compress turn and, after a rejection, possibly a restart build turn.
    mc_turns = [t for t in turns[ti:] if t[0] != "build"]
    mc_gens = []
    for e in events:
        if re.match(r"builder (mutate|compress) started", e["message"]) and e["generation"] not in mc_gens:
            mc_gens.append(e["generation"])
    turn_of_gen = dict(zip(mc_gens, mc_turns))
    for g in [g for g in gens if g > 0]:
        own = [c for c in by_gen[g] if c["operator"] in ("mutate", "compress")]
        turn = turn_of_gen.get(g)
        if promoted.get(g - 1) and (g - 1) > 0:
            parent_of_gen[g] = promoted[g - 1]
        elif own and own[0]["specHash"] in archive_parent:
            parent_of_gen[g] = archive_parent[own[0]["specHash"]][:8]
        elif turn and turn[1] is not None and spec_owner:
            want = leaves(turn[1])
            sim, h = max((len(want & leaves(s)) / max(1, len(want)), h) for s, h in spec_owner)
            parent_of_gen[g] = h if sim >= 0.8 else None
        else:
            parent_of_gen[g] = None
        if parent_of_gen[g] is None:
            unresolved.append(g)
        if turn and len(turn[2]) == len(own):
            spec_owner += [(s, c["specHash"][:8]) for s, c in zip(turn[2], own)]

    full_n = max((c["vSel"]["items"] for c in cands), default=0)
    is_full = lambda c: c["vSel"]["items"] == full_n and full_n > 0
    winner = res.get("specHash", "")[:8]
    pct = lambda x: "  -  " if x is None else f"{100*x:5.1f}"

    print(f"\n=== {out}  ({'finished' if finished else 'PARTIAL'})")
    ex, tr, b = diag["executor"], diag["traversal"], diag["builder"]
    if finished:
        print(f"winner {winner} ({res['lineage']['operator']}, gen {res['lineage']['generation']})  selection {res['selectionScore']:.3f}  raw {res['rawValScore']:.3f}  calls {res['spentEvaluations']}/{res['budget']}")
    print(f"executor parsed {ex['parsed']}/{ex['calls']} (repaired {ex['repaired']})  traversal {tr['fired']}/{tr['scored']}  builder {b['calls']} calls, {b['proposed']} specs, {b['duplicates']} dup; turns: " + " ".join(f"{t['operator'][0]}{t['ms']//1000}s" for t in b["turns"]))
    print(f"{'hash':8} {'op':9} gen parent    F0%  Vsel% (n)  state")
    for c in cands:
        h = c["specHash"][:8]
        par = "" if c["generation"] == 0 else "x-over" if c["operator"] == "crossover" else "restart" if c["operator"] == "build" else (parent_of_gen.get(c["generation"]) or "?")
        state = "seed" if c["generation"] == 0 else "PROMOTED" if promoted.get(c["generation"]) == h else "end top-up (full)" if is_full(c) else "climb rejected" if c["vSel"]["items"] else "screen only"
        print(f"{h} {c['operator']:9} {c['generation']:3} {par:8} {pct(c['f0']['score'])} {pct(c['vSel']['score'])} ({c['vSel']['items']:3})  {state}{'  <- WINNER' if h == winner else ''}")

    # Promotions and their deltas against the parent.
    rows, lineage_parent = [], {}
    for g, h in sorted(promoted.items()):
        c = by8[h]
        if c["operator"] == "crossover":
            # The search climbs a crossover against the stronger of its two parents (best V_sel).
            pars = [a["lineage"]["parentHashes"] for a in res.get("archive", []) if a["specHash"][:8] == h]
            full_pars = [by8[x[:8]] for x in (pars[0] if pars else []) if x[:8] in by8 and is_full(by8[x[:8]])]
            if full_pars:
                p = max(full_pars, key=lambda x: x["vSel"]["score"])
                rows.append((g, h, p["specHash"][:8] + " (stronger crossover parent)", c["f0"]["score"] - p["f0"]["score"], c["vSel"]["score"] - p["vSel"]["score"]))
                continue
        if c["operator"] in ("crossover", "build") or not parent_of_gen.get(g):
            rows.append((g, h, None, None, None))
            continue
        p = by8[parent_of_gen[g]]
        lineage_parent[h] = parent_of_gen[g]
        rows.append((g, h, parent_of_gen[g], c["f0"]["score"] - p["f0"]["score"], c["vSel"]["score"] - p["vSel"]["score"] if is_full(p) else None))

    def descends(h, anc):
        while h in lineage_parent:
            h = lineage_parent[h]
            if h == anc:
                return True
        return False

    print("promotions (delta vs parent, percentage points):")
    neg = []
    for g, h, par, df0, dv in rows:
        if par is None:
            print(f"  gen {g} {h}: no single parent (crossover or restart build) or parent not resolved")
            continue
        tag = ""
        if dv is not None and dv < 0:
            neg.append(h)
            kids = [k for k in lineage_parent if descends(k, h)]
            tag = f"  <- NEGATIVE V_sel; promoted descendants: {kids or 'none'}; winner descends from it: {winner == h or descends(winner, h)}"
        print(f"  gen {g} {h} <- {par}: dF0 {100*df0:+5.1f}  dVsel {('%+5.1f' % (100*dv)) if dv is not None else '  ?  '}{tag}")
    if not rows:
        print("  none")
    if unresolved:
        print(f"  note: parent unresolved for generation(s) {unresolved}")

    # Opportunity cost: generations whose parent is a negative-V_sel promotion or a promoted descendant
    # of one. A non-negative-V_sel gate would have sent these turns to a frontier-sampled parent instead.
    gen_cost = {}
    for e in events:
        g = e["generation"]
        if g == 0:
            continue
        c = gen_cost.setdefault(g, {"start": e["spent"], "end": e["spent"], "ops": [], "s": 0, "closed": False})
        m = re.match(r"builder (\w+) returned \d+ spec\(s\) in (\d+)s", e["message"])
        if m:
            c["ops"].append(m.group(1))
            c["s"] += int(m.group(2))
        if not c["closed"]:
            c["end"] = e["spent"]
        if re.match(r"promoted |no promotion", e["message"]):
            c["closed"] = True
    tainted = set(neg) | {k for k in lineage_parent for n in neg if descends(k, n)}
    under = [g for g in sorted(gen_cost) if parent_of_gen.get(g) in tainted]
    total_turns = sum(len(c["ops"]) for c in gen_cost.values())
    total_calls = sum(c["end"] - c["start"] for c in gen_cost.values())
    u_turns = sum(len(gen_cost[g]["ops"]) for g in under)
    u_calls = sum(gen_cost[g]["end"] - gen_cost[g]["start"] for g in under)
    u_secs = sum(gen_cost[g]["s"] for g in under)
    # The end-of-search top-up runs after the last generation closes, so it is outside every generation.
    closes = [e["spent"] for e in events if re.match(r"promoted |no promotion", e["message"])]
    topup = res["spentEvaluations"] - closes[-1] if finished and closes else 0
    print(f"spend after generation 0: {total_turns} builder turns, {total_calls + topup} executor calls ({total_calls} in generations, {topup} in the end-of-search top-up)")
    print(f"spend under negative-V_sel lineage: {u_turns} builder turns ({u_secs}s), {u_calls} executor calls")
    for g in under:
        c, par = gen_cost[g], parent_of_gen[g]
        # Baseline to recover: V_sel of the candidate the first negative promotion in this lineage replaced.
        root = par
        while root not in neg:
            root = lineage_parent[root]
        base = by8[lineage_parent[root]]["vSel"]["score"]
        h = promoted.get(g)
        outcome = "no promotion"
        if h:
            v = by8[h]["vSel"]["score"]
            outcome = f"promoted {h}, V_sel {100*v:.1f} vs pre-dip {100*base:.1f} ({'recovered' if v >= base else 'still below'})"
        print(f"  gen {g} off {par}: {'+'.join(c['ops']) or 'no builder return'} {c['s']}s, {c['end'] - c['start']} calls -> {outcome}")
    return {
        "out": out, "promotions": len(rows), "negative": len(neg), "winner": winner,
        "winner_gen": res.get("lineage", {}).get("generation"),
        "winner_from_negative": bool(winner) and (winner in tainted),
        "post_seed": {"builder_turns": total_turns, "executor_calls": total_calls + topup, "in_generations": total_calls, "end_top_up": topup},
        "under_negative": {"builder_turns": u_turns, "builder_s": u_secs, "executor_calls": u_calls},
    }


if __name__ == "__main__":
    summary = [analyze(o) for o in sys.argv[1:]]
    print("\n" + json.dumps(summary))
