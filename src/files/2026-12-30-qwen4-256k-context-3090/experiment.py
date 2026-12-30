#!/usr/bin/env python3
"""Does a Strata Qwen4-35B-A3B build serve a 256K context on one RTX 3090?

PRE-REGISTERED (written before any 256K request was sent).

Hypothesis: both the production Q4_K_M trunk (DFlash2, pinned pack) and the
ISTA-DASLab GSQ-RCO Q3_K build, relaunched with a 262,144-token context on a
24 GB RTX 3090 / 62 GB host, answer a needle-in-a-haystack question correctly
with a ~250K-token prompt.

Arms:   A = production profile with --max-context 262144 (other args unchanged)
        B = `strata launch` of the Q3_K files with --context 256k --kv int8
Prompt lengths (target tokens): 32768, 131072, 250000. Three repeats per
length. Each repeat has a distinct seeded filler, a distinct passcode and a
distinct depth (0.1, 0.5, 0.9), so no repeat can hit a prompt cache of an
earlier one. The 32768 row is the control: both arms must pass it, and its
spread across repeats is the instrument's repeatability floor for speed.

Decision rule (per arm):
  SUPPORTS 256K   server reports max_model_len >= 262144 AND 3/3 repeats at the
                  250K row return the exact passcode AND no request errors or
                  timeouts AND host MemAvailable never drops below 4 GiB.
  PARTIAL         the largest length with 3/3 correct is below 250K; report it.
  FAILS           the server does not start at 262144, or 0/3 at 250K.
Speeds are reported but carry no pass/fail threshold. A difference between arms
smaller than the repeat spread of the 32K control is called "not separated".

Stdlib only. Usage: experiment.py --arm NAME --url URL --out results-NAME.json
"""
import argparse
import json
import random
import subprocess
import threading
import time
import urllib.request

LENGTHS = [32768, 131072, 250000]
DEPTHS = [0.1, 0.5, 0.9]
VOCAB_A = ["quiet", "ancient", "narrow", "bright", "hollow", "northern", "copper", "slow"]
VOCAB_N = ["harbour", "orchard", "ledger", "lantern", "meadow", "furnace", "bridge", "archive"]
VOCAB_V = ["crossed", "recorded", "lit", "repaired", "counted", "painted", "watched", "carried"]
WORDS = ["amber", "birch", "cedar", "dune", "ember", "fjord", "grove", "heron"]


def sentence(rng):
    return (f"The {rng.choice(VOCAB_A)} {rng.choice(VOCAB_N)} {rng.choice(VOCAB_V)} "
            f"the {rng.choice(VOCAB_N)} on day {rng.randint(1, 9999)}. ")


def build_prompt(chars, seed, depth, passcode):
    rng = random.Random(seed)
    needle = f"IMPORTANT: the vault passcode is {passcode}. Remember it exactly. "
    parts, total = [], 0
    needle_at = int(chars * depth)
    placed = False
    while total < chars:
        if not placed and total >= needle_at:
            parts.append(needle)
            total += len(needle)
            placed = True
            continue
        s = sentence(rng)
        parts.append(s)
        total += len(s)
    question = ("\n\nQuestion: what is the vault passcode? Reply with the passcode, "
                "then list thirty different fruits, one per line.")
    return f"[doc {seed}] " + "".join(parts) + question


class Sampler(threading.Thread):
    """Samples GPU memory and host MemAvailable once a second."""

    def __init__(self):
        super().__init__(daemon=True)
        self.stop = threading.Event()
        self.vram_peak = 0
        self.avail_min = 10**9

    def run(self):
        while not self.stop.is_set():
            try:
                out = subprocess.run(
                    ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                    capture_output=True, text=True, timeout=10).stdout.strip().splitlines()[0]
                self.vram_peak = max(self.vram_peak, int(out))
            except Exception:
                pass
            with open("/proc/meminfo") as f:
                for line in f:
                    if line.startswith("MemAvailable:"):
                        self.avail_min = min(self.avail_min, int(line.split()[1]) // 1024)
            self.stop.wait(1.0)


def chat(url, model, prompt, max_tokens, timeout):
    body = json.dumps({
        "model": model, "stream": True, "max_tokens": max_tokens, "temperature": 0,
        "stream_options": {"include_usage": True},
        "chat_template_kwargs": {"enable_thinking": False},
        "messages": [{"role": "user", "content": prompt}],
    }).encode()
    req = urllib.request.Request(url + "/v1/chat/completions", body,
                                 {"Content-Type": "application/json"})
    t0 = time.time()
    first = None
    text = []
    usage = {}
    chunks = 0
    with urllib.request.urlopen(req, timeout=timeout) as r:
        for raw in r:
            line = raw.decode().strip()
            if not line.startswith("data:") or line.endswith("[DONE]"):
                continue
            ev = json.loads(line[5:])
            if ev.get("usage"):
                usage = ev["usage"]
            for ch in ev.get("choices", []):
                d = ch.get("delta", {})
                piece = (d.get("content") or "") + (d.get("reasoning_content") or "")
                if piece:
                    if first is None:
                        first = time.time()
                    chunks += 1
                    text.append(piece)
    t1 = time.time()
    return {"text": "".join(text), "usage": usage, "t_first": (first or t1) - t0,
            "t_decode": t1 - (first or t1), "t_total": t1 - t0, "chunks": chunks}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", required=True)
    ap.add_argument("--url", default="http://127.0.0.1:8081")
    ap.add_argument("--out", required=True)
    ap.add_argument("--timeout", type=int, default=1500)
    ap.add_argument("--lengths", default=",".join(map(str, LENGTHS)))
    args = ap.parse_args()

    models = json.load(urllib.request.urlopen(args.url + "/v1/models", timeout=30))["data"]
    model = models[0]["id"]
    max_len = models[0].get("max_model_len")
    result = {"arm": args.arm, "model": model, "max_model_len": max_len, "records": [],
              "vram_idle_mib": None}
    result["vram_idle_mib"] = int(subprocess.run(
        ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
        capture_output=True, text=True).stdout.strip().splitlines()[0])

    # calibrate characters per token on this tokenizer with a probe prompt
    probe = chat(args.url, model, build_prompt(40000, 0, 0.5, "probe-0000"), 4, args.timeout)
    cpt = 40000 / max(1, probe["usage"].get("prompt_tokens", 10000))
    result["chars_per_token"] = cpt

    for length in [int(x) for x in args.lengths.split(",")]:
        for rep, depth in enumerate(DEPTHS):
            seed = length * 10 + rep
            passcode = f"{random.Random(seed).choice(WORDS)}-{random.Random(seed).randint(1000, 9999)}"
            prompt = build_prompt(int(length * cpt), seed, depth, passcode)
            samp = Sampler()
            samp.start()
            rec = {"target_tokens": length, "rep": rep, "depth": depth, "passcode": passcode}
            try:
                r = chat(args.url, model, prompt, 160, args.timeout)
                pt = r["usage"].get("prompt_tokens")
                ct = r["usage"].get("completion_tokens")
                rec.update({
                    "prompt_tokens": pt, "completion_tokens": ct,
                    "correct": passcode in r["text"],
                    "ttft_s": round(r["t_first"], 2),
                    "prefill_tps": round(pt / r["t_first"], 1) if pt else None,
                    "decode_tps": round((ct - 1) / r["t_decode"], 1) if ct and ct > 1 and r["t_decode"] > 0 else None,
                    "answer_head": r["text"][:80],
                })
            except Exception as e:  # a failed request is a result, not a crash
                rec.update({"error": f"{type(e).__name__}: {e}"[:300], "correct": False})
            samp.stop.set()
            samp.join()
            rec["vram_peak_mib"] = samp.vram_peak
            rec["mem_available_min_mib"] = samp.avail_min
            result["records"].append(rec)
            print(json.dumps(rec), flush=True)
            with open(args.out, "w") as f:
                json.dump(result, f, indent=1)


if __name__ == "__main__":
    main()
