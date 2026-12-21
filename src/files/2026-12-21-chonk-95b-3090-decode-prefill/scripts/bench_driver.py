#!/usr/bin/env python3
"""Matched A/B benchmark: chonk.cpp vs stock llama.cpp on the same NemoChonk-95B GGUF.

Reuses the smoke driver's host watchdog (swap rate, MemAvailable, PSI) unchanged and keeps
the chonk launcher's own RAM check in force (no --skip-ram-check).

Schedule items are ``arm:ctx`` (arm = chonk|stock). Each item loads a fresh server once,
sends every prompt that fits ``ctx`` ``--reps`` times (prompt cache off, temperature 0,
fixed seed), records the server's own timings, then tears the server down.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smoke_driver as sd  # noqa: E402
from bench_prompts import build_diverse, build_repeated  # noqa: E402

N_PREDICT_DEFAULT = 128

PROMPT_SPECS = [
    # name, kind, target tokens
    {"name": "P1-diverse-4k", "kind": "diverse", "target": 4096},
    {"name": "P3-diverse-14k", "kind": "diverse", "target": 14000},
    {"name": "P2-repeated-14k", "kind": "repeated", "target": 14000},
    {"name": "P3L-diverse-31k", "kind": "diverse", "target": 31000},
    {"name": "P2L-repeated-31k", "kind": "repeated", "target": 31000},
]

DIVERSE_INSTRUCTION = "Read the following text, then answer the question at the end."
DIVERSE_CLOSING = "Question: In two sentences, what is the main topic of the text above?"
REPEATED_INSTRUCTION = "Below are numbered review records for a reconciliation service."
REPEATED_CLOSING = "Question: Which record numbers are flagged for review, and why?"


def parse_schedule(text):
    items = []
    for part in text.split(","):
        arm, ctx = part.strip().split(":")
        if arm not in ("chonk", "stock"):
            raise ValueError(f"unknown arm {arm!r}")
        items.append((arm, int(ctx)))
    return items


def prompts_for_ctx(ctx, n_predict):
    return [p for p in PROMPT_SPECS if p["target"] + n_predict + 64 <= ctx]


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read_corpus(corpus_dir):
    files = sorted(Path(corpus_dir).glob("*.md"))
    return [f.read_text(encoding="utf-8", errors="replace") for f in files], [f.name for f in files]


class Bench:
    def __init__(self, args, out, thresholds, sampler):
        self.args = args
        self.out = out
        self.th = thresholds
        self.sampler = sampler
        self.target = Path(args.blob) / "NemoChonk-Nano-95B-A7B-Preview-Q8_0-MXFP4.gguf"
        self.draft = Path(args.blob) / "mtp-NemoChonk-Nano-Q3Kout-Q2Kexp.gguf"
        self.port = int(args.port_base)
        self.prompts = {}  # name -> text
        self.docs, self.doc_names = read_corpus(args.corpus_dir)
        self.base_avail = None
        self.base_vram = None
        self.result = {}

    # -- launching
    def base_launch(self, port, ctx):
        a = self.args
        return [
            sys.executable, str(Path(a.chonk_dir) / "chonk_launch.py"),
            "--bin-dir", a.chonk_bin, "--model", str(self.target), "--draft", str(self.draft),
            "--backend", "cuda", "--os", "linux", "--model-family", "auto", "--vram-tier", "auto",
            "--host", "127.0.0.1", "--port", str(port), "--cache-ram", "0", "--temp", "0.0",
            "-c", str(ctx),
        ]

    def command(self, arm, port, ctx):
        base = self.base_launch(port, ctx)
        if arm == "chonk":
            return base, os.environ.copy()
        plan = subprocess.run(base + ["--json", "--print-cmd"], capture_output=True, text=True,
                              timeout=120, check=True)
        cmd = list(json.loads(plan.stdout)["cmd"])
        cmd[0] = str(Path(self.args.stock_bin) / "llama-server")
        env = {k: v for k, v in os.environ.items() if not k.startswith("LLAMA_")}
        env.setdefault("HOME", "/root")
        env["CUDA_VISIBLE_DEVICES"] = "0"
        return cmd, env

    def kill_cb(self, pgid, reason):
        threading.Thread(target=sd.kill_pgid, args=(pgid, 12.0), daemon=True).start()

    def aborted(self):
        with self.sampler.lock:
            return self.sampler.abort_reason

    # -- tokenizer / prompts
    def tokenizer(self, port):
        def count(text):
            r = sd.http_post_json(f"http://127.0.0.1:{port}/tokenize",
                                  {"content": text, "add_special": False}, timeout=120)
            if not r["ok"]:
                raise RuntimeError(f"tokenize failed: {r.get('error')}")
            return len(r["body"]["tokens"])
        return count

    def ensure_prompt(self, spec, count):
        name = spec["name"]
        if name in self.prompts:
            return
        if spec["kind"] == "diverse":
            text = build_diverse(self.docs, count, spec["target"], DIVERSE_INSTRUCTION, DIVERSE_CLOSING)
        else:
            text = build_repeated(count, spec["target"], REPEATED_INSTRUCTION, REPEATED_CLOSING)
        self.prompts[name] = text
        pdir = self.out / "prompts"
        pdir.mkdir(exist_ok=True)
        (pdir / f"{name}.txt").write_text(text, encoding="utf-8")

    # -- one stage
    def run_stage(self, stage_id, arm, ctx):
        a = self.args
        port = self.port = self.port + 1
        cmd, env = self.command(arm, port, ctx)
        state = {"id": stage_id, "arm": arm, "ctx": ctx, "cmd": cmd, "status": "unknown", "requests": []}
        log_path = self.out / f"server-{stage_id}.log"
        log_fh = open(log_path, "wb")
        t_start = time.time()
        self.sampler.set_phase(f"{stage_id}:load")
        proc = subprocess.Popen(cmd, stdout=log_fh, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                start_new_session=True, env=env, cwd=str(self.out))
        pgid = proc.pid
        self.sampler.begin_guard(pgid, self.kill_cb)
        ready = False
        deadline = t_start + float(self.th["load_timeout_s"])
        while time.time() < deadline:
            abort = self.aborted()
            if abort:
                state.update(status="aborted_watchdog", abort_reason=abort)
                break
            rc = proc.poll()
            if rc is not None:
                state.update(status="load_failed_exit", exit_code=rc)
                break
            code, _ = sd.http_health(port, timeout=2.0)
            if code == 200:
                ready = True
                break
            time.sleep(2.0)
        else:
            state["status"] = "load_timeout"
        t_ready = time.time()
        state["load_s"] = round(t_ready - t_start, 2) if ready else None
        state["load_phase"] = sd.phase_stats(self.sampler, t_start, t_ready)
        if ready:
            state["status"] = "loaded"
            try:
                self.serve(state, port, ctx, arm, stage_id, pgid)
            except Exception as exc:  # noqa: BLE001
                state["status"] = "harness_error"
                state["harness_error"] = f"{type(exc).__name__}: {exc}"
        rss, hwm, pids = sd.group_proc_stats(pgid)
        state["teardown_rss_bytes"], state["teardown_vmhwm_bytes"] = rss, hwm
        self.sampler.set_phase(f"{stage_id}:teardown")
        self.sampler.end_guard()
        sd.kill_pgid(pgid, 12.0)
        try:
            proc.wait(timeout=20)
        except subprocess.TimeoutExpired:
            proc.kill()
        log_fh.close()
        state["log_tail"] = sd.tail_file(log_path)
        state["recovery"] = self.wait_recovery(float(self.th["cooldown_timeout_s"]))
        return state

    def serve(self, state, port, ctx, arm, stage_id, pgid):
        a = self.args
        count = self.tokenizer(port)
        wanted = prompts_for_ctx(ctx, a.n_predict)
        for spec in wanted:
            self.ensure_prompt(spec, count)
        state["prompt_tokens_on_this_server"] = {
            s["name"]: count(self.prompts[s["name"]]) for s in wanted}
        # Re-base the watchdog so its per-attempt swap deltas measure steady state, not the load.
        self.sampler.end_guard()
        self.sampler.begin_guard(pgid, self.kill_cb)
        for spec in wanted:
            for rep in range(1, a.reps + 1):
                if self.aborted():
                    state["status"] = "aborted_watchdog"
                    state["abort_reason"] = self.aborted()
                    return
                self.sampler.set_phase(f"{stage_id}:{spec['name']}:{rep}")
                payload = {"messages": [{"role": "user", "content": self.prompts[spec["name"]]}],
                           "max_tokens": a.n_predict, "temperature": 0.0, "seed": 35028,
                           "cache_prompt": False, "stream": False}
                t0 = time.time()
                r = sd.http_post_json(f"http://127.0.0.1:{port}/v1/chat/completions", payload,
                                      timeout=float(self.th["request_timeout_s"]))
                t1 = time.time()
                rec = {"prompt": spec["name"], "rep": rep, "ok": r["ok"], "wall_s": round(t1 - t0, 3),
                       "phase": sd.phase_stats(self.sampler, t0, t1)}
                if r["ok"]:
                    body = r["body"]
                    tm = body.get("timings") or {}
                    msg = (body.get("choices") or [{}])[0].get("message") or {}
                    text = (msg.get("content") or "") + "\u241e" + (msg.get("reasoning_content") or "")
                    rec.update({
                        "timings": tm,
                        "prompt_n": tm.get("prompt_n"),
                        "prefill_tok_s": tm.get("prompt_per_second"),
                        "ttft_ms": tm.get("prompt_ms"),
                        "predicted_n": tm.get("predicted_n"),
                        "decode_tok_s": tm.get("predicted_per_second"),
                        "draft_n": tm.get("draft_n"),
                        "draft_n_accepted": tm.get("draft_n_accepted"),
                        "finish_reason": (body.get("choices") or [{}])[0].get("finish_reason"),
                        "content_sha256": sha256_text(text),
                        "content_head": text[:240],
                    })
                else:
                    rec["error"] = r.get("error")
                    if self.aborted():
                        state["status"] = "aborted_watchdog"
                        state["abort_reason"] = self.aborted()
                        state["requests"].append(rec)
                        return
                state["requests"].append(rec)
                self.dump()
        state["status"] = "ok"

    def wait_recovery(self, timeout_s):
        deadline = time.time() + timeout_s
        while time.time() < deadline:
            avail = sd.read_meminfo().get("MemAvailable")
            vram = self.sampler.nvml.mem()
            used = vram["used_bytes"] if vram else None
            ok_mem = avail is not None and (self.base_avail is None or avail >= self.base_avail - 2 * sd.GIB)
            ok_vram = used is None or self.base_vram is None or used <= self.base_vram + 512 * sd.MIB
            if ok_mem and ok_vram:
                return {"recovered": True}
            time.sleep(2.0)
        return {"recovered": False}

    def dump(self):
        tmp = self.out / "bench.json.tmp"
        tmp.write_text(json.dumps(self.result, indent=2), encoding="utf-8")
        os.replace(tmp, self.out / "bench.json")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--blob", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--corpus-dir", required=True)
    ap.add_argument("--chonk-dir", default="/opt/chonk")
    ap.add_argument("--chonk-bin", default="/opt/chonk/bin")
    ap.add_argument("--stock-bin", default="/opt/stock/bin")
    ap.add_argument("--port-base", type=int, default=18200)
    ap.add_argument("--n-predict", type=int, default=N_PREDICT_DEFAULT)
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--schedule", required=True)
    args = ap.parse_args(argv)
    if os.environ.get("CHONK_ENFORCE_RAM_CHECK") != "1":
        raise SystemExit("refusing to run: set CHONK_ENFORCE_RAM_CHECK=1 (launcher RAM check stays on)")

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    th = sd.build_thresholds()
    sampler = sd.Sampler(out / "samples.jsonl", th)
    sampler.start()
    time.sleep(2.0)
    with sampler.lock:
        base = dict(sampler.samples[-1]) if sampler.samples else {}
    bench = Bench(args, out, th, sampler)
    bench.base_avail = base.get("mem_available_bytes")
    bench.base_vram = base.get("vram_used_bytes")
    bench.result = {
        "started_at": time.time(), "schedule": args.schedule, "reps": args.reps,
        "n_predict": args.n_predict, "thresholds": th, "baseline": base,
        "corpus_files": bench.doc_names, "stages": [],
        "chonk_lib_note": "chonk and stock llama-server executables are the same wrapper; the builds differ in libggml*/libllama* (see sha256s in README)",
    }
    schedule = parse_schedule(args.schedule)
    for i, (arm, ctx) in enumerate(schedule, 1):
        stage_id = f"s{i}-{arm}-{ctx // 1024}k"
        print(f"== stage {stage_id}", flush=True)
        st = bench.run_stage(stage_id, arm, ctx)
        bench.result["stages"].append(st)
        bench.dump()
        print(f"[{stage_id}] {st['status']} load_s={st.get('load_s')} requests={len(st['requests'])} "
              f"abort={st.get('abort_reason')}", flush=True)
    bench.result["finished_at"] = time.time()
    bench.dump()
    sampler.stop()
    sampler.join(timeout=5)
    return 0


if __name__ == "__main__":
    sys.exit(main())
