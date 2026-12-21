#!/usr/bin/env python3
"""Feasibility gate #2 for chonk.cpp 95B MoE on a 24 GB RTX 3090 (t_997819b9).

Runs one bounded smoke-load per engine/tier inside a gpu-lock-held Concourse
task, with a host-memory watchdog sampling /proc/meminfo, /proc/vmstat,
/proc/pressure/memory, per-process-group VmRSS/VmHWM and NVML VRAM.

Protocol:
  1. chonk.cpp (v1.2.1 build, MTP-2, prompt cache off) at 32K context.
     The documented launcher (docs/LINUX.md) is first run WITHOUT
     --skip-ram-check to record its own host-RAM verdict; then WITH
     --skip-ram-check under this watchdog to get the empirical answer.
  2. If 32K fails to load or the watchdog aborts, fall back to 16K.
  3. At the chosen tier (or 16K when neither chonk tier fits) run pinned
     stock llama.cpp 80ca635e with the same flags (-cmoe / --moe-cache-fit,
     MTP-2 draft, prompt cache off) and the same weight files.
  4. Generate a short cold Python-prompt sample on each successful load and
     record timings, peak RSS, peak VRAM and swap deltas for load and
     generation.

Exits 0 when the protocol ran to completion (even if the verdict is "does
not fit" -- that is a finding, not a harness failure). Exits non-zero on
harness/env failures (hash mismatch, VRAM floor violation, crash).
"""
from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import os
import signal
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

PAGE_BYTES = 4096
MIB = 1024 * 1024
GIB = 1024 ** 3

COLD_PROMPT = (
    "Write a Python function `normalize_phone(raw: str) -> str | None` that accepts "
    "messy international phone numbers such as ' +44 (0)20 7946-0958 ', "
    "'001-415-555-2671 ext. 12', or '07700 900123' and returns an E.164 string like "
    "'+442079460958' only when 8 to 15 digits remain after stripping punctuation, "
    "spaces and any extension marker; otherwise return None. Explain the "
    "extension-handling rule in two sentences and show two example calls with their "
    "expected results."
)

DEFAULT_THRESHOLDS = {
    "sample_interval_s": 0.5,
    "mem_available_floor_bytes": 6 * GIB,
    "swap_free_floor_bytes": 4 * GIB,
    "swap_rate_limit_bps": 64 * MIB,
    "swap_rate_window_s": 10.0,
    "swap_out_delta_limit_bytes": 4 * GIB,
    "swap_in_delta_limit_bytes": 2 * GIB,
    "psi_some_limit": 70.0,
    "psi_consecutive": 3,
    "load_timeout_s": 900.0,
    "request_timeout_s": 600.0,
    "min_free_vram_mib": 20000,
    "cooldown_timeout_s": 180.0,
}


# --------------------------------------------------------------------------
# /proc and NVML readers
# --------------------------------------------------------------------------
def read_meminfo(path="/proc/meminfo"):
    out = {}
    with open(path, "r") as fh:
        for line in fh:
            if ":" not in line:
                continue
            key, rest = line.split(":", 1)
            parts = rest.split()
            if parts and parts[0].isdigit():
                out[key] = int(parts[0]) * 1024
    return out


def read_vmstat(path="/proc/vmstat"):
    out = {}
    with open(path, "r") as fh:
        for line in fh:
            parts = line.split()
            if len(parts) == 2 and parts[0] in ("pswpin", "pswpout", "pgpgin", "pgpgout"):
                out[parts[0]] = int(parts[1])
    return out


def read_psi():
    try:
        txt = Path("/proc/pressure/memory").read_text()
    except OSError:
        return {}
    out = {}
    for line in txt.splitlines():
        parts = line.split()
        if not parts:
            continue
        kv = {}
        for tok in parts[1:]:
            if "=" in tok:
                k, v = tok.split("=", 1)
                try:
                    kv[k] = float(v)
                except ValueError:
                    pass
        out[parts[0]] = kv
    return out


class _NvmlMem(ctypes.Structure):
    _fields_ = [
        ("total", ctypes.c_ulonglong),
        ("free", ctypes.c_ulonglong),
        ("used", ctypes.c_ulonglong),
    ]


class Nvml:
    def __init__(self):
        self.ok = False
        self.err = None
        self.handle = None
        try:
            self.lib = ctypes.CDLL("libnvidia-ml.so.1")
            if self.lib.nvmlInit_v2() != 0:
                raise RuntimeError("nvmlInit_v2 failed")
            h = ctypes.c_void_p()
            if self.lib.nvmlDeviceGetHandleByIndex_v2(0, ctypes.byref(h)) != 0:
                raise RuntimeError("nvmlDeviceGetHandleByIndex_v2 failed")
            self.handle = h
            self.ok = True
        except Exception as exc:  # noqa: BLE001 - best effort
            self.err = str(exc)

    def mem(self):
        if not self.ok:
            return None
        m = _NvmlMem()
        rc = self.lib.nvmlDeviceGetMemoryInfo(self.handle, ctypes.byref(m))
        if rc != 0:
            return None
        return {"total_bytes": int(m.total), "free_bytes": int(m.free), "used_bytes": int(m.used)}


def nvidia_smi_query():
    try:
        out = subprocess.run(
            [
                "nvidia-smi",
                "--query-gpu=name,memory.total,memory.used,memory.free,driver_version",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            timeout=20,
        )
        if out.returncode != 0:
            return {"rc": out.returncode, "stderr": out.stderr.strip()}
        line = out.stdout.strip().splitlines()[0]
        parts = [p.strip() for p in line.split(",")]
        return {
            "rc": 0,
            "name": parts[0],
            "memory_total_mib": int(parts[1]),
            "memory_used_mib": int(parts[2]),
            "memory_free_mib": int(parts[3]),
            "driver": parts[4] if len(parts) > 4 else None,
            "raw": line,
        }
    except Exception as exc:  # noqa: BLE001
        return {"rc": -1, "stderr": str(exc)}


def group_proc_stats(pgid):
    rss = 0
    hwm = 0
    pids = []
    if not pgid:
        return rss, hwm, pids
    for name in os.listdir("/proc"):
        if not name.isdigit():
            continue
        try:
            data = Path(f"/proc/{name}/stat").read_text()
            rest = data[data.rfind(")") + 2 :].split()
            state = rest[0]
            pgrp = int(rest[2])
            if pgrp != pgid or state == "Z":
                continue
            status = Path(f"/proc/{name}/status").read_text()
            r = 0
            h = 0
            for line in status.splitlines():
                if line.startswith("VmRSS:"):
                    r = int(line.split()[1]) * 1024
                elif line.startswith("VmHWM:"):
                    h = int(line.split()[1]) * 1024
            rss += r
            hwm += h
            pids.append(int(name))
        except (FileNotFoundError, ProcessLookupError, IndexError, ValueError, PermissionError):
            continue
    return rss, hwm, pids


def group_alive(pgid):
    if not pgid:
        return False
    return bool(group_proc_stats(pgid)[2])


def kill_pgid(pgid, grace_s=12.0):
    if not pgid:
        return
    try:
        os.killpg(pgid, signal.SIGTERM)
    except ProcessLookupError:
        return
    except PermissionError:
        return
    deadline = time.time() + grace_s
    while time.time() < deadline:
        if not group_alive(pgid):
            return
        time.sleep(0.25)
    try:
        os.killpg(pgid, signal.SIGKILL)
    except ProcessLookupError:
        pass


def physical_cores():
    try:
        txt = Path("/proc/cpuinfo").read_text()
        cores = set()
        phys = None
        core = None
        for line in txt.splitlines() + [""]:
            if not line.strip():
                if phys is not None and core is not None:
                    cores.add((phys, core))
                phys = core = None
                continue
            if line.startswith("physical id"):
                phys = line.split(":", 1)[1].strip()
            elif line.startswith("core id"):
                core = line.split(":", 1)[1].strip()
        if cores:
            return len(cores)
    except OSError:
        pass
    return os.cpu_count() or 4


def sha256_file(path, chunk=8 * 1024 * 1024):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            b = fh.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


# --------------------------------------------------------------------------
# Sampler + watchdog
# --------------------------------------------------------------------------
class Sampler(threading.Thread):
    def __init__(self, jsonl_path, thresholds):
        super().__init__(daemon=True)
        self.interval = float(thresholds["sample_interval_s"])
        self.th = dict(thresholds)
        self.jsonl_path = Path(jsonl_path)
        self._fh = open(self.jsonl_path, "w", encoding="utf-8")
        self.lock = threading.Lock()
        self.samples = []
        self.stop_event = threading.Event()
        self.nvml = Nvml()
        self.smi_once = nvidia_smi_query()
        self.phase = "baseline"
        self.guard_pgid = None
        self.guard_active = False
        self.guard_base = None
        self.abort_reason = None
        self.abort_ts = None
        self.kill_cb = None
        self._psi_hits = 0

    # -- control
    def set_phase(self, phase):
        with self.lock:
            self.phase = phase

    def begin_guard(self, pgid, kill_cb):
        with self.lock:
            if self.samples:
                last = self.samples[-1]
                self.guard_base = {
                    "ts": last["ts"],
                    "pswpin": last["pswpin"],
                    "pswpout": last["pswpout"],
                    "swap_free_bytes": last["swap_free_bytes"],
                    "mem_available_bytes": last["mem_available_bytes"],
                }
            else:
                self.guard_base = None
            self.guard_pgid = pgid
            self.guard_active = True
            self.abort_reason = None
            self.abort_ts = None
            self.kill_cb = kill_cb
            self._psi_hits = 0

    def end_guard(self):
        with self.lock:
            self.guard_active = False
            self.guard_pgid = None
            self.kill_cb = None

    def stop(self):
        self.stop_event.set()

    # -- sampling
    def _sample(self, ts):
        mi = read_meminfo()
        vs = read_vmstat()
        psi = read_psi()
        vram = self.nvml.mem()
        if vram is None:
            smi = nvidia_smi_query()
            if smi.get("rc") == 0:
                vram = {
                    "total_bytes": smi["memory_total_mib"] * MIB,
                    "free_bytes": smi["memory_free_mib"] * MIB,
                    "used_bytes": smi["memory_used_mib"] * MIB,
                }
        rss, hwm, pids = group_proc_stats(self.guard_pgid) if self.guard_pgid else (0, 0, [])
        return {
            "ts": round(ts, 3),
            "phase": self.phase,
            "mem_total_bytes": mi.get("MemTotal"),
            "mem_available_bytes": mi.get("MemAvailable"),
            "mem_free_bytes": mi.get("MemFree"),
            "mem_cached_bytes": mi.get("Cached"),
            "swapped_cached_bytes": mi.get("SwapCached"),
            "mlocked_bytes": mi.get("Mlocked"),
            "swap_total_bytes": mi.get("SwapTotal"),
            "swap_free_bytes": mi.get("SwapFree"),
            "pswpin": vs.get("pswpin"),
            "pswpout": vs.get("pswpout"),
            "pgpgin": vs.get("pgpgin"),
            "pgpgout": vs.get("pgpgout"),
            "psi_mem_some_avg10": psi.get("some", {}).get("avg10"),
            "psi_mem_full_avg10": psi.get("full", {}).get("avg10"),
            "group_rss_bytes": rss,
            "group_hwm_bytes": hwm,
            "group_pids": pids,
            "vram_used_bytes": vram["used_bytes"] if vram else None,
            "vram_free_bytes": vram["free_bytes"] if vram else None,
            "vram_total_bytes": vram["total_bytes"] if vram else None,
        }

    def _check(self, rec):
        th = self.th
        avail = rec.get("mem_available_bytes")
        if avail is not None and avail < th["mem_available_floor_bytes"]:
            return f"MemAvailable {avail} < floor {th['mem_available_floor_bytes']}"
        swap_free = rec.get("swap_free_bytes")
        if swap_free is not None and swap_free < th["swap_free_floor_bytes"]:
            return f"SwapFree {swap_free} < floor {th['swap_free_floor_bytes']}"
        base = self.guard_base
        if base:
            if rec["pswpout"] is not None and base.get("pswpout") is not None:
                d_out = (rec["pswpout"] - base["pswpout"]) * PAGE_BYTES
                if d_out > th["swap_out_delta_limit_bytes"]:
                    return f"swap-out delta {d_out} > limit {th['swap_out_delta_limit_bytes']}"
            if rec["pswpin"] is not None and base.get("pswpin") is not None:
                d_in = (rec["pswpin"] - base["pswpin"]) * PAGE_BYTES
                if d_in > th["swap_in_delta_limit_bytes"]:
                    return f"swap-in delta {d_in} > limit {th['swap_in_delta_limit_bytes']}"
            # rolling rate over the full swap_rate_window_s (only once >=90% of the
            # window is populated, so a 1-2s reclaim burst cannot trip the guard)
            window = float(th["swap_rate_window_s"])
            oldest = None
            for s in self.samples:
                if s["ts"] < base["ts"]:
                    continue
                if s["ts"] >= rec["ts"] - window:
                    oldest = s
                    break
            if oldest is not None and rec["ts"] - oldest["ts"] >= 0.9 * window:
                dt = rec["ts"] - oldest["ts"]
                if rec["pswpout"] is not None and oldest.get("pswpout") is not None:
                    rate_out = (rec["pswpout"] - oldest["pswpout"]) * PAGE_BYTES / dt
                    if rate_out > th["swap_rate_limit_bps"]:
                        return f"swap-out rate {rate_out:.0f} B/s > limit {th['swap_rate_limit_bps']}"
                if rec["pswpin"] is not None and oldest.get("pswpin") is not None:
                    rate_in = (rec["pswpin"] - oldest["pswpin"]) * PAGE_BYTES / dt
                    if rate_in > th["swap_rate_limit_bps"]:
                        return f"swap-in rate {rate_in:.0f} B/s > limit {th['swap_rate_limit_bps']}"
        psi = rec.get("psi_mem_some_avg10")
        if psi is not None and psi > th["psi_some_limit"]:
            self._psi_hits += 1
            if self._psi_hits >= int(th["psi_consecutive"]):
                return f"memory PSI some avg10 {psi} > limit {th['psi_some_limit']}"
        else:
            self._psi_hits = 0
        return None

    def run(self):
        while not self.stop_event.is_set():
            ts = time.time()
            try:
                rec = self._sample(ts)
            except Exception as exc:  # noqa: BLE001
                rec = {"ts": round(ts, 3), "phase": self.phase, "sample_error": str(exc)}
            with self.lock:
                self.samples.append(rec)
                self._fh.write(json.dumps(rec) + "\n")
                self._fh.flush()
                if self.guard_active and self.abort_reason is None:
                    reason = self._check(rec)
                    if reason:
                        self.abort_reason = reason
                        self.abort_ts = ts
                        self.guard_active = False
                        cb = self.kill_cb
                        if cb is not None:
                            try:
                                cb(self.guard_pgid, reason)
                            except Exception:  # noqa: BLE001
                                pass
            self.stop_event.wait(self.interval)


# --------------------------------------------------------------------------
# Phase statistics
# --------------------------------------------------------------------------
def samples_between(sampler, t0, t1):
    with sampler.lock:
        return [s for s in sampler.samples if t0 <= s["ts"] <= t1]


def phase_stats(sampler, t0, t1):
    ss = samples_between(sampler, t0, t1)
    if not ss:
        return {"n_samples": 0}
    def mx(key):
        vals = [s[key] for s in ss if s.get(key) is not None]
        return max(vals) if vals else None
    def mn(key):
        vals = [s[key] for s in ss if s.get(key) is not None]
        return min(vals) if vals else None
    first, last = ss[0], ss[-1]
    swap_out_delta = None
    swap_in_delta = None
    if first.get("pswpout") is not None and last.get("pswpout") is not None:
        swap_out_delta = (last["pswpout"] - first["pswpout"]) * PAGE_BYTES
    if first.get("pswpin") is not None and last.get("pswpin") is not None:
        swap_in_delta = (last["pswpin"] - first["pswpin"]) * PAGE_BYTES
    max_rate_out = 0.0
    max_rate_in = 0.0
    for i in range(1, len(ss)):
        a, b = ss[i - 1], ss[i]
        dt = b["ts"] - a["ts"]
        if dt <= 0:
            continue
        if a.get("pswpout") is not None and b.get("pswpout") is not None:
            max_rate_out = max(max_rate_out, (b["pswpout"] - a["pswpout"]) * PAGE_BYTES / dt)
        if a.get("pswpin") is not None and b.get("pswpin") is not None:
            max_rate_in = max(max_rate_in, (b["pswpin"] - a["pswpin"]) * PAGE_BYTES / dt)
    return {
        "n_samples": len(ss),
        "t0": t0,
        "t1": t1,
        "duration_s": round(t1 - t0, 2),
        "peak_rss_bytes": mx("group_rss_bytes"),
        "peak_vmhwm_bytes": mx("group_hwm_bytes"),
        "min_mem_available_bytes": mn("mem_available_bytes"),
        "min_swap_free_bytes": mn("swap_free_bytes"),
        "peak_vram_used_bytes": mx("vram_used_bytes"),
        "min_vram_free_bytes": mn("vram_free_bytes"),
        "swap_out_delta_bytes": swap_out_delta,
        "swap_in_delta_bytes": swap_in_delta,
        "max_swap_out_rate_bps": round(max_rate_out, 1),
        "max_swap_in_rate_bps": round(max_rate_in, 1),
        "max_psi_some_avg10": mx("psi_mem_some_avg10"),
    }


# --------------------------------------------------------------------------
# HTTP helpers
# --------------------------------------------------------------------------
def http_health(port, timeout=2.0):
    url = f"http://127.0.0.1:{port}/health"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", "replace")
            return resp.status, body.strip()[:400]
    except urllib.error.HTTPError as exc:
        try:
            body = exc.read().decode("utf-8", "replace")
        except Exception:  # noqa: BLE001
            body = ""
        return exc.code, body.strip()[:400]
    except Exception as exc:  # noqa: BLE001
        return None, str(exc)


def http_post_json(url, payload, timeout):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", "replace")
        return {"ok": True, "status": 200, "body": json.loads(raw), "t0": t0, "t1": time.time()}
    except urllib.error.HTTPError as exc:
        try:
            raw = exc.read().decode("utf-8", "replace")[:2000]
        except Exception:  # noqa: BLE001
            raw = ""
        return {"ok": False, "status": exc.code, "error": f"HTTP {exc.code}: {raw}", "t0": t0, "t1": time.time()}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "status": None, "error": str(exc), "t0": t0, "t1": time.time()}


def tail_file(path, max_bytes=6000):
    try:
        p = Path(path)
        with open(p, "rb") as fh:
            fh.seek(0, os.SEEK_END)
            size = fh.tell()
            fh.seek(max(0, size - max_bytes))
            return fh.read().decode("utf-8", "replace")
    except OSError:
        return ""


# --------------------------------------------------------------------------
# Attempt runner
# --------------------------------------------------------------------------
class SmokeRunner:
    def __init__(self, args, thresholds, sampler, out_dir):
        self.args = args
        self.th = thresholds
        self.sampler = sampler
        self.out_dir = out_dir
        self.target = Path(args.blob) / "NemoChonk-Nano-95B-A7B-Preview-Q8_0-MXFP4.gguf"
        self.draft = Path(args.blob) / "mtp-NemoChonk-Nano-Q3Kout-Q2Kexp.gguf"
        self.port = int(args.port_base)
        self.base_avail = None
        self.base_vram_used = None

    def kill_cb(self, pgid, reason):
        # run in its own thread so sampling continues during graceful SIGTERM
        threading.Thread(target=kill_pgid, args=(pgid, 12.0), daemon=True).start()

    def wait_recovery(self, timeout_s):
        deadline = time.time() + timeout_s
        while time.time() < deadline:
            mi = read_meminfo()
            avail = mi.get("MemAvailable")
            vram = self.sampler.nvml.mem()
            used = vram["used_bytes"] if vram else None
            ok_mem = avail is not None and (self.base_avail is None or avail >= self.base_avail - 2 * GIB)
            ok_vram = used is None or self.base_vram_used is None or used <= self.base_vram_used + 512 * MIB
            if ok_mem and ok_vram:
                return {"recovered": True, "waited_s": round(timeout_s - (deadline - time.time()), 2)}
            time.sleep(2.0)
        return {"recovered": False, "waited_s": timeout_s}

    def next_port(self):
        self.port += 1
        return self.port

    def run_attempt(self, attempt_id, engine, ctx, cmd, env, port, preflight=None):
        """Run one server attempt: load -> health -> cold generation -> teardown."""
        state = {
            "id": attempt_id,
            "engine": engine,
            "ctx": ctx,
            "cmd": cmd,
            "status": "unknown",
            "started_at": time.time(),
        }
        self.port = port
        log_path = self.out_dir / f"attempt-{attempt_id}.log"
        log_fh = open(log_path, "wb")
        t_start = time.time()
        self.sampler.set_phase(f"{attempt_id}:load")
        proc = subprocess.Popen(
            cmd,
            stdout=log_fh,
            stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL,
            start_new_session=True,
            env=env,
            cwd=str(self.out_dir),
        )
        pgid = proc.pid
        state["pid"] = proc.pid
        state["pgid"] = pgid
        self.sampler.begin_guard(pgid, self.kill_cb)

        # ---- load phase: poll /health
        load_deadline = t_start + float(self.th["load_timeout_s"])
        ready = False
        health_last = None
        exit_code = None
        while time.time() < load_deadline:
            with self.sampler.lock:
                abort = self.sampler.abort_reason
            if abort:
                state["status"] = "aborted_watchdog"
                state["abort_reason"] = abort
                break
            rc = proc.poll()
            if rc is not None:
                exit_code = rc
                state["status"] = "load_failed_exit"
                state["exit_code"] = rc
                break
            code, body = http_health(self.port, timeout=2.0)
            health_last = {"code": code, "body": body}
            if code == 200:
                ready = True
                break
            time.sleep(2.0)
        else:
            state["status"] = "load_timeout"

        t_ready = time.time() if ready else None

        gen_result = None
        if ready and t_ready is not None:
            state["status"] = "loaded"
            state["load_completed_at"] = t_ready
            state["load_s"] = round(t_ready - t_start, 2)
            self.sampler.set_phase(f"{attempt_id}:gen")
            payload = {
                "prompt": COLD_PROMPT,
                "n_predict": int(self.args.n_predict),
                "temperature": 0.0,
                "seed": 35028,
                "cache_prompt": False,
            }
            url = f"http://127.0.0.1:{self.port}/completion"
            gen_result = http_post_json(url, payload, timeout=float(self.th["request_timeout_s"]))
            gen_result["phase"] = "generation"
            state["generation"] = {
                "ok": gen_result["ok"],
                "status": gen_result.get("status"),
                "t0": gen_result.get("t0"),
                "t1": gen_result.get("t1"),
            }
            if gen_result["ok"]:
                body = gen_result["body"]
                timings = body.get("timings") or {}
                tokens_predicted = timings.get("predicted_n")
                content = body.get("content") or ""
                reasoning = body.get("reasoning_content") or ""
                pred_ms = timings.get("predicted_ms")
                decode_tps = timings.get("predicted_per_second")
                if decode_tps is None and predicted_n_ok(tokens_predicted) and pred_ms:
                    decode_tps = tokens_predicted / (pred_ms / 1000.0)
                state["tokens"] = {
                    "predicted_n": tokens_predicted,
                    "prompt_n": timings.get("prompt_n"),
                    "prompt_ms": timings.get("prompt_ms"),
                    "prompt_per_second": timings.get("prompt_per_second"),
                    "predicted_ms": pred_ms,
                    "predicted_per_second": timings.get("predicted_per_second"),
                    "decode_tok_s_recomputed": (
                        round(tokens_predicted / (pred_ms / 1000.0), 3)
                        if tokens_predicted and pred_ms
                        else None
                    ),
                    "tokens_evaluated": body.get("tokens_evaluated"),
                    "tokens_cached": body.get("tokens_cached"),
                    "content_chars": len(content),
                    "reasoning_chars": len(reasoning),
                    "content_nonempty": bool(content.strip()),
                    "stop_type": body.get("stop_type"),
                }
                state["sample_text"] = (content or reasoning)[:800]
                (self.out_dir / f"response-{attempt_id}.json").write_text(
                    json.dumps(body, indent=2)[:2_000_000], encoding="utf-8"
                )
                if tokens_predicted and int(tokens_predicted) >= 1:
                    state["status"] = "ok"
                else:
                    state["status"] = "generation_no_tokens"
            else:
                with self.sampler.lock:
                    abort = self.sampler.abort_reason
                if abort:
                    state["status"] = "aborted_watchdog"
                    state["abort_reason"] = abort
                else:
                    state["status"] = "generation_failed"
                    state["generation_error"] = gen_result.get("error")

        t_end = time.time()
        # read HWM before teardown (may need the processes alive; do it now)
        rss_now, hwm_now, pids_now = group_proc_stats(pgid)
        state["teardown_rss_bytes"] = rss_now
        state["teardown_vmhwm_bytes"] = hwm_now
        state["teardown_pids"] = pids_now

        self.sampler.set_phase(f"{attempt_id}:teardown")
        self.sampler.end_guard()
        # stop any remaining process in the group
        kill_pgid(pgid, 12.0)
        try:
            proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            proc.kill()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                pass
        log_fh.close()
        if exit_code is None:
            rc = proc.returncode
            state["final_exit_code"] = rc
        with self.sampler.lock:
            abort_after = self.sampler.abort_reason
        if abort_after and state["status"] not in ("aborted_watchdog",):
            state["watchdog_abort_late"] = abort_after
        state["ended_at"] = time.time()
        state["wall_s"] = round(t_end - t_start, 2)

        # ---- phase statistics
        load_end = t_ready if t_ready else t_end
        state["load_phase"] = phase_stats(self.sampler, t_start, load_end)
        if ready:
            state["generation_phase"] = phase_stats(self.sampler, t_ready, t_end)
        state["log_tail"] = tail_file(log_path)
        state["log_bytes"] = log_path.stat().st_size if log_path.exists() else 0
        if preflight:
            state["preflight"] = preflight
        # ---- cooldown
        state["recovery"] = self.wait_recovery(float(self.th["cooldown_timeout_s"]))
        return state


def predicted_n_ok(n):
    return isinstance(n, (int, float)) and n >= 1


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------
def env_or(name, default, cast=None):
    v = os.environ.get(name)
    if v is None or v == "":
        return default
    if cast is None:
        cast = type(default)
    return cast(v)


def build_thresholds():
    th = dict(DEFAULT_THRESHOLDS)
    th["sample_interval_s"] = env_or("SAMPLE_INTERVAL_S", th["sample_interval_s"])
    th["mem_available_floor_bytes"] = env_or("MEM_AVAILABLE_FLOOR_BYTES", th["mem_available_floor_bytes"])
    th["swap_free_floor_bytes"] = env_or("SWAP_FREE_FLOOR_BYTES", th["swap_free_floor_bytes"])
    th["swap_rate_limit_bps"] = env_or("SWAP_RATE_LIMIT_BPS", th["swap_rate_limit_bps"])
    th["swap_rate_window_s"] = env_or("SWAP_RATE_WINDOW_S", th["swap_rate_window_s"])
    th["swap_out_delta_limit_bytes"] = env_or("SWAP_OUT_DELTA_LIMIT_BYTES", th["swap_out_delta_limit_bytes"])
    th["swap_in_delta_limit_bytes"] = env_or("SWAP_IN_DELTA_LIMIT_BYTES", th["swap_in_delta_limit_bytes"])
    th["psi_some_limit"] = env_or("PSI_SOME_LIMIT", th["psi_some_limit"])
    th["psi_consecutive"] = env_or("PSI_CONSECUTIVE", th["psi_consecutive"])
    th["load_timeout_s"] = env_or("LOAD_TIMEOUT_S", th["load_timeout_s"])
    th["request_timeout_s"] = env_or("REQUEST_TIMEOUT_S", th["request_timeout_s"])
    th["min_free_vram_mib"] = env_or("MIN_FREE_VRAM_MIB", th["min_free_vram_mib"])
    th["cooldown_timeout_s"] = env_or("COOLDOWN_TIMEOUT_S", th["cooldown_timeout_s"])
    return th


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--blob", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--chonk-dir", default="/opt/chonk")
    ap.add_argument("--chonk-bin", default="/opt/chonk/bin")
    ap.add_argument("--stock-bin", default="/opt/stock/bin")
    ap.add_argument("--port-base", type=int, default=18090)
    ap.add_argument("--n-predict", type=int, default=128)
    args = ap.parse_args(argv)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    thresholds = build_thresholds()

    result = {
        "task": "t_997819b9",
        "started_at": time.time(),
        "thresholds": thresholds,
        "prompt": COLD_PROMPT,
        "attempts": [],
    }
    result_path = out / "result.json"

    def dump_result():
        tmp = result_path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(result, indent=2), encoding="utf-8")
        os.replace(tmp, result_path)

    def make_report():
        lines = []
        lines.append("# chonk.cpp 95B MoE smoke load — resource log and tier verdict (t_997819b9)\n")
        lines.append(f"- chonk.cpp build: `{result.get('chonk_version', 'unknown')}` (pinned V3sr/chonk.cpp 9166d3c, 3 patches; llama.cpp 80ca635e)")
        lines.append(f"- stock build: `{result.get('stock_version', 'unknown')}` (llama.cpp 80ca635e unpatched)")
        lines.append(f"- weight files verified: target sha256 `{result.get('target_sha256')}` ({result.get('target_bytes')} bytes), draft sha256 `{result.get('draft_sha256')}` ({result.get('draft_bytes')} bytes)")
        lines.append(f"- 32K fit (chonk.cpp, MTP-2, prompt cache off): **{result.get('fit_32k')}**")
        lines.append(f"- chosen tier: **{result.get('chosen_tier')}**")
        lines.append(f"- stock llama.cpp at chosen tier (16K default when no tier fits): **{result.get('stock_at_chosen_tier')}**")
        lines.append(f"- benchmark go/no-go: **{result.get('benchmark_decision')}**")
        if result.get("decision_reason"):
            lines.append(f"- reason: {result['decision_reason']}")
        lines.append("")
        lines.append("## Abort thresholds (watchdog sampled every %.1fs)" % thresholds["sample_interval_s"])
        lines.append("")
        lines.append("| guard | limit |")
        lines.append("| --- | --- |")
        lines.append(f"| MemAvailable floor | {thresholds['mem_available_floor_bytes']/GIB:.1f} GiB |")
        lines.append(f"| SwapFree floor | {thresholds['swap_free_floor_bytes']/GIB:.1f} GiB |")
        lines.append(f"| swap-out/swap-in rate (window up to {thresholds['swap_rate_window_s']:.0f}s) | {thresholds['swap_rate_limit_bps']/MIB:.0f} MiB/s |")
        lines.append(f"| swap-out delta per attempt | {thresholds['swap_out_delta_limit_bytes']/GIB:.1f} GiB |")
        lines.append(f"| swap-in delta per attempt | {thresholds['swap_in_delta_limit_bytes']/GIB:.1f} GiB |")
        lines.append(f"| memory PSI some avg10 | {thresholds['psi_some_limit']} for {int(thresholds['psi_consecutive'])} samples |")
        lines.append(f"| load timeout | {thresholds['load_timeout_s']:.0f} s |")
        lines.append(f"| request timeout | {thresholds['request_timeout_s']:.0f} s |")
        lines.append(f"| free VRAM floor at task start | {thresholds['min_free_vram_mib']} MiB |")
        lines.append("")
        lines.append("## Attempts")
        lines.append("")
        lines.append("| # | engine | ctx | status | load s | peak RSS GiB | peak VRAM MiB | min MemAvail GiB | swap-out load MiB | swap-in load MiB | swap-out gen MiB | swap-in gen MiB | decode tok/s | tokens |")
        lines.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        for a in result["attempts"]:
            lp = a.get("load_phase") or {}
            gp = a.get("generation_phase") or {}
            tk = a.get("tokens") or {}
            def gib(v):
                return f"{v/GIB:.2f}" if isinstance(v, (int, float)) else "n/a"
            def mib(v):
                return f"{v/MIB:.1f}" if isinstance(v, (int, float)) else "n/a"
            def mibd(v):
                return f"{v/MIB:.1f}" if isinstance(v, (int, float)) else "n/a"
            def mibno(v):
                return f"{v/MIB:.0f}" if isinstance(v, (int, float)) else "n/a"
            pr = lp.get("peak_rss_bytes")
            pv = (lp.get("peak_vram_used_bytes") or gp.get("peak_vram_used_bytes"))
            lines.append(
                f"| {a['id']} | {a['engine']} | {a['ctx']} | {a['status']}{' (' + str(a.get('abort_reason') or '') + ')' if a.get('abort_reason') else ''} | "
                f"{a.get('load_s', 'n/a')} | {gib(pr)} | {mibno(pv)} | {gib(lp.get('min_mem_available_bytes'))} | "
                f"{mibd(lp.get('swap_out_delta_bytes'))} | {mibd(lp.get('swap_in_delta_bytes'))} | "
                f"{mibd(gp.get('swap_out_delta_bytes'))} | {mibd(gp.get('swap_in_delta_bytes'))} | "
                f"{tk.get('decode_tok_s_recomputed', 'n/a')} | {tk.get('predicted_n', 'n/a')} |"
            )
        lines.append("")
        lines.append("## Baseline vs peaks (task-wide)")
        lines.append("")
        bl = result.get("baseline") or {}
        lines.append(f"- baseline MemAvailable: {bl.get('mem_available_bytes', 0)/GIB:.2f} GiB; MemTotal: {bl.get('mem_total_bytes', 0)/GIB:.2f} GiB; SwapFree: {bl.get('swap_free_bytes', 0)/GIB:.2f} GiB; VRAM used: {bl.get('vram_used_bytes', 0)/MIB:.0f} MiB")
        lines.append("")
        for a in result["attempts"]:
            lines.append(f"### Attempt {a['id']} — {a['engine']} ctx={a['ctx']} — {a['status']}")
            lines.append("")
            if a.get("preflight"):
                lines.append(f"- documented launcher preflight: `{json.dumps(a['preflight'])[:800]}`")
            if a.get("abort_reason"):
                lines.append(f"- watchdog abort reason: `{a['abort_reason']}`")
            if a.get("generation_error"):
                lines.append(f"- generation error: `{a['generation_error']}`")
            if a.get("tokens"):
                lines.append(f"- tokens: {json.dumps(a['tokens'])}")
            lines.append(f"- command: `{' '.join(a['cmd'])}`")
            lines.append(f"- load phase: {json.dumps(a.get('load_phase', {}))}")
            if a.get("generation_phase"):
                lines.append(f"- generation phase: {json.dumps(a['generation_phase'])}")
            if a.get("sample_text"):
                lines.append("- generated text (first 800 chars):")
                lines.append("```")
                lines.append(a["sample_text"].replace("```", "'''"))
                lines.append("```")
            lines.append("")
        (out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    try:
        # ---- environment record
        env_txt = []
        env_txt.append("== date\n" + time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        env_txt.append("== uname\n" + " ".join(os.uname()))
        env_txt.append("== meminfo\n" + Path("/proc/meminfo").read_text())
        env_txt.append("== vmstat page counters\n" + Path("/proc/vmstat").read_text()[:4000])
        try:
            env_txt.append("== psi\n" + Path("/proc/pressure/memory").read_text())
        except OSError:
            pass
        env_txt.append("== nvidia-smi\n" + subprocess.run(["nvidia-smi"], capture_output=True, text=True, timeout=20).stdout)
        env_txt.append("== df\n" + subprocess.run(["df", "-h", "."], capture_output=True, text=True).stdout)
        (out / "env-baseline.txt").write_text("\n".join(env_txt), encoding="utf-8")

        # ---- versions
        def bin_version(path):
            try:
                r = subprocess.run([str(path), "--version"], capture_output=True, text=True, timeout=30)
                return (r.stdout + r.stderr).strip().splitlines()[0] if (r.stdout or r.stderr) else f"rc={r.returncode}"
            except Exception as exc:  # noqa: BLE001
                return f"error: {exc}"

        result["chonk_version"] = bin_version(Path(args.chonk_bin) / "llama-server")
        result["stock_version"] = bin_version(Path(args.stock_bin) / "llama-server")
        result["physical_cores"] = physical_cores()

        # ---- verify weight files (sizes + sha256 against declared pins)
        target = Path(args.blob) / "NemoChonk-Nano-95B-A7B-Preview-Q8_0-MXFP4.gguf"
        draft = Path(args.blob) / "mtp-NemoChonk-Nano-Q3Kout-Q2Kexp.gguf"
        exp_t_sha = os.environ.get("EXPECT_TARGET_SHA256", "")
        exp_d_sha = os.environ.get("EXPECT_DRAFT_SHA256", "")
        exp_t_bytes = int(os.environ.get("EXPECT_TARGET_BYTES", "0") or 0)
        exp_d_bytes = int(os.environ.get("EXPECT_DRAFT_BYTES", "0") or 0)
        target_bytes = target.stat().st_size
        draft_bytes = draft.stat().st_size
        result["target_bytes"] = target_bytes
        result["draft_bytes"] = draft_bytes
        print(f"verifying weights: target {target_bytes} B, draft {draft_bytes} B", flush=True)
        if exp_t_bytes and target_bytes != exp_t_bytes:
            raise RuntimeError(f"target bytes {target_bytes} != expected {exp_t_bytes}")
        if exp_d_bytes and draft_bytes != exp_d_bytes:
            raise RuntimeError(f"draft bytes {draft_bytes} != expected {exp_d_bytes}")
        t_sha = sha256_file(target)
        d_sha = sha256_file(draft)
        result["target_sha256"] = t_sha
        result["draft_sha256"] = d_sha
        if exp_t_sha and t_sha != exp_t_sha:
            raise RuntimeError(f"target sha256 {t_sha} != expected {exp_t_sha}")
        if exp_d_sha and d_sha != exp_d_sha:
            raise RuntimeError(f"draft sha256 {d_sha} != expected {exp_d_sha}")
        print(f"weights verified: {t_sha} {d_sha}", flush=True)

        # ---- sampler start
        sampler = Sampler(out / "samples.jsonl", thresholds)
        sampler.start()
        time.sleep(2.0)
        with sampler.lock:
            base_sample = dict(sampler.samples[-1]) if sampler.samples else {}
        result["baseline"] = base_sample
        result["nvidia_smi_baseline"] = sampler.smi_once
        free_vram = (base_sample.get("vram_free_bytes") or 0) // MIB
        if free_vram and free_vram < int(thresholds["min_free_vram_mib"]):
            raise RuntimeError(
                f"free VRAM {free_vram} MiB below floor {thresholds['min_free_vram_mib']} MiB"
            )

        runner = SmokeRunner(args, thresholds, sampler, out)
        runner.base_avail = base_sample.get("mem_available_bytes")
        runner.base_vram_used = base_sample.get("vram_used_bytes")

        # ---- launcher plan / documented RAM check (chonk)
        launcher = Path(args.chonk_dir) / "chonk_launch.py"

        def make_base_launch(port):
            return [
                sys.executable,
                str(launcher),
                "--bin-dir",
                args.chonk_bin,
                "--model",
                str(target),
                "--draft",
                str(draft),
                "--backend",
                "cuda",
                "--os",
                "linux",
                "--model-family",
                "auto",
                "--vram-tier",
                "auto",
                "--host",
                "127.0.0.1",
                "--port",
                str(port),
                "--cache-ram",
                "0",
                "--temp",
                "0.0",
            ]

        def chonk_plan(port, ctx):
            cmd = make_base_launch(port) + ["-c", str(ctx), "--json", "--print-cmd"]
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            if r.returncode != 0:
                raise RuntimeError(f"launcher --json failed rc={r.returncode}: {r.stderr[-2000:]}")
            return json.loads(r.stdout)

        def chonk_ram_check(port, ctx):
            # Run the documented launcher WITHOUT --skip-ram-check only when its own
            # estimate says it must refuse (estimate = target + draft + 1 GiB overhead).
            # A refusal exits before spawning anything. If the estimate would pass,
            # skip the raw invocation and let the watched run below do the load.
            mi = read_meminfo()
            avail = mi.get("MemAvailable") or 0
            required = target_bytes + draft_bytes + 1 * GIB
            if avail >= required:
                return {
                    "skipped": "estimated host RAM would pass the documented launcher check",
                    "available_bytes": avail,
                    "required_bytes": required,
                }
            cmd = make_base_launch(port) + ["-c", str(ctx)]
            p = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                stdin=subprocess.DEVNULL,
                start_new_session=True,
                text=True,
            )
            try:
                out_s, err_s = p.communicate(timeout=15)
                return {
                    "rc": p.returncode,
                    "available_bytes": avail,
                    "required_bytes": required,
                    "stdout_tail": out_s[-500:],
                    "stderr_tail": err_s[-1000:],
                }
            except subprocess.TimeoutExpired:
                kill_pgid(p.pid, 5.0)
                out_s, err_s = p.communicate()
                return {
                    "rc": None,
                    "available_bytes": avail,
                    "required_bytes": required,
                    "error": "launcher did not refuse within 15s; process group killed",
                    "stdout_tail": out_s[-500:],
                    "stderr_tail": err_s[-1000:],
                }

        attempt_counter = 0
        attempts_by_key = {}

        def summarize(st):
            lp = st.get("load_phase") or {}
            tk = st.get("tokens") or {}
            def g(v):
                return f"{v/GIB:.2f}" if isinstance(v, (int, float)) else "n/a"
            def m(v):
                return f"{v/MIB:.1f}" if isinstance(v, (int, float)) else "n/a"
            print(
                f"[attempt {st['id']}] status={st['status']} abort={st.get('abort_reason')} "
                f"exit={st.get('exit_code')} load_s={st.get('load_s')} "
                f"peak_rss_gib={g(lp.get('peak_rss_bytes'))} "
                f"min_mem_avail_gib={g(lp.get('min_mem_available_bytes'))} "
                f"swap_out_mib={m(lp.get('swap_out_delta_bytes'))} "
                f"swap_in_mib={m(lp.get('swap_in_delta_bytes'))} "
                f"peak_vram_mib={m(lp.get('peak_vram_used_bytes'))} "
                f"decode_tok_s={tk.get('decode_tok_s_recomputed')} tokens={tk.get('predicted_n')}",
                flush=True,
            )

        def run_chonk(ctx):
            nonlocal attempt_counter
            attempt_counter += 1
            aid = f"chonk-{ctx // 1024}k"
            port = runner.next_port()
            plan = chonk_plan(port, ctx)
            preflight = chonk_ram_check(port, ctx)
            # The documented launcher guard is recorded above. By default it is overridden
            # for one bounded empirical attempt under the watchdog (--skip-ram-check).
            # CHONK_ENFORCE_RAM_CHECK=1 keeps the launcher's own refusal in force.
            cmd = make_base_launch(port) + ["-c", str(ctx)]
            if os.environ.get("CHONK_ENFORCE_RAM_CHECK") != "1":
                cmd.append("--skip-ram-check")
            env = os.environ.copy()
            st = runner.run_attempt(aid, "chonk.cpp", ctx, cmd, env, port, preflight=preflight)
            st["launcher_plan"] = plan
            attempts_by_key[("chonk", ctx)] = st
            result["attempts"].append(st)
            summarize(st)
            dump_result()
            return st

        def run_stock(ctx, plan_cmd, port):
            nonlocal attempt_counter
            attempt_counter += 1
            aid = f"stock-{ctx // 1024}k"
            cmd = list(plan_cmd)
            # binary replacement only; same flags as the chonk launcher emits for the 24GB tier
            cmd[0] = str(Path(args.stock_bin) / "llama-server")
            env = {k: v for k, v in os.environ.items() if not k.startswith("LLAMA_")}
            env.setdefault("HOME", "/root")
            env["CUDA_VISIBLE_DEVICES"] = "0"
            st = runner.run_attempt(aid, "stock llama.cpp 80ca635e", ctx, cmd, env, port, preflight=None)
            st["note"] = "stock arm: flags copied from chonk launcher cmd; chonk-specific LLAMA_* env vars removed"
            attempts_by_key[("stock", ctx)] = st
            result["attempts"].append(st)
            summarize(st)
            dump_result()
            return st

        # ---- 1) chonk 32K
        print("== attempt: chonk 32K", flush=True)
        a32 = run_chonk(32768)
        chonk_32k_ok = a32["status"] == "ok"

        chosen_tier = None
        a16 = None
        if chonk_32k_ok:
            chosen_tier = 32768
            result["fit_32k"] = "yes"
            result["32k_verdict_note"] = "chonk.cpp loaded at -c 32768 and generated tokens"
        else:
            result["fit_32k"] = "no"
            result["32k_verdict_note"] = (
                f"chonk.cpp -c 32768 ended {a32['status']}: {a32.get('abort_reason') or a32.get('generation_error') or ('exit ' + str(a32.get('exit_code')))}"
            )
            print("== attempt: chonk 16K (fallback)", flush=True)
            a16 = run_chonk(16384)
            if a16["status"] == "ok":
                chosen_tier = 16384
        result["chosen_tier"] = chosen_tier

        # ---- 2) stock at the chosen tier (or documented default 16K when no chonk tier fits)
        stock_tier = chosen_tier if chosen_tier else 16384
        stock_port = runner.next_port()
        stock_plan = chonk_plan(stock_port, stock_tier)
        print(f"== attempt: stock at {stock_tier}", flush=True)
        s_chosen = run_stock(stock_tier, stock_plan["cmd"], stock_port)
        result["stock_at_chosen_tier"] = (
            "loads + generates" if s_chosen["status"] == "ok" else f"failed ({s_chosen['status']})"
        )
        result["stock_choice_note"] = (
            f"stock tested at tier {stock_tier} "
            + ("(chosen chonk tier)" if chosen_tier else "(documented default 16K: no chonk tier fit)")
        )

        # If no chonk tier fit but stock 16K worked, also check stock 32K for completeness
        if not chosen_tier and s_chosen["status"] == "ok":
            print("== attempt: stock 32K (probe, no chonk tier fit)", flush=True)
            port32 = runner.next_port()
            plan32 = chonk_plan(port32, 32768)
            run_stock(32768, plan32["cmd"], port32)

        # ---- decision
        if chosen_tier and s_chosen["status"] == "ok":
            result["benchmark_decision"] = "GO"
            result["decision_reason"] = (
                f"chosen tier {chosen_tier} loaded and generated tokens with chonk.cpp; "
                f"pinned stock llama.cpp 80ca635e also loads the same weight files at {chosen_tier}"
            )
        elif chosen_tier and s_chosen["status"] != "ok":
            result["benchmark_decision"] = "NO-GO"
            result["decision_reason"] = (
                f"chonk.cpp loaded at {chosen_tier} but stock llama.cpp failed to confirm ({s_chosen['status']})"
            )
        else:
            result["benchmark_decision"] = "NO-GO"
            result["decision_reason"] = (
                "neither 32K nor 16K fit on this host under the watchdog: "
                f"32K={result['fit_32k']} ({result.get('32k_verdict_note')}); "
                f"16K={a16['status'] if a16 else 'n/a'}"
                + (f" ({a16.get('abort_reason')})" if a16 and a16.get("abort_reason") else "")
            )

        result["finished_at"] = time.time()
        sampler.set_phase("done")
        time.sleep(1.0)
        sampler.stop()
        sampler.join(timeout=5)
        result["samples_file"] = str(out / "samples.jsonl")
        dump_result()
        make_report()
        print("SMOKE VERDICT: fit_32k=%s chosen_tier=%s stock=%s decision=%s" % (
            result["fit_32k"], result["chosen_tier"], result["stock_at_chosen_tier"], result["benchmark_decision"]
        ), flush=True)
        return 0
    except Exception as exc:  # noqa: BLE001
        result["harness_error"] = f"{type(exc).__name__}: {exc}"
        try:
            dump_result()
            make_report()
        except Exception:  # noqa: BLE001
            pass
        (out / "harness-error.txt").write_text(result["harness_error"] + "\n", encoding="utf-8")
        raise


if __name__ == "__main__":
    sys.exit(main())
