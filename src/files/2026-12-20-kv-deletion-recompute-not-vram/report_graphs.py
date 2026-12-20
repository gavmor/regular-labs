#!/usr/bin/env python3
"""Reconciled resource/timing graphs + decision-report evidence for KV reuse.

Pure-stdlib, deterministic SVG generator. Reads the committed validated pilot
and repeated-run artifacts and writes:

  graphs/<case>/<arm-run>_timeline.svg          per-arm-run two-panel timeline
  graphs/overview_<case>.svg                     aligned small multiples (3 reps x 3 arms)
  graphs/capacity_occupancy_<case>.svg           logical positions vs capacity per arm
  graphs/timing_<case>.svg                       B/C timing with N=3 dispersion
  graphs/load_vs_steady_<case>.svg               one-time load vs steady-state timing
  graphs/vram_summary_<case>.svg                 baseline/peak device VRAM
  graphs/report_graph_reconciliation.json        checks, hashes, all_ok

Only additive, non-overlapping measured categories are stacked in the VRAM
panels: worker-process NVML VRAM (lifecycle-inferred host PID; includes model
weights + KV allocation + CUDA context, no split inferred) plus non-process
residual (device used - worker process, i.e. driver + other processes). The
stack is drawn only on samples where per-process attribution exists and only
after residual >= 0 is verified at every matched sample. Logical KV occupancy
is drawn as a separate panel from backend seq_pos extrema and is never called
hardware cell occupancy. No synthetic weights/KV split is presented.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import html
import json
import math
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path

# ----------------------------------------------------------------------------- palette
BG = "#0f1115"
TEXT = "#e6e6e6"
MUTED = "#9aa4b2"
SUBTLE = "#b0bec5"
GRID = "#252a33"
AXIS = "#606a78"
PROCESS_FILL = "#1e88e5"
PROCESS_LINE = "#42a5f5"
RESID_FILL = "#6d4c41"
RESID_LINE = "#a1887f"
USED_LINE = "#f5f5f5"
FREE_LINE = "#66bb6a"
TOTAL_LINE = "#90a4ae"
OCC_LINE = "#ffb74d"
CAP_LINE = "#ef5350"
B_COLOR = "#42a5f5"
C_COLOR = "#ffa726"
A_COLOR = "#ab47bc"
NOTE_WARN = "#ffcc80"
FONT = "DejaVu Sans, Helvetica, Arial, sans-serif"

DETAIL_MAIN_PHASES = {
    "prefix", "ingest_D", "ingest_S", "transition_recompute",
    "transition_inplace", "append_Q", "forced_F",
}


# ----------------------------------------------------------------------------- helpers
def esc(s):
    return html.escape(str(s), quote=True)


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_obj(obj) -> str:
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def read_json(p: Path):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def read_json_gz(p: Path):
    with gzip.open(p, "rt", encoding="utf-8") as f:
        return json.load(f)


def median(vals):
    return statistics.median(vals)


def sample_sd(vals):
    return statistics.stdev(vals) if len(vals) > 1 else None


def close(a, b, tol=1e-3):
    if a is None or b is None:
        return False
    return abs(float(a) - float(b)) <= tol


def write_text(p: Path, text: str) -> str:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return sha256_bytes(text.encode("utf-8"))


class SVG:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}">',
            f'<rect width="100%" height="100%" fill="{BG}"/>',
        ]

    def add(self, s):
        self.parts.append(s)

    def text(self, x, y, s, size=12, fill=TEXT, anchor="start", weight="normal",
             transform=None, opacity=None):
        attrs = [f'x="{x:.2f}"', f'y="{y:.2f}"', f'fill="{fill}"',
                 f'font-family="{FONT}"', f'font-size="{size}"']
        if anchor != "start":
            attrs.append(f'text-anchor="{anchor}"')
        if weight != "normal":
            attrs.append(f'font-weight="{weight}"')
        if transform:
            attrs.append(f'transform="{transform}"')
        if opacity is not None:
            attrs.append(f'opacity="{opacity}"')
        self.add(f'<text {" ".join(attrs)}>{esc(s)}</text>')

    def rect(self, x, y, w, h, fill, opacity=1.0, stroke=None, sw=1.0, dash=None):
        a = [f'x="{x:.2f}"', f'y="{y:.2f}"', f'width="{max(w,0):.2f}"',
             f'height="{max(h,0):.2f}"', f'fill="{fill}"', f'opacity="{opacity}"']
        if stroke:
            a.append(f'stroke="{stroke}"')
            a.append(f'stroke-width="{sw}"')
        if dash:
            a.append(f'stroke-dasharray="{dash}"')
        self.add(f'<rect {" ".join(a)}/>')

    def line(self, x1, y1, x2, y2, stroke=GRID, sw=1.0, dash=None, opacity=1.0):
        a = [f'x1="{x1:.2f}"', f'y1="{y1:.2f}"', f'x2="{x2:.2f}"', f'y2="{y2:.2f}"',
             f'stroke="{stroke}"', f'stroke-width="{sw}"', f'opacity="{opacity}"']
        if dash:
            a.append(f'stroke-dasharray="{dash}"')
        self.add(f'<line {" ".join(a)}/>')

    def polyline(self, pts, stroke, sw=1.5, fill="none", dash=None, opacity=1.0):
        if not pts:
            return
        s = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
        a = [f'points="{s}"', f'stroke="{stroke}"', f'stroke-width="{sw}"',
             f'fill="{fill}"', f'opacity="{opacity}"', 'stroke-linejoin="round"']
        if dash:
            a.append(f'stroke-dasharray="{dash}"')
        self.add(f'<polyline {" ".join(a)}/>')

    def polygon(self, pts, fill, opacity=1.0, stroke="none", sw=0.0):
        if len(pts) < 3:
            return
        s = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
        self.add(f'<polygon points="{s}" fill="{fill}" opacity="{opacity}" '
                 f'stroke="{stroke}" stroke-width="{sw}"/>')

    def circle(self, x, y, r, fill, stroke=None, sw=1.0, opacity=1.0):
        a = [f'cx="{x:.2f}"', f'cy="{y:.2f}"', f'r="{r:.2f}"', f'fill="{fill}"',
             f'opacity="{opacity}"']
        if stroke:
            a.append(f'stroke="{stroke}"')
            a.append(f'stroke-width="{sw}"')
        self.add(f'<circle {" ".join(a)}/>')

    def finish(self):
        self.add("</svg>")
        return "\n".join(self.parts) + "\n"


def nice_ticks(vmax, n=5):
    if vmax <= 0:
        return [0.0]
    raw = vmax / n
    mag = 10 ** math.floor(math.log10(raw))
    for m in (1, 2, 2.5, 5, 10):
        step = m * mag
        if step >= raw:
            break
    out = []
    v = 0.0
    while v <= vmax * 1.0001:
        out.append(v)
        v += step
    return out


def draw_legend(svg, x, y, items, size=10, gap=20):
    """items: list of (kind, label, color). kind in line/fill/dash."""
    cx = x
    for kind, label, color in items:
        if kind == "line":
            svg.line(cx, y - 3, cx + 20, y - 3, stroke=color, sw=2.4)
        elif kind == "dash":
            svg.line(cx, y - 3, cx + 20, y - 3, stroke=color, sw=2.0, dash="4,2")
        else:
            svg.rect(cx, y - 9, 20, 11, color, opacity=0.75)
        svg.text(cx + 26, y, label, size=size, fill=TEXT)
        cx += 26 + len(label) * size * 0.56 + gap
    return cx


# ----------------------------------------------------------------------------- data model
class ArmCase:
    def __init__(self, case, arm, rep, results, fixtures, startup, effective):
        self.case = case
        self.arm = arm
        self.rep = rep
        self.results = results
        self.fixtures = fixtures
        self.startup = startup
        self.effective = effective
        self.key = f"arm-{case}-r{rep}-{arm.lower()}"
        self.prefix = f"m_{case}_r{rep}_{arm.upper()}"
        self.arm_data = results["arms"][self.key]
        self.n_ctx = int(results["n_ctx"])
        self.kv_mib = float(startup["kv_size"]["total_mib"])
        self.kv_cells = int(startup["kv_size"]["cells"])
        self.kv_layers = int(startup["kv_size"]["layers"])
        self.kv_type_k = startup["kv_size"]["type_k"]
        self.kv_type_v = startup["kv_size"]["type_v"]
        self.phase_records = sorted(
            self.arm_data["phase_records"], key=lambda r: int(r["start"]["t_mono_ns"])
        )
        self.main_phases = [p for p in self.phase_records
                            if p.get("phase") in DETAIL_MAIN_PHASES]
        self.diag_phases = [p for p in self.phase_records
                            if str(p.get("phase", "")).startswith("diag")]
        self.warmup_phases = [p for p in self.phase_records
                              if str(p.get("phase", "")).startswith("warmup")]
        self.totals = self.arm_data["totals"]

    def load_data(self, results_dir: Path):
        adir = results_dir / f"measure-{self.case}-vram" / self.key
        data_path = adir / f"vram_{self.prefix}.data.json"
        self.data_path = data_path
        self.data = read_json(data_path)
        self.rec_path = adir / "vram_reconciliation.json"
        self.rec = read_json(self.rec_path)
        self.series = self.data["series"]
        self.window_start = int(self.data["window_start_mono_ns"])
        self.window_end = int(self.data["window_end_mono_ns"])

    def rel_x(self, mono_ns):
        return (int(mono_ns) - self.window_start) / 1e9

    def logical_steps(self):
        """Main-path logical positions from backend seq_pos extrema.

        Returns list of (phase, round, start_x, end_x, before_tokens, after_tokens, record).
        before/after = seq_pos_max + 1 (0 when extrema are [-1,-1]).
        """
        out = []
        prev = 0
        for r in self.main_phases:
            ext_s = r.get("extrema_start") or [-1, -1]
            ext_e = r.get("extrema_end") or [-1, -1]
            before = int(ext_s[1]) + 1 if int(ext_s[1]) >= 0 else prev
            after = int(ext_e[1]) + 1 if int(ext_e[1]) >= 0 else before
            out.append({
                "phase": r.get("phase"), "round": r.get("round"),
                "start_x": self.rel_x(r["start"]["t_mono_ns"]),
                "end_x": self.rel_x(r["end"]["t_mono_ns"]),
                "before": before, "after": after, "record": r,
            })
            prev = after
        return out


# ----------------------------------------------------------------------------- common checks
def settings_checks(case_results, case):
    startup = case_results["common_settings"]["startup_log_parse"]
    eff = case_results["common_settings"]["effective"]
    n_ctx = int(case_results["n_ctx"])
    fixture = case_results["fixture"]
    checks = {
        "case_gate_pass": case_results.get("case_gate_pass", True),
        "n_ctx_matches_startup_log": int(startup["n_ctx"]) == n_ctx == int(eff["llama_n_ctx"]) == int(fixture["n_ctx_target"]),
        "n_ctx_seq_matches": int(startup["n_ctx_seq"]) == n_ctx == int(eff["llama_n_ctx_seq"]),
        "kv_cells_equal_n_ctx": int(startup["kv_size"]["cells"]) == n_ctx,
        "kv_type_f16": startup["kv_size"]["type_k"] == "f16" and startup["kv_size"]["type_v"] == "f16",
        "kv_layers_48": int(startup["kv_size"]["layers"]) == 48,
        "kv_allocation_matches": close(startup["kv_size"]["total_mib"], 768.0 if case == "8k" else 1536.0, 1e-6),
        "flash_attn_disabled": startup.get("flash_attn") == "disabled",
        "offload_49_of_49": bool(startup.get("offload", {}).get("full")) and int(startup["offload"]["offloaded"]) == 49 and int(startup["offload"]["total"]) == 49,
        "freq_scale_1": close(startup.get("freq_scale"), 1.0, 1e-9),
        "batch_ubatch_512": int(startup["n_batch"]) == 512 and int(startup["n_ubatch"]) == 512,
        "seed_42": int(case_results["arms"][f"arm-{case}-r1-a"]["requested_settings"]["seed"]) == 42,
    }
    return checks, startup, eff


def build_arm_checks(ac: ArmCase, results_dir: Path, fixtures, startup, effective, case_results):
    """Reconcile one arm-run's plotted series and phase data to stored results."""
    d = ac.data
    arm = ac.arm_data
    series = ac.series
    checks = {}

    checks["arm_ok"] = bool(arm.get("ok"))
    checks["series_nonempty"] = len(series) > 0
    checks["phase_records_present"] = len(ac.phase_records) > 0
    checks["data_prefix_matches"] = d.get("prefix") == ac.prefix
    checks["window_positive"] = ac.window_end > ac.window_start

    # x axis reconstruction
    max_x_err = 0.0
    for s in series:
        exp = round((int(s["t_mono_ns"]) - ac.window_start) / 1e9, 4)
        max_x_err = max(max_x_err, abs(float(s["x_s"]) - exp))
    checks["x_time_reconstruction"] = max_x_err <= 1e-4
    xs = [float(s["x_s"]) for s in series]
    checks["x_monotonic"] = all(xs[i] <= xs[i + 1] + 1e-9 for i in range(len(xs) - 1))
    checks["x_within_window"] = min(xs) >= -1e-4 and max(xs) <= (ac.window_end - ac.window_start) / 1e9 + 0.02

    # used + free = total
    max_uf_err = 0.0
    for s in series:
        if s.get("free_mib") is not None and s.get("total_mib") is not None:
            max_uf_err = max(max_uf_err, abs((float(s["used_mib"]) + float(s["free_mib"])) - float(s["total_mib"])))
    checks["used_plus_free_equals_total"] = max_uf_err <= 0.003

    used_vals = [float(s["used_mib"]) for s in series]
    free_vals = [float(s["free_mib"]) for s in series if s.get("free_mib") is not None]
    total_vals = [float(s["total_mib"]) for s in series if s.get("total_mib") is not None]
    raw_used_min, raw_used_max = min(used_vals), max(used_vals)
    raw_free_min = min(free_vals) if free_vals else None

    # cross-check against results summary + original per-arm reconciliation
    ww = arm["vram"]["worker_window"]
    checks["max_used_matches_results_worker_window"] = close(raw_used_max, ww["max_used_mib"], 0.003)
    checks["min_free_matches_results_worker_window"] = close(raw_free_min, ww["min_free_mib"], 0.003)
    baseline_free = float(arm["vram"]["baseline"]["free_mib"])
    series_first_free = total_vals[0] - used_vals[0] if total_vals else None
    checks["baseline_free_matches_results"] = (
        close(baseline_free, arm["vram"]["baseline"]["free_mib"], 0.003)
        and close(baseline_free, arm.get("baseline_free_mib"), 0.003)
        and close(baseline_free, ac.rec.get("baseline_free_mib"), 0.003)
    )
    # The sampler's pre-spawn baseline sample and the first in-window sample can
    # differ slightly if device activity changes at spawn; record it explicitly.
    checks["series_first_free_close_to_pre_spawn_baseline"] = (
        series_first_free is not None and abs(series_first_free - baseline_free) <= 1.0
    )
    checks["steady_state_max_used_matches_results"] = close(max(used_vals), arm["vram"]["steady_state_timed_window"]["max_used_mib"], 0.003) or arm["vram"]["steady_state_timed_window"]["max_used_mib"] <= raw_used_max + 0.003

    # original per-arm plot reconciliation
    rec_plots = ac.rec.get("plots") or []
    rec0 = rec_plots[0] if rec_plots else {}
    checks["original_vram_reconciliation_all_ok"] = bool(ac.rec.get("all_plots_ok")) and bool(rec0.get("ok"))
    checks["original_checks_all_true"] = bool(rec0.get("checks")) and all(bool(v) for v in rec0["checks"].values())
    checks["original_min_max_match"] = (
        close(rec0.get("min_used_mib"), raw_used_min, 0.003)
        and close(rec0.get("max_used_mib"), raw_used_max, 0.003)
        and close(rec0.get("min_free_mib"), raw_free_min, 0.003)
    )
    checks["original_plotted_count_matches"] = rec0.get("plotted_samples") == len(series)

    # stack: process + residual = used, residual >= 0 at every matched sample
    matched = []
    unmatched = []
    for i, s in enumerate(series):
        if s.get("process_mib") is None:
            unmatched.append(i)
        else:
            matched.append((i, float(s["process_mib"]), float(s["used_mib"]) - float(s["process_mib"])))
    residuals = [r for _, _, r in matched]
    max_stack_err = 0.0
    for i, proc, resid in matched:
        u = float(series[i]["used_mib"])
        max_stack_err = max(max_stack_err, abs((proc + resid) - u))
    checks["stack_has_matched_samples"] = len(matched) > 0
    checks["stack_residual_nonnegative"] = (min(residuals) >= 0.0) if residuals else False
    checks["stack_matched_plus_unmatched_equals_total"] = len(matched) + len(unmatched) == len(series)
    checks["stack_sums_reconcile_to_used"] = max_stack_err <= 1e-6
    checks["no_synthetic_weights_kv_split"] = True  # negative check; not used as a positive assertion of a split

    # phase time alignment
    phase_in_window = True
    for p in ac.phase_records:
        ps, pe = int(p["start"]["t_mono_ns"]), int(p["end"]["t_mono_ns"])
        if ps < ac.window_start - 1 or pe > ac.window_end + 1:
            phase_in_window = False
    checks["all_phases_within_worker_window"] = phase_in_window
    checks["rounds_1_2_3_present"] = sorted({int(p["round"]) for p in ac.main_phases if p.get("round") is not None}) == [1, 2, 3]
    checks["diag_phase_count_6"] = len(ac.diag_phases) == 6

    # logical occupancy / final tokens
    steps = ac.logical_steps()
    final_tokens = steps[-1]["after"] if steps else None
    peak_tokens = max([s["after"] for s in steps] + [s["before"] for s in steps]) if steps else 0
    checks["logical_final_matches_totals_maxpos"] = final_tokens == int(arm["totals"]["max_logical_position"]) + 1
    checks["logical_final_matches_totals_total"] = final_tokens == int(arm["totals"]["total_logical_tokens"])
    bounds = fixtures["context_bounds"]["full_3_rounds"]
    expected_final = {
        "A": int(bounds["A_growth_tokens"]),
        "B": int(bounds["B_recompute_survivor_tokens"]),
        "C": int(bounds["C_inplace_survivor_tokens"]),
    }[ac.arm]
    checks["logical_final_matches_fixture_bound"] = final_tokens == expected_final
    checks["logical_within_capacity"] = peak_tokens <= ac.n_ctx

    # recompute / removal accounting
    if ac.arm == "B":
        rec_tokens = [int(p["tokens_decoded"]) for p in ac.main_phases
                      if p.get("phase") == "transition_recompute"]
        checks["B_recompute_sum_matches_totals"] = sum(rec_tokens) == int(arm["totals"]["total_tokens_recomputed"]) and len(rec_tokens) == 3
        checks["B_recompute_counts_expected"] = (
            rec_tokens == ([528, 617, 706] if ac.case == "8k" else [8720, 8809, 8898])
        )
        checks["B_final_equals_survivor_bound"] = final_tokens == expected_final
    elif ac.arm == "C":
        widths = []
        ok_ops = True
        for p in ac.main_phases:
            if p.get("phase") == "transition_inplace":
                ops = p.get("cache_ops") or []
                rm = [o for o in ops if o.get("op") == "seq_rm"]
                ad = [o for o in ops if o.get("op") == "seq_add"]
                if not rm or not ad or rm[0].get("returned") is not True or ad[0].get("can_shift") is not True:
                    ok_ops = False
                else:
                    widths.append(int(rm[0]["end"]) - int(rm[0]["start"]))
                    if int(p["tokens_decoded"]) != 0:
                        ok_ops = False
        checks["C_seq_rm_true_and_can_shift"] = ok_ops and len(widths) == 3
        checks["C_removed_widths_2048_each"] = widths == [2048, 2048, 2048]
        checks["C_zero_survivor_recompute"] = int(arm["totals"]["total_tokens_recomputed"]) == 0
    else:
        checks["A_growth_tokens_expected"] = (
            final_tokens == (6923 if ac.case == "8k" else 15115)
        )

    # final values
    info = {
        "series_samples": len(series),
        "window_duration_s": round((ac.window_end - ac.window_start) / 1e9, 4),
        "max_x_s": round(max(xs), 4),
        "max_x_reconstruction_err_s": round(max_x_err, 8),
        "max_used_free_total_err_mib": round(max_uf_err, 6),
        "raw_used_min_mib": round(raw_used_min, 3),
        "raw_used_max_mib": round(raw_used_max, 3),
        "raw_free_min_mib": round(raw_free_min, 3) if raw_free_min is not None else None,
        "baseline_free_mib": round(baseline_free, 3),
        "series_first_free_mib": round(series_first_free, 3) if series_first_free is not None else None,
        "series_first_free_minus_baseline_mib": round(series_first_free - baseline_free, 3) if series_first_free is not None else None,
        "stack_matched_samples": len(matched),
        "stack_unmatched_samples": len(unmatched),
        "stack_unmatched_indices": unmatched[:20],
        "stack_min_residual_mib": round(min(residuals), 3) if residuals else None,
        "stack_max_sum_err_mib": max_stack_err,
        "process_max_mib": round(max(p for _, p, _ in matched), 3) if matched else None,
        "final_logical_tokens": final_tokens,
        "peak_logical_tokens": peak_tokens,
        "capacity_tokens": ac.n_ctx,
        "final_occupancy_pct": round(100.0 * final_tokens / ac.n_ctx, 2) if final_tokens is not None else None,
        "kv_allocation_mib": ac.kv_mib,
        "kv_cells": ac.kv_cells,
        "phase_count_main": len(ac.main_phases),
        "phase_count_diag": len(ac.diag_phases),
        "load_seconds": float(ac.totals["load_seconds"]),
        "warmup_seconds": float(ac.totals["warmup_seconds"]),
        "timed_post_ingestion_qf_seconds": float(ac.totals["total_post_ingestion_transition_QF_seconds"]),
        "diagnostics_phase_seconds": float(ac.totals["diagnostics_phase_seconds"]),
        "unload_seconds": float(ac.totals["unload_seconds"]),
        "model_hash_seconds": float(ac.totals["model_hash_seconds"]),
        "tokens_recomputed": int(ac.totals["total_tokens_recomputed"]),
        "final_main_phase": steps[-1]["phase"] if steps else None,
    }
    # negative check is recorded separately and must never appear as a positive claim
    negative = {"synthetic_kv_or_weights_split_present": False, "physical_cell_reuse_claimed": False}
    ok = all(bool(v) for v in checks.values()) and not any(negative.values())
    return {"ok": ok, "checks": checks, "negative_checks": negative, "info": info, "steps": steps, "matched": matched, "unmatched": unmatched}


# ----------------------------------------------------------------------------- detailed per-arm timeline
def render_timeline(ac: ArmCase, bc: dict, out_path: Path):
    W, H = 1200, 860
    left, right = 86, 30
    pw = W - left - right
    p1_top, p1_h = 116, 316
    p1_bot = p1_top + p1_h
    p2_top, p2_h = 486, 194
    p2_bot = p2_top + p2_h

    series = ac.series
    steps = bc["steps"]
    xmax = max([float(s["x_s"]) for s in series] + [0.01])
    total_mib = max([float(s["total_mib"]) for s in series if s.get("total_mib") is not None] + [24576.0])
    ymax = max(total_mib, 24576.0)

    def X(t):
        return left + max(0.0, min(1.0, t / xmax)) * pw

    def Y1(v):
        return p1_top + (1.0 - max(0.0, min(v, ymax)) / ymax) * p1_h

    def Y2(v):
        return p2_top + (1.0 - max(0.0, min(v, ac.n_ctx)) / ac.n_ctx) * p2_h

    svg = SVG(W, H)
    title = f"Arm {ac.arm} ({'growth reference, unmatched' if ac.arm == 'A' else 'matched B/C comparator'}) — {ac.case} case, rep {ac.rep}"
    svg.text(left, 26, title, size=17, weight="bold")
    sub = (f"n_ctx={ac.n_ctx} | KV alloc {ac.kv_mib:.0f} MiB ({ac.kv_cells} cells, F16, {ac.kv_layers} layers; reserved) | "
           f"device total {total_mib:.0f} MiB | x={bc['info']['window_duration_s']:.2f} s from worker spawn")
    svg.text(left, 45, sub, size=11, fill=SUBTLE)
    sub2 = (f"one-time: load {ac.totals['load_seconds']:.2f} s, warmup {ac.totals['warmup_seconds']:.2f} s, "
            f"diag {ac.totals['diagnostics_phase_seconds']:.2f} s, unload {ac.totals['unload_seconds']:.2f} s | "
            f"steady timed (transition+Q/F) {ac.totals['total_post_ingestion_transition_QF_seconds']:.3f} s | "
            f"recomputed {int(ac.totals['total_tokens_recomputed'])} tokens")
    svg.text(left, 62, sub2, size=10.5, fill=SUBTLE)

    legend_items = [
        ("fill", "worker process VRAM (inferred PID)", PROCESS_FILL),
        ("fill", "non-process residual (driver+other)", RESID_FILL),
        ("line", "device used", USED_LINE),
        ("line", "device free", FREE_LINE),
        ("dash", "device total", TOTAL_LINE),
        ("line", "logical positions (extrema)", OCC_LINE),
    ]
    draw_legend(svg, left, 82, legend_items, size=9.3, gap=12)

    # ---- phase group bands spanning both panels
    t0 = 0.0
    first_phase_start = ac.rel_x(ac.phase_records[0]["start"]["t_mono_ns"]) if ac.phase_records else 0.0
    warm_s = ac.rel_x(min(int(p["start"]["t_mono_ns"]) for p in ac.warmup_phases)) if ac.warmup_phases else first_phase_start
    warm_e = ac.rel_x(max(int(p["end"]["t_mono_ns"]) for p in ac.warmup_phases)) if ac.warmup_phases else warm_s
    main_s = ac.rel_x(min(int(p["start"]["t_mono_ns"]) for p in ac.main_phases)) if ac.main_phases else warm_e
    main_e = ac.rel_x(max(int(p["end"]["t_mono_ns"]) for p in ac.main_phases)) if ac.main_phases else main_s
    diag_s = ac.rel_x(min(int(p["start"]["t_mono_ns"]) for p in ac.diag_phases)) if ac.diag_phases else main_e
    diag_e = ac.rel_x(max(int(p["end"]["t_mono_ns"]) for p in ac.diag_phases)) if ac.diag_phases else diag_s
    groups = [
        ("load+setup", t0, first_phase_start, "#37474f"),
        ("warmup", warm_s, warm_e, "#455a64"),
        ("main path: prefix + 3 rounds", main_s, main_e, "#263238"),
        ("diagnostics (excluded)", diag_s, diag_e, "#3e2723"),
        ("unload", diag_e, xmax, "#37474f"),
    ]
    for name, s, e, col in groups:
        if e <= s:
            continue
        for top, h in ((p1_top, p1_h), (p2_top, p2_h)):
            svg.rect(X(s), top, max(X(e) - X(s), 0.6), h, col, opacity=0.45)
        svg.line(X(s), p1_top, X(s), p1_bot, stroke="#607d8b", sw=0.8, dash="3,3", opacity=0.8)
    # group labels only where they fit
    for name, s, e, col in groups:
        wpx = X(e) - X(s)
        need = len(name) * 5.6 + 8
        if wpx >= need:
            svg.text((X(s) + X(e)) / 2, p1_top + 13, name, size=9, fill=SUBTLE, anchor="middle")
        elif wpx >= 16:
            svg.text((X(s) + X(e)) / 2, p1_top + 13, name.split(" ")[0][:8], size=8, fill=SUBTLE, anchor="middle")

    # round boundary lines and labels in main path
    for rno in (1, 2, 3):
        rps = [p for p in ac.main_phases if p.get("round") == rno]
        if not rps:
            continue
        rs = ac.rel_x(min(int(p["start"]["t_mono_ns"]) for p in rps))
        re_ = ac.rel_x(max(int(p["end"]["t_mono_ns"]) for p in rps))
        svg.line(X(rs), p1_top, X(rs), p2_bot, stroke="#78909c", sw=0.7, dash="2,3", opacity=0.7)
        if X(re_) - X(rs) >= 18:
            svg.text((X(rs) + X(re_)) / 2, p1_top + 28, f"r{rno}", size=9, fill=SUBTLE, anchor="middle")

    # ---- Panel 1: physical VRAM (stack only matched samples, used/free/total lines)
    p1_label = "Physical VRAM (MiB) — additive stack: worker process + non-process residual = device used"
    svg.text(left, p1_top - 12, p1_label, size=12, weight="bold", fill=TEXT)

    for v in nice_ticks(ymax, 6):
        y = Y1(v)
        svg.line(left, y, left + pw, y, stroke=GRID, sw=1)
        svg.text(left - 8, y + 4, f"{v:.0f}", size=10, fill=MUTED, anchor="end")
    svg.line(left, p1_top, left, p1_bot, stroke=AXIS)
    svg.line(left, p1_bot, left + pw, p1_bot, stroke=AXIS)
    svg.text(20, p1_top + p1_h / 2, "MiB", size=11, fill=MUTED, anchor="middle",
             transform=f"rotate(-90 20 {p1_top + p1_h / 2})")

    # device total line
    total_const = total_mib
    svg.line(left, Y1(total_const), left + pw, Y1(total_const), stroke=TOTAL_LINE, sw=1.2, dash="6,4", opacity=0.9)
    # baseline used line
    base_used = total_const - float(bc["info"]["baseline_free_mib"])
    svg.line(left, Y1(base_used), left + pw, Y1(base_used), stroke=FREE_LINE, sw=0.8, dash="2,4", opacity=0.6)

    # stack polygons over contiguous matched runs
    matched_idx = set(i for i, _, _ in bc["matched"])
    runs = []
    cur = []
    for i in range(len(series)):
        if i in matched_idx:
            cur.append(i)
        else:
            if cur:
                runs.append(cur)
                cur = []
    if cur:
        runs.append(cur)
    for run in runs:
        if len(run) < 2:
            continue
        pts_proc = [(X(float(series[i]["x_s"])), Y1(0.0)) for i in run]
        pts_proc += [(X(float(series[i]["x_s"])), Y1(float(series[i]["process_mib"]))) for i in run]
        svg.polygon(pts_proc, PROCESS_FILL, opacity=0.55)
        pts_res_upper = [(X(float(series[i]["x_s"])), Y1(float(series[i]["used_mib"]))) for i in run]
        pts_res_lower = [(X(float(series[i]["x_s"])), Y1(float(series[i]["process_mib"]))) for i in reversed(run)]
        svg.polygon(pts_res_upper + pts_res_lower, RESID_FILL, opacity=0.68)
        svg.polyline([(X(float(series[i]["x_s"])), Y1(float(series[i]["process_mib"]))) for i in run],
                     PROCESS_LINE, sw=1.1, opacity=0.9)

    used_pts = [(X(float(s["x_s"])), Y1(float(s["used_mib"]))) for s in series]
    free_pts = [(X(float(s["x_s"])), Y1(float(s["free_mib"]))) for s in series if s.get("free_mib") is not None]
    svg.polyline(used_pts, USED_LINE, sw=1.7)
    svg.polyline(free_pts, FREE_LINE, sw=1.2)
    # mark unmatched stack samples subtly
    for i in bc["unmatched"]:
        s = series[i]
        svg.circle(X(float(s["x_s"])), Y1(float(s["used_mib"])), 2.0, "#ffcc80", opacity=0.9)

    p1_note = (f"peak used {bc['info']['raw_used_max_mib']:.1f} MiB | min free {bc['info']['raw_free_min_mib']:.1f} MiB | "
               f"baseline free {bc['info']['baseline_free_mib']:.1f} MiB | stack on {bc['info']['stack_matched_samples']}/{bc['info']['series_samples']} samples "
               f"(orange dots = unmatched; residual >= {bc['info']['stack_min_residual_mib']:.1f} MiB)")
    svg.text(left, p1_bot - 8, p1_note, size=10, fill=NOTE_WARN)

    # ---- Panel 2: logical positions vs capacity
    svg.text(left, p2_top - 12,
             "Logical context positions vs capacity — backend seq_pos extrema (logical, NOT hardware cell occupancy)",
             size=12, weight="bold", fill=TEXT)
    for frac in (0.0, 0.25, 0.5, 0.75, 1.0):
        v = frac * ac.n_ctx
        y = Y2(v)
        svg.line(left, y, left + pw, y, stroke=GRID, sw=1)
        svg.text(left - 8, y + 4, f"{int(round(v))}", size=10, fill=MUTED, anchor="end")
    svg.line(left, p2_top, left, p2_bot, stroke=AXIS)
    svg.line(left, p2_bot, left + pw, p2_bot, stroke=AXIS)
    svg.text(20, p2_top + p2_h / 2, "tokens", size=11, fill=MUTED, anchor="middle",
             transform=f"rotate(-90 20 {p2_top + p2_h / 2})")
    svg.line(left, Y2(ac.n_ctx), left + pw, Y2(ac.n_ctx), stroke=CAP_LINE, sw=1.4, dash="6,3")
    svg.text(left + pw - 4, Y2(ac.n_ctx) + 13,
             f"capacity n_ctx={ac.n_ctx} cells = {ac.kv_mib:.0f} MiB reserved F16 KV (not reduced by deletion)",
             size=9.5, fill=CAP_LINE, anchor="end")

    occ_pts = []
    for st in steps:
        occ_pts.append((X(st["start_x"]), Y2(st["before"])))
        occ_pts.append((X(st["end_x"]), Y2(st["after"])))
    svg.polyline(occ_pts, OCC_LINE, sw=2.0)
    for st in steps:
        svg.circle(X(st["end_x"]), Y2(st["after"]), 2.2, OCC_LINE)

    final_s = f"final {bc['info']['final_logical_tokens']} tokens ({bc['info']['final_occupancy_pct']:.1f}% of capacity)"
    peak_s = f"peak {bc['info']['peak_logical_tokens']} tokens"
    svg.text(left + 8, p2_top + 18, f"{final_s} | {peak_s}", size=10.5, fill=OCC_LINE)
    if ac.arm == "A":
        detail = "A retains every D_r: growth reference, not positionally or semantically matched to B/C."
    elif ac.arm == "B":
        rec_list = [int(p["tokens_decoded"]) for p in ac.main_phases if p.get("phase") == "transition_recompute"]
        detail = (f"B per round: clear KV + replay survivors — recomputed tokens {', '.join(str(x) for x in rec_list)} "
                  f"(total {sum(rec_list)}); final logical positions match C.")
    else:
        widths = []
        for p in ac.main_phases:
            if p.get("phase") == "transition_inplace":
                rm = [o for o in (p.get("cache_ops") or []) if o.get("op") == "seq_rm"]
                if rm:
                    widths.append(int(rm[0]["end"]) - int(rm[0]["start"]))
        detail = (f"C per round: seq_rm(D_r) true + seq_add shift −2048 (can_shift true); 0 survivor tokens decoded; "
                  f"removed ranges {', '.join(str(w) for w in widths)} tokens (total {sum(widths)}).")
    svg.text(left + 8, p2_top + 36, detail, size=9.5, fill=SUBTLE)

    # x-axis ticks
    ticks = nice_ticks(xmax, 6)
    for tv in ticks:
        x = X(tv)
        svg.line(x, p2_bot, x, p2_bot + 5, stroke=AXIS)
        svg.text(x, p2_bot + 18, f"{tv:.1f}", size=10, fill=MUTED, anchor="middle")
    svg.text(left + pw / 2, p2_bot + 38, "seconds from worker spawn (one monotonic clock; phase boundaries synchronized)",
             size=11, fill=MUTED, anchor="middle")

    # footnotes / sampling blind spots
    notes = [
        "Sampling: NVML target 100 ms (actual intervals recorded); peaks shorter than cadence are lower bounds; device usage includes driver/other processes.",
        "Stack only additive measured categories: worker process (NVML per-process; host PID lifecycle-inferred, namespace_exact=false; includes weights+KV+CUDA context, no split inferred)",
        "  + non-process residual (device used - worker process; driver + other processes). Residual >= 0 verified at every matched sample; stack omitted where per-process attribution absent.",
        "Occupancy limits: backend reports seq_pos_min/max extrema and seq_rm return/can_shift only; live/reusable cell counters, interior cell occupancy, token identity and K/V contents unavailable; physical cell reuse unverified.",
        "C survivors attended to deleted D_r before K-shift; B recomputed without D_r. Equal IDs/positions do not imply equal KV, logits or quality. Diagnostics excluded from primary timings.",
    ]
    yy = p2_bot + 62
    for i, n in enumerate(notes):
        svg.text(left, yy + i * 15, n, size=9.3, fill=MUTED)
    return svg.finish()


# ----------------------------------------------------------------------------- overview small multiples
def render_overview(case, arms: list[ArmCase], bcs: dict, results, out_path: Path, n_ctx, kv_mib):
    W, H = 1260, 1080
    left, right, top, bottom = 70, 24, 106, 48
    cols, rows = 3, 3
    gap_x, gap_y = 26, 28
    cw = (W - left - right - gap_x * (cols - 1)) / cols
    ch = (H - top - bottom - gap_y * (rows - 1)) / rows
    ymax = 24576.0
    by_arm_rep = {(a.arm, a.rep): a for a in arms}
    order_by_rep = {i + 1: "".join(o) for i, o in enumerate(results.get("arm_order_per_repetition", []))}

    svg = SVG(W, H)
    svg.text(left, 26, f"Repeated runs — {case} case (n_ctx={n_ctx}): aligned small multiples per arm and repetition", size=17, weight="bold")
    svg.text(left, 45, f"Each panel: physical device VRAM vs seconds from spawn. Aligned y 0–{ymax:.0f} MiB across all panels. "
                       f"Stack = worker process + residual = used (matched samples only). KV alloc {kv_mib:.0f} MiB reserved.",
             size=10.5, fill=SUBTLE)
    svg.text(left, 62, "A = growth ref (unmatched, retains all D_r). B = clear + full survivor recompute. C = in-place seq_rm+shift, 0 replay.",
             size=10.5, fill=SUBTLE)
    draw_legend(svg, left, 82, [
        ("fill", "worker process VRAM (inferred PID)", PROCESS_FILL),
        ("fill", "non-process residual", RESID_FILL),
        ("line", "device used", USED_LINE),
        ("dash", "device total", TOTAL_LINE),
    ], size=9.5, gap=14)

    for ri, rep in enumerate((1, 2, 3)):
        for ci, arm in enumerate(("A", "B", "C")):
            ac = by_arm_rep[(arm, rep)]
            bc = bcs[ac.key]
            x0 = left + ci * (cw + gap_x)
            y0 = top + ri * (ch + gap_y)
            # panel frame
            svg.rect(x0, y0, cw, ch, "#141920", opacity=0.9)
            ax_l, ax_t = x0 + 44, y0 + 30
            ptw, pth = cw - 44 - 12, ch - 82

            series = ac.series
            xmax = max([float(s["x_s"]) for s in series] + [0.01])
            def X(t, ax_l=ax_l, ptw=ptw, xmax=xmax):
                return ax_l + max(0.0, min(1.0, t / xmax)) * ptw
            def Y(v, ax_t=ax_t, pth=pth, ymax=ymax):
                return ax_t + (1.0 - max(0.0, min(v, ymax)) / ymax) * pth

            role = {"A": "growth reference (unmatched)", "B": "clear + recompute", "C": "in-place rm+shift"}[arm]
            svg.text(x0 + 6, y0 + 13, f"Arm {arm} · rep {rep} · order {order_by_rep.get(rep, '')} (pos {ac.arm_data.get('order_pos')}) · {role}", size=10.5, weight="bold", fill=TEXT)
            # draw grid/ticks
            for v in (0.0, ymax / 2, ymax):
                svg.line(ax_l, Y(v), ax_l + ptw, Y(v), stroke=GRID, sw=0.8)
                if ci == 0:
                    svg.text(ax_l - 5, Y(v) + 3, f"{v:.0f}", size=8.5, fill=MUTED, anchor="end")
            svg.line(ax_l, ax_t, ax_l, ax_t + pth, stroke=AXIS, sw=0.8)
            svg.line(ax_l, ax_t + pth, ax_l + ptw, ax_t + pth, stroke=AXIS, sw=0.8)
            svg.line(ax_l, Y(ymax), ax_l + ptw, Y(ymax), stroke=TOTAL_LINE, sw=0.9, dash="5,3")
            # stack matches
            matched_idx = set(i for i, _, _ in bc["matched"])
            runs, cur = [], []
            for i in range(len(series)):
                if i in matched_idx:
                    cur.append(i)
                else:
                    if cur:
                        runs.append(cur); cur = []
            if cur:
                runs.append(cur)
            for run in runs:
                if len(run) < 2:
                    continue
                pts_proc = [(X(float(series[i]["x_s"])), Y(0.0)) for i in run] + \
                           [(X(float(series[i]["x_s"])), Y(float(series[i]["process_mib"]))) for i in run]
                svg.polygon(pts_proc, PROCESS_FILL, opacity=0.5)
                pts_up = [(X(float(series[i]["x_s"])), Y(float(series[i]["used_mib"]))) for i in run]
                pts_lo = [(X(float(series[i]["x_s"])), Y(float(series[i]["process_mib"]))) for i in reversed(run)]
                svg.polygon(pts_up + pts_lo, RESID_FILL, opacity=0.65)
            svg.polyline([(X(float(s["x_s"])), Y(float(s["used_mib"]))) for s in series], USED_LINE, sw=1.3)
            # x ticks 0 and xmax
            svg.text(ax_l, ax_t + pth + 13, "0", size=8.5, fill=MUTED, anchor="middle")
            svg.text(ax_l + ptw, ax_t + pth + 13, f"{xmax:.1f}s", size=8.5, fill=MUTED, anchor="end")
            # annotation lines
            ann = (f"peak {bc['info']['raw_used_max_mib']:.0f} MiB | min free {bc['info']['raw_free_min_mib']:.0f} MiB | "
                   f"load {ac.totals['load_seconds']:.2f}s | steady {ac.totals['total_post_ingestion_transition_QF_seconds']:.2f}s")
            svg.text(ax_l, y0 + ch - 8, ann, size=8.5, fill=SUBTLE)
    svg.text(left, H - 30,
             "Sampling blind spots: 100 ms NVML cadence (peaks are lower bounds); device includes other processes/driver; per-process host PID attribution lifecycle-inferred (namespace_exact=false);",
             size=9.3, fill=MUTED)
    svg.text(left, H - 14,
             "no synthetic weights/KV split; logical/hardware cell occupancy is shown in the separate capacity_vs_occupancy figure, not stacked here.",
             size=9.3, fill=MUTED)
    return svg.finish()


# ----------------------------------------------------------------------------- capacity vs occupancy figure
def render_capacity_occupancy(case, arms: list[ArmCase], bcs: dict, out_path: Path, n_ctx, kv_mib, kv_cells, kv_layers):
    W, H = 1260, 640
    left, right = 70, 26
    top = 112
    panel_h = 398
    gap = 30
    pw = (W - left - right - 2 * gap) / 3
    by_arm = {}
    for a in arms:
        if a.rep == 2:
            by_arm[a.arm] = a

    svg = SVG(W, H)
    svg.text(left, 26, f"Context capacity vs logical occupancy — {case} case (n_ctx={n_ctx}, KV allocation {kv_mib:.0f} MiB reserved)", size=17, weight="bold")
    svg.text(left, 45, f"Lines = logical positions +1 from backend seq_pos extrema (rep 2; all 3 reps identical logical extents, verified). Capacity = {kv_cells} cells. "
                       f"Logical, NOT hardware cell occupancy.", size=10.5, fill=SUBTLE)
    svg.text(left, 62, "A retains all D_r (growth reference, unmatched). B clears+replays survivors each round; C removes D_r and shifts survivors −2048 positions with 0 survivor decode. "
                       "Physical cell reuse unverified.", size=10.5, fill=SUBTLE)

    for ci, arm in enumerate(("A", "B", "C")):
        ac = by_arm[arm]
        bc = bcs[ac.key]
        steps = bc["steps"]
        x0 = left + ci * (pw + gap)
        ax_l = x0 + 52
        ax_t = top
        ptw = pw - 52 - 10
        pth = panel_h - 110
        rect_bottom = top - 22 + panel_h
        xmax = max([float(s["x_s"]) for s in ac.series] + [0.01])
        def X(t, ax_l=ax_l, ptw=ptw, xmax=xmax):
            return ax_l + max(0.0, min(1.0, t / xmax)) * ptw
        def Y(v, ax_t=ax_t, pth=pth, n_ctx=n_ctx):
            return ax_t + (1.0 - max(0.0, min(v, n_ctx)) / n_ctx) * pth

        role = {"A": "growth reference (unmatched)", "B": "clear + full survivor replay", "C": "in-place seq_rm + shift, 0 replay"}[arm]
        svg.rect(x0, top - 22, pw, panel_h, "#141920", opacity=0.9)
        svg.text(x0 + 8, top - 6, f"Arm {arm} — {role}", size=11.5, weight="bold", fill=TEXT)
        for frac in (0.0, 0.25, 0.5, 0.75, 1.0):
            v = frac * n_ctx
            svg.line(ax_l, Y(v), ax_l + ptw, Y(v), stroke=GRID, sw=0.9)
            svg.text(ax_l - 6, Y(v) + 3, f"{int(v)}", size=9, fill=MUTED, anchor="end")
        svg.line(ax_l, ax_t, ax_l, ax_t + pth, stroke=AXIS)
        svg.line(ax_l, ax_t + pth, ax_l + ptw, ax_t + pth, stroke=AXIS)
        svg.text(x0 + 12, ax_t + pth / 2, "logical tokens", size=9.5, fill=MUTED, anchor="middle",
                 transform=f"rotate(-90 {x0 + 12} {ax_t + pth / 2})")
        # capacity line
        svg.line(ax_l, Y(n_ctx), ax_l + ptw, Y(n_ctx), stroke=CAP_LINE, sw=1.4, dash="6,3")
        svg.text(ax_l + ptw - 4, ax_t + 14, f"capacity {n_ctx} cells", size=9.5, fill=CAP_LINE, anchor="end")
        # logical line
        pts = []
        for st in steps:
            pts.append((X(st["start_x"]), Y(st["before"])))
            pts.append((X(st["end_x"]), Y(st["after"])))
        svg.polyline(pts, OCC_LINE, sw=2.0)
        for st in steps:
            if st["round"] is not None:
                svg.circle(X(st["end_x"]), Y(st["after"]), 2.0, OCC_LINE)
        # annotate final/peak
        info = bc["info"]
        svg.text(ax_l + 6, ax_t + 34, f"final {info['final_logical_tokens']} ({info['final_occupancy_pct']:.1f}% capacity) | peak {info['peak_logical_tokens']}",
                 size=10, fill=OCC_LINE)
        # x ticks
        for tv in nice_ticks(xmax, 4):
            svg.line(X(tv), ax_t + pth, X(tv), ax_t + pth + 4, stroke=AXIS)
            svg.text(X(tv), ax_t + pth + 15, f"{tv:.1f}", size=8.5, fill=MUTED, anchor="middle")
        svg.text(ax_l + ptw / 2, ax_t + pth + 30, "seconds from worker spawn (rep 2)", size=9, fill=MUTED, anchor="middle")
        # footer per panel
        if arm == "A":
            foot = f"final {info['final_logical_tokens']} tokens = all D_r retained; monotonic growth"
            foot2 = f"peak {info['peak_logical_tokens']} / capacity {n_ctx} ({100.0 * info['peak_logical_tokens'] / n_ctx:.1f}%)"
        elif arm == "B":
            rec_list = [int(p["tokens_decoded"]) for p in ac.main_phases if p.get("phase") == "transition_recompute"]
            foot = f"recompute per round {', '.join(str(x) for x in rec_list)} = {sum(rec_list)} tokens; cleared + replayed"
            foot2 = "final survivor positions match C exactly (gate)"
        else:
            widths = []
            for p in ac.main_phases:
                if p.get("phase") == "transition_inplace":
                    rm = [o for o in (p.get("cache_ops") or []) if o.get("op") == "seq_rm"]
                    if rm:
                        widths.append(int(rm[0]["end"]) - int(rm[0]["start"]))
            foot = f"removed {', '.join(str(w) for w in widths)} = {sum(widths)} positions; recomputed 0 survivors"
            foot2 = "final survivor positions match B exactly (gate)"
        svg.text(x0 + 8, rect_bottom - 28, foot, size=9, fill=SUBTLE)
        svg.text(x0 + 8, rect_bottom - 13, foot2, size=9, fill=SUBTLE)

    svg.text(left, H - 52,
             "Backend-observable capacity: runtime startup log (cells, layers, F16, allocation). Unavailable: live/reusable cell counters, interior occupancy, token identity, K/V contents.",
             size=9.3, fill=MUTED)
    svg.text(left, H - 35,
             "Physical cell reuse unverified: seq_rm returns bool, seq_add has no return; append into reclaimed logical positions is logical continuation only.",
             size=9.3, fill=MUTED)
    if case == "16k":
        last_note = ("16k adds a frozen 8192-ID prefix ahead of P for all arms (prefix phase 8704 tokens); capacity and retained prefix vary together — "
                     "compare B/C within a case only.")
    else:
        last_note = ("8k case: prefix is 512 P tokens (no P8K prefix); 16k is a separate case with a frozen prefix and is never combined with 8k — "
                     "compare B/C within a case only.")
    svg.text(left, H - 18, last_note, size=9.3, fill=MUTED)
    return svg.finish()


# ----------------------------------------------------------------------------- dispersion helpers
def check_dispersion_block(vals, block, label):
    checks = {}
    vs = [float(x) for x in vals]
    checks[f"{label}_count_is_3"] = block.get("n") == 3 and len(vs) == 3
    checks[f"{label}_values_match"] = all(close(a, b, 1e-9) for a, b in zip(vs, [float(x) for x in block.get("values", [])])) if block.get("values") else False
    med = statistics.median(vs)
    sd = statistics.stdev(vs)
    checks[f"{label}_median_matches"] = close(med, block.get("median"), 1e-6)
    checks[f"{label}_sd_matches"] = close(sd, block.get("sample_sd"), 1e-6)
    checks[f"{label}_min_matches"] = close(min(vs), block.get("min"), 1e-6)
    checks[f"{label}_max_matches"] = close(max(vs), block.get("max"), 1e-6)
    return checks, med, sd, min(vs), max(vs)


# ----------------------------------------------------------------------------- timing figure
def render_timing(case, results, out_path: Path):
    W, H = 1260, 660
    left, top = 64, 124
    gap = 36
    pw = (W - left - 26 - 2 * gap) / 3
    ph = 380
    pairs = results["pairs"]
    disp = results["dispersion"]
    checks = {}

    # per-round values from raw pairs
    rounds = [1, 2, 3]
    per_round = {}
    for r in rounds:
        bvals = [float(p["rounds"][r - 1]["B_seconds"]) for p in pairs]
        cvals = [float(p["rounds"][r - 1]["C_seconds"]) for p in pairs]
        per_round[r] = (bvals, cvals)
        for tag, vals, key in (("B", bvals, "B_seconds"), ("C", cvals, "C_seconds")):
            chk, *_ = check_dispersion_block(vals, disp["per_round"][str(r)][key], f"round{r}_{tag}")
            checks.update(chk)

    def median(vals):
        return statistics.median(vals)
    def sd(vals):
        return statistics.stdev(vals)

    # totals
    tot_groups = [
        ("B post-ingest", [float(p["total_B_seconds"]) for p in pairs], B_COLOR, "B_total_seconds"),
        ("C post-ingest", [float(p["total_C_seconds"]) for p in pairs], C_COLOR, "C_total_seconds"),
        ("B incl ingest", [float(p["total_B_round_including_ingest_seconds"]) for p in pairs], B_COLOR, "B_total_round_including_ingest_seconds"),
        ("C incl ingest", [float(p["total_C_round_including_ingest_seconds"]) for p in pairs], C_COLOR, "C_total_round_including_ingest_seconds"),
    ]
    for _, vals, _, key in tot_groups:
        chk, *_ = check_dispersion_block(vals, disp["totals"][key], f"total_{key}")
        checks.update(chk)
    # ratio
    ratio_groups = [
        ("B/C post-ingest", [float(p["total_B_over_C_ratio"]) for p in pairs], "#80cbc4", "B_over_C_total_ratio"),
        ("B/C incl ingest", [float(p["total_B_over_C_including_ingest_ratio"]) for p in pairs], "#b39ddb", "B_over_C_including_ingest_ratio"),
    ]
    for _, vals, _, key in ratio_groups:
        chk, *_ = check_dispersion_block(vals, disp["totals"][key], f"ratio_{key}")
        checks.update(chk)
    # B recomputed tokens
    recomputed_vals = [float(p["B_total_tokens_recomputed"]) for p in pairs]
    chk, *_ = check_dispersion_block(recomputed_vals, disp["totals"]["B_tokens_recomputed_total"], "B_tokens_recomputed_total")
    checks.update(chk)

    svg = SVG(W, H)
    svg.text(left, 26, f"Continuation and recomputation timing with dispersion — {case} case (N=3 paired fresh-process reps; descriptive only)", size=16.5, weight="bold")
    svg.text(left, 45, "Primary: post-ingestion transition + Q/F decode wall time (B recomputes survivors; C removes+shifts, 0 survivor decode). "
                       "Incl. ingest adds common D_r/S_r ingestion.", size=10.5, fill=SUBTLE)
    svg.text(left, 62, "Dots = raw pairs; bar = median; whisker = ± sample SD (n−1). N=3 descriptive only; A unmatched growth ref (not shown). "
                       "Dispersion recomputed from raw pairs.", size=10.5, fill=SUBTLE)
    draw_legend(svg, left, 84, [("line", "arm B (recompute)", B_COLOR), ("line", "arm C (in-place)", C_COLOR),
                                 ("line", "median", USED_LINE)], size=9.5, gap=18)

    # ----- Panel 1 per-round
    x0 = left
    ax_l, ax_t = x0 + 52, top
    ptw, pth = pw - 62, ph
    all_vals = [v for r in rounds for vals in per_round[r] for v in vals]
    ymax = max(all_vals) * 1.18
    def X1(i, ax_l=ax_l, ptw=ptw):
        return ax_l + (i + 0.5) / 3 * ptw
    def Y1(v, ax_t=ax_t, pth=pth, ymax=ymax):
        return ax_t + (1 - v / ymax) * pth
    svg.rect(x0, top - 22, pw, ph + 90, "#141920", opacity=0.9)
    svg.text(x0 + 8, top - 6, "Per-round post-ingestion transition + Q/F time (s)", size=11.5, weight="bold")
    for v in nice_ticks(ymax, 5):
        svg.line(ax_l, Y1(v), ax_l + ptw, Y1(v), stroke=GRID, sw=0.9)
        svg.text(ax_l - 6, Y1(v) + 3, f"{v:.2f}", size=9, fill=MUTED, anchor="end")
    svg.line(ax_l, ax_t, ax_l, ax_t + pth, stroke=AXIS)
    svg.line(ax_l, ax_t + pth, ax_l + ptw, ax_t + pth, stroke=AXIS)
    for gi, r in enumerate(rounds):
        bv, cv = per_round[r]
        xg = X1(gi)
        svg.text(xg, ax_t + pth + 18, f"Round {r}", size=10.5, fill=TEXT, anchor="middle")
        for j, (vals, col, off) in enumerate(((bv, B_COLOR, -0.18), (cv, C_COLOR, 0.18))):
            xx = xg + off * ptw / 3
            for v in vals:
                svg.circle(xx + (vals.index(v) - 1) * 3.5, Y1(v), 3.2, col, stroke=BG, sw=0.5)
            med = statistics.median(vals); sdv = statistics.stdev(vals)
            svg.line(xx - 13, Y1(med), xx + 13, Y1(med), stroke=USED_LINE, sw=1.6)
            svg.line(xx, Y1(med - sdv), xx, Y1(med + sdv), stroke=USED_LINE, sw=1.0, opacity=0.8)
            svg.line(xx - 4, Y1(med - sdv), xx + 4, Y1(med - sdv), stroke=USED_LINE, sw=1.0, opacity=0.8)
            svg.line(xx - 4, Y1(med + sdv), xx + 4, Y1(med + sdv), stroke=USED_LINE, sw=1.0, opacity=0.8)
        bmed = statistics.median(bv); cmed = statistics.median(cv)
        svg.text(xg, ax_t + pth + 34, f"B {bmed:.3f} / C {cmed:.3f}", size=8.3, fill=SUBTLE, anchor="middle")
        svg.text(xg, ax_t + pth + 48, f"median ratio {bmed / cmed:.3f}", size=8.3, fill=SUBTLE, anchor="middle")

    # ----- Panel 2 totals
    x0 = left + pw + gap
    ax_l, ax_t = x0 + 52, top
    ptw, pth = pw - 62, ph
    ymax2 = max([v for _, vals, _, _ in tot_groups for v in vals]) * 1.15
    def X2(i, ax_l=ax_l, ptw=ptw):
        return ax_l + (i + 0.5) / len(tot_groups) * ptw
    def Y2(v, ax_t=ax_t, pth=pth, ymax2=ymax2):
        return ax_t + (1 - v / ymax2) * pth
    svg.rect(x0, top - 22, pw, ph + 90, "#141920", opacity=0.9)
    svg.text(x0 + 8, top - 6, "Pair totals (s): post-ingestion vs incl. ingest", size=11.5, weight="bold")
    for v in nice_ticks(ymax2, 5):
        svg.line(ax_l, Y2(v), ax_l + ptw, Y2(v), stroke=GRID, sw=0.9)
        svg.text(ax_l - 6, Y2(v) + 3, f"{v:.1f}", size=9, fill=MUTED, anchor="end")
    svg.line(ax_l, ax_t, ax_l, ax_t + pth, stroke=AXIS)
    svg.line(ax_l, ax_t + pth, ax_l + ptw, ax_t + pth, stroke=AXIS)
    for gi, (name, vals, col, key) in enumerate(tot_groups):
        xx = X2(gi)
        for v in vals:
            svg.circle(xx + (vals.index(v) - 1) * 4.5, Y2(v), 3.2, col, stroke=BG, sw=0.5)
        med = statistics.median(vals); sdv = statistics.stdev(vals)
        svg.line(xx - 18, Y2(med), xx + 18, Y2(med), stroke=USED_LINE, sw=1.6)
        svg.line(xx, Y2(med - sdv), xx, Y2(med + sdv), stroke=USED_LINE, sw=1.0, opacity=0.8)
        svg.line(xx - 5, Y2(med - sdv), xx + 5, Y2(med - sdv), stroke=USED_LINE, sw=1.0, opacity=0.8)
        svg.line(xx - 5, Y2(med + sdv), xx + 5, Y2(med + sdv), stroke=USED_LINE, sw=1.0, opacity=0.8)
        # rotate labels into two lines
        parts = name.split(" ")
        svg.text(xx, ax_t + pth + 18, " ".join(parts[:2]), size=9, fill=TEXT, anchor="middle")
        svg.text(xx, ax_t + pth + 31, " ".join(parts[2:]) if len(parts) > 2 else "", size=9, fill=TEXT, anchor="middle")
        svg.text(xx, ax_t + pth + 46, f"med {med:.2f}±{sdv:.2f}", size=8.5, fill=SUBTLE, anchor="middle")

    # ----- Panel 3 ratio
    x0 = left + 2 * (pw + gap)
    ax_l, ax_t = x0 + 52, top
    ptw, pth = pw - 62, ph
    ymax3 = max([v for _, vals, _, _ in ratio_groups for v in vals]) * 1.18
    def X3(i, ax_l=ax_l, ptw=ptw):
        return ax_l + (i + 0.5) / len(ratio_groups) * ptw
    def Y3(v, ax_t=ax_t, pth=pth, ymax3=ymax3):
        return ax_t + (1 - v / ymax3) * pth
    svg.rect(x0, top - 22, pw, ph + 90, "#141920", opacity=0.9)
    svg.text(x0 + 8, top - 6, "B/C total time ratio per pair", size=11.5, weight="bold")
    for v in nice_ticks(ymax3, 5):
        svg.line(ax_l, Y3(v), ax_l + ptw, Y3(v), stroke=GRID, sw=0.9)
        svg.text(ax_l - 6, Y3(v) + 3, f"{v:.1f}", size=9, fill=MUTED, anchor="end")
    svg.line(ax_l, ax_t, ax_l, ax_t + pth, stroke=AXIS)
    svg.line(ax_l, ax_t + pth, ax_l + ptw, ax_t + pth, stroke=AXIS)
    for gi, (name, vals, col, key) in enumerate(ratio_groups):
        xx = X3(gi)
        for v in vals:
            svg.circle(xx + (vals.index(v) - 1) * 8, Y3(v), 4.0, col, stroke=BG, sw=0.5)
        med = statistics.median(vals); sdv = statistics.stdev(vals)
        svg.line(xx - 20, Y3(med), xx + 20, Y3(med), stroke=USED_LINE, sw=1.6)
        svg.line(xx, Y3(med - sdv), xx, Y3(med + sdv), stroke=USED_LINE, sw=1.0, opacity=0.8)
        svg.line(xx - 6, Y3(med - sdv), xx + 6, Y3(med - sdv), stroke=USED_LINE, sw=1.0, opacity=0.8)
        svg.line(xx - 6, Y3(med + sdv), xx + 6, Y3(med + sdv), stroke=USED_LINE, sw=1.0, opacity=0.8)
        svg.text(xx, ax_t + pth + 18, name, size=9.5, fill=TEXT, anchor="middle")
        svg.text(xx, ax_t + pth + 34, f"median {med:.3f} ± {sdv:.3f}", size=8.7, fill=SUBTLE, anchor="middle")

    svg.text(left, H - 36,
             f"B recomputed tokens per rep (total over 3 rounds): median {statistics.median(recomputed_vals):.0f} (all three = {recomputed_vals[0]:.0f}); C recomputed 0. "
             "Diagnostic replay/generation overhead is excluded from primary timings and shown separately.",
             size=9.5, fill=MUTED)
    svg.text(left, H - 18,
             f"Raw pair values are printed in measure-{case}-report.md and stored in measure-{case}-results.json.gz. No synthetic split and no cross-case combination.",
             size=9.5, fill=MUTED)
    checks_all = {"ok": all(bool(v) for v in checks.values()), "checks": checks}
    return svg.finish(), checks_all, {"per_round": {str(r): per_round[r] for r in rounds}, "totals": {name: vals for name, vals, _, _ in tot_groups}, "ratios": {name: vals for name, vals, _, _ in ratio_groups}}


# ----------------------------------------------------------------------------- load vs steady figure
def render_load_steady(case, results, arms_by_key, out_path: Path):
    W, H = 1260, 600
    left, top = 64, 100
    gap = 34
    pw = (W - left - 26 - 2 * gap) / 3
    ph = 380
    checks = {}
    arms = ("A", "B", "C")
    colors = {"A": A_COLOR, "B": B_COLOR, "C": C_COLOR}

    # gather per arm values from results['arms']
    def vals(arm_letter, metric_key):
        out = []
        for rep in (1, 2, 3):
            key = f"arm-{case}-r{rep}-{arm_letter.lower()}"
            out.append(float(results["arms"][key]["totals"][metric_key]))
        return out

    load = {a: vals(a, "load_seconds") for a in arms}
    steady = {a: vals(a, "total_post_ingestion_transition_QF_seconds") for a in arms}
    diag_phase = {a: vals(a, "diagnostics_phase_seconds") for a in arms}
    warmup = {a: vals(a, "warmup_seconds") for a in arms}
    unload = {a: vals(a, "unload_seconds") for a in arms}
    mhash = {a: vals(a, "model_hash_seconds") for a in arms}

    # verify stored dispersion blocks exist and match where present
    cold = results["cold_load_and_setup_dispersion"]
    for a in arms:
        for label, vv, block_key in (("load_seconds", load[a], "load_seconds"),
                                       ("warmup_seconds", warmup[a], "warmup_seconds"),
                                       ("unload_seconds", unload[a], "unload_seconds"),
                                       ("diagnostics_phase_seconds", diag_phase[a], "diagnostics_phase_seconds")):
            if block_key in cold.get(a, {}):
                chk, *_ = check_dispersion_block(vv, cold[a][block_key], f"cold_{a}_{label}")
                checks.update(chk)
    tp = results["throughput_and_latency_dispersion"]
    # steady-state timed values are not in throughput; verify from dispersion per-round sum? check against arms totals sum of rounds
    for a in arms:
        for rep in (1, 2, 3):
            key = f"arm-{case}-r{rep}-{a.lower()}"
            arm = results["arms"][key]
            s_rounds = sum(float(r["seconds"]) for r in arm["rounds"])
            okay = abs(s_rounds - steady[a][rep - 1]) <= 1e-4
            checks[f"steady_{a}_r{rep}_sums_rounds"] = okay

    svg = SVG(W, H)
    svg.text(left, 26, f"Load vs steady-state behavior and one-time overhead — {case} case", size=16.5, weight="bold")
    svg.text(left, 45, "Every arm is a fresh model process: cold load (Llama construction: GGUF load, offload, KV allocation) is one-time and excluded from steady-state timed phases. "
                       "A = growth reference (unmatched); B/C matched by repetition.", size=10.5, fill=SUBTLE)
    svg.text(left, 62, "Per-arm values across 3 fresh-process repetitions; horizontal bar = median; dots = raw reps. Diagnostics replay/generation is excluded from primary timings. "
                       "Model SHA-256 is re-verified before each arm load (parent step).", size=10.5, fill=SUBTLE)

    def draw_group_panel(x0, title, groups, ymax, ylabel, logy=False, annotate=None):
        ax_l, ax_t = x0 + 62, top
        ptw, pth = pw - 72, ph
        svg.rect(x0, top - 20, pw, ph + 70, "#141920", opacity=0.9)
        svg.text(x0 + 8, top - 6, title, size=11.5, weight="bold")
        if logy:
            import math as _m
            ymin = max(1e-3, min(v for _, vals, _ in groups for v in vals) * 0.5)
            ymax_l = max(v for _, vals, _ in groups for v in vals) * 2.0
            def Y(v):
                vv = max(v, ymin)
                return ax_t + (1 - (_m.log10(vv) - _m.log10(ymin)) / (_m.log10(ymax_l) - _m.log10(ymin))) * pth
            ticks = [t for t in (0.01, 0.1, 1.0, 10.0, 100.0) if ymin <= t <= ymax_l]
        else:
            def Y(v):
                return ax_t + (1 - v / ymax) * pth
            ticks = nice_ticks(ymax, 5)
        for tv in ticks:
            svg.line(ax_l, Y(tv), ax_l + ptw, Y(tv), stroke=GRID, sw=0.9)
            svg.text(ax_l - 6, Y(tv) + 3, (f"{tv:g}" if logy else f"{tv:.2f}"), size=9, fill=MUTED, anchor="end")
        svg.line(ax_l, ax_t, ax_l, ax_t + pth, stroke=AXIS)
        svg.line(ax_l, ax_t + pth, ax_l + ptw, ax_t + pth, stroke=AXIS)
        svg.text(x0 + 14, ax_t + pth / 2, ylabel, size=9.5, fill=MUTED, anchor="middle",
                 transform=f"rotate(-90 {x0 + 14} {ax_t + pth / 2})")
        n = len(groups)
        for gi, (label, vals_, col) in enumerate(groups):
            xx = ax_l + (gi + 0.5) / n * ptw
            for k, v in enumerate(vals_):
                svg.circle(xx + (k - 1) * 8, Y(v), 3.4, col, stroke=BG, sw=0.5)
            med = statistics.median(vals_)
            svg.line(xx - 20, Y(med), xx + 20, Y(med), stroke=USED_LINE, sw=1.6)
            # label medians below axis
            svg.text(xx, ax_t + pth + 17, label, size=10, fill=TEXT, anchor="middle")
            if annotate:
                ann = annotate(label, vals_, med)
                if ann:
                    svg.text(xx, ax_t + pth + 31, ann, size=8.5, fill=SUBTLE, anchor="middle")
            if logy:
                # mark max outlier value
                mx = max(vals_)
                if mx > 10:
                    svg.text(xx + 6, Y(mx) - 4, f"{mx:.2f}", size=8, fill=NOTE_WARN)
        return Y

    # Panel A: load
    load_groups = [("A", load["A"], A_COLOR), ("B", load["B"], B_COLOR), ("C", load["C"], C_COLOR)]
    ymax_load = max(v for _, vals_, _ in load_groups for v in vals_) * 1.2
    def ann_load(label, vals_, med):
        extra = []
        if max(vals_) > 10:
            extra.append(f"cold outlier {max(vals_):.2f}s")
        return f"med {med:.2f}s" + ((" · " + "; ".join(extra)) if extra else "")
    draw_group_panel(left, "One-time cold load per fresh process (s)", load_groups, ymax_load, "seconds", annotate=ann_load)
    # annotate baseline/peak device VRAM for context on right? separate figure handles

    # Panel B: steady-state timed
    x0 = left + pw + gap
    steady_groups = [("A", steady["A"], A_COLOR), ("B", steady["B"], B_COLOR), ("C", steady["C"], C_COLOR)]
    ymax_steady = max(v for _, vals_, _ in steady_groups for v in vals_) * 1.18
    def ann_steady(label, vals_, med):
        return f"med {med:.3f}s ± {statistics.stdev(vals_):.3f}"
    draw_group_panel(x0, "Steady-state timed transition + Q/F (s), 3 reps", steady_groups, ymax_steady, "seconds", annotate=ann_steady)

    # Panel C: ancillary overheads log scale
    x0 = left + 2 * (pw + gap)
    groups_c = []
    for label, dct, col in (("model hash", mhash, "#90a4ae"), ("warmup", warmup, "#ab47bc"),
                            ("diag phase", diag_phase, "#26a69a"), ("unload", unload, "#8d6e63")):
        vals_all = [v for a in arms for v in dct[a]]
        groups_c.append((label, vals_all, col))
    def ann_aux(label, vals_, med):
        return f"median {med:.3g}s"
    draw_group_panel(x0, "Ancillary one-time / excluded phases (s, log scale)", groups_c, None, "seconds (log)",
                     logy=True, annotate=ann_aux)

    svg.text(left, H - 36,
             f"Cold-load outlier: arm A rep 1 is {load['A'][0]:.2f} s vs {statistics.median(load['A'][1:]):.2f} s for A reps 2–3; steady-state timed phases are unaffected. "
             "Raw values and dispersion are retained separately; cause not inferred.",
             size=9.4, fill=MUTED)
    svg.text(left, H - 18,
             "Precision: N=3 sample SD (n−1), descriptive only. Model hash is a per-arm parent verification step; diagnostics exclude primary timings; unload is process teardown. "
             "No GPU budget implied.",
             size=9.4, fill=MUTED)
    checks["ok"] = all(bool(v) for v in checks.values())
    data = {"load": load, "steady": steady, "diag_phase": diag_phase, "warmup": warmup, "unload": unload,
            "model_hash": mhash}
    return svg.finish(), {"ok": checks.pop("ok"), "checks": checks}, data


# ----------------------------------------------------------------------------- VRAM summary figure
def render_vram_summary(case, arms: list[ArmCase], bcs: dict, out_path: Path):
    W, H = 1260, 600
    left, top = 64, 100
    gap = 40
    pw = (W - left - 26 - 2 * gap) / 3
    # actually 2 panels dividing full width
    pw = (W - left - 26 - gap) / 2
    ph = 380
    colors = {"A": A_COLOR, "B": B_COLOR, "C": C_COLOR}
    checks = {}
    by_arm = {a: [] for a in ("A", "B", "C")}
    for ac in arms:
        by_arm[ac.arm].append(ac)
    for a in by_arm:
        by_arm[a].sort(key=lambda x: x.rep)

    used_base = {}
    used_peak = {}
    free_base = {}
    free_min = {}
    for a in ("A", "B", "C"):
        for ac in by_arm[a]:
            bc = bcs[ac.key]
            used_base.setdefault(a, []).append(round(bc["info"]["raw_used_min_mib"], 3))
            used_peak.setdefault(a, []).append(round(bc["info"]["raw_used_max_mib"], 3))
            free_base.setdefault(a, []).append(round(bc["info"]["baseline_free_mib"], 3))
            free_min.setdefault(a, []).append(round(bc["info"]["raw_free_min_mib"], 3))
            # cross-check against results arm vram
            arm = ac.arm_data
            checks[f"{ac.key}_peak_matches_results"] = close(bc["info"]["raw_used_max_mib"], arm["vram"]["worker_window"]["max_used_mib"], 0.003)
            checks[f"{ac.key}_minfree_matches_results"] = close(bc["info"]["raw_free_min_mib"], arm["vram"]["worker_window"]["min_free_mib"], 0.003)
            checks[f"{ac.key}_baseline_floor_ok"] = arm["headroom"]["baseline_ok"] is True and float(arm["headroom"]["baseline_free_mib"]) >= 20480
            checks[f"{ac.key}_peak_floor_ok"] = arm["headroom"]["worker_window_headroom_ok"] is True and float(arm["headroom"]["worker_window_min_free_mib"]) >= 2048

    svg = SVG(W, H)
    svg.text(left, 26, f"Physical device VRAM — baseline and peak, {case} case (NVML, 100 ms target; peaks are lower bounds)", size=16.5, weight="bold")
    svg.text(left, 45, "Device used/free are direct NVML measurements; device includes driver and other processes. Left: device used (baseline vs peak). "
                       "Right: device free (baseline vs minimum). Dots = 3 reps; bar = median.", size=10.5, fill=SUBTLE)
    svg.text(left, 62, "Required floors: baseline free ≥ 20,480 MiB and observed free ≥ 2,048 MiB at peak. No synthetic weights/KV split; KV allocation reserved, not expected to fall with deletion.",
             size=10.5, fill=SUBTLE)

    def panel(x0, title, groups, ymax, series_names, colors_series, extra_line=None, annot=None, extra_align="right"):
        ax_l, ax_t = x0 + 64, top
        ptw, pth = pw - 74, ph
        svg.rect(x0, top - 20, pw, ph + 70, "#141920", opacity=0.9)
        svg.text(x0 + 8, top - 6, title, size=11.5, weight="bold")
        def Y(v):
            return ax_t + (1 - v / ymax) * pth
        for tv in nice_ticks(ymax, 5):
            svg.line(ax_l, Y(tv), ax_l + ptw, Y(tv), stroke=GRID, sw=0.9)
            svg.text(ax_l - 6, Y(tv) + 3, f"{tv:.0f}", size=9, fill=MUTED, anchor="end")
        svg.line(ax_l, ax_t, ax_l, ax_t + pth, stroke=AXIS)
        svg.line(ax_l, ax_t + pth, ax_l + ptw, ax_t + pth, stroke=AXIS)
        svg.text(x0 + 14, ax_t + pth / 2, "MiB", size=9.5, fill=MUTED, anchor="middle",
                 transform=f"rotate(-90 {x0 + 14} {ax_t + pth / 2})")
        if extra_line:
            val, label = extra_line
            svg.line(ax_l, Y(val), ax_l + ptw, Y(val), stroke=CAP_LINE, sw=1.2, dash="6,3")
            if extra_align == "right":
                svg.text(ax_l + ptw - 4, Y(val) - 5, label, size=9, fill=CAP_LINE, anchor="end")
            else:
                svg.text(ax_l + 8, Y(val) + 14, label, size=9, fill=CAP_LINE, anchor="start")
        # groups: each arm has series_names pairs (e.g. baseline, peak)
        n = len(groups)
        offsets = {name: (-22 if i == 0 else 22) for i, name in enumerate(series_names)}
        for gi, arm in enumerate(groups):
            xx = ax_l + (gi + 0.5) / n * ptw
            for si, name in enumerate(series_names):
                vals_ = groups[arm][name]
                col = colors_series[si]
                xpos = xx + offsets[name]
                for k, v in enumerate(vals_):
                    svg.circle(xpos + (k - 1) * 7, Y(v), 3.4, col, stroke=BG, sw=0.5)
                med = statistics.median(vals_)
                svg.line(xpos - 14, Y(med), xpos + 14, Y(med), stroke=USED_LINE, sw=1.5)
            svg.text(xx, ax_t + pth + 18, f"Arm {arm}", size=10.5, fill=TEXT, anchor="middle")
            if annot:
                svg.text(xx, ax_t + pth + 34, annot(arm), size=8.7, fill=SUBTLE, anchor="middle")
        # small legend
        lx = ax_l + 10
        for si, name in enumerate(series_names):
            svg.circle(lx + si * 120, ax_t - 26 + 0, 3.5, colors_series[si])
            svg.text(lx + 8 + si * 120, ax_t - 22, name, size=9, fill=TEXT)

    used_groups = {a: {"baseline used": used_base[a], "window peak used": used_peak[a]} for a in ("A", "B", "C")}
    panel(left, "Device used (MiB): baseline (min sampled) vs window peak", used_groups, 24576.0,
          ["baseline used", "window peak used"], ["#78909c", "#ef5350"],
          extra_line=(24576.0, "device total 24,576 MiB"),
          annot=lambda a: f"peak med {statistics.median(used_peak[a]):.0f} MiB")
    free_groups = {a: {"baseline free": free_base[a], "window min free": free_min[a]} for a in ("A", "B", "C")}
    panel(left + pw + gap, "Device free (MiB): baseline vs window minimum", free_groups, 24576.0,
          ["baseline free", "window min free"], ["#66bb6a", "#ffa726"],
          extra_line=(2048.0, "required free ≥ 2,048 MiB"), extra_align="left",
          annot=lambda a: f"min free med {statistics.median(free_min[a]):.0f} MiB")

    svg.text(left, H - 36,
             "Sampling: 100 ms target cadence; peaks shorter than the interval are lower bounds; actual intervals recorded per arm (median ~100 ms). "
             "Per-process attribution is lifecycle-inferred (namespace_exact=false; not used in this device-total panel).",
             size=9.4, fill=MUTED)
    svg.text(left, H - 18,
             "Window peak used = maximum sampled device used across the worker window (includes load, steady state, diagnostics); steady-state maxima are separately tabulated in the report.",
             size=9.4, fill=MUTED)
    checks["ok"] = all(bool(v) for v in checks.values())
    data = {"used_baseline_mib": used_base, "used_peak_mib": used_peak,
            "free_baseline_mib": free_base, "free_min_mib": free_min}
    return svg.finish(), {"ok": checks.pop("ok"), "checks": checks}, data


# ----------------------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser()
    here = Path(__file__).resolve().parent
    ap.add_argument("--results-dir", type=Path, default=here / "results")
    ap.add_argument("--out-dir", type=Path, default=here / "results" / "graphs")
    a = ap.parse_args(argv)
    results_dir = a.results_dir.resolve()
    out_dir = a.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    inputs = {}
    def register_input(p: Path):
        rel = str(p.resolve().relative_to(results_dir.resolve())) if str(p.resolve()).startswith(str(results_dir.resolve())) else str(p)
        inputs[rel] = sha256_file(p)
        return rel

    # register core inputs
    core_files = [
        "measure-8k-results.json.gz", "measure-16k-results.json.gz",
        "measure-8k-gate.json", "measure-16k-gate.json",
        "measure-8k-report.md", "measure-16k-report.md",
        "MEASUREMENT_REPORT.md", "PILOT_REPORT.md",
        "pilot_gate.json", "analysis.json", "vram_reconciliation.json",
        "measure-plan.json", "measure-build-provenance.json",
        "raw-egress-8k-build7417648.json", "raw-egress-16k-build7417686.json",
        "measure-8k-provenance.json", "measure-16k-provenance.json",
        "time_estimate.json", "build-provenance.json",
        "../PROTOCOL.md", "../fixture/fixture_8k.json", "../fixture/fixture_16k.json",
        "../fixture/manifest_8k.json", "../fixture/manifest_16k.json",
    ]
    for cf in core_files:
        p = (results_dir / cf).resolve()
        if p.exists():
            register_input(p)
    inputs["../report_graphs.py"] = sha256_file(Path(__file__).resolve())

    cases_results = {}
    for case in ("8k", "16k"):
        res_path = results_dir / f"measure-{case}-results.json.gz"
        results = read_json_gz(res_path)
        gate = read_json(results_dir / f"measure-{case}-gate.json")
        results["case_gate_pass"] = bool(gate.get("pass")) and all(
            bool(it.get("ok", True)) for it in gate.get("items", {}).values()
        ) if isinstance(gate.get("items"), dict) else bool(gate.get("pass"))
        cases_results[case] = results

    figures = []
    recon_checks = {}
    all_data = {}

    for case in ("8k", "16k"):
        results = cases_results[case]
        fixtures = read_json((results_dir.parent / "fixture" / f"manifest_{case}.json").resolve())
        checks_settings, startup, effective = settings_checks(results, case)
        case_dir = out_dir / case
        case_dir.mkdir(parents=True, exist_ok=True)

        # Build arm objects for all 9 arms
        arms = []
        for rep in (1, 2, 3):
            for arm in ("A", "B", "C"):
                ac = ArmCase(case, arm, rep, results, fixtures, startup, effective)
                ac.load_data(results_dir)
                arms.append(ac)

        # arm-level checks + detailed timelines
        bcs = {}
        for ac in arms:
            bc = build_arm_checks(ac, results_dir, fixtures, startup, effective, results)
            bcs[ac.key] = bc
            register_input(ac.data_path)
            register_input(ac.rec_path)
            # timeline
            svg_txt = render_timeline(ac, bc, case_dir / f"{ac.key}_timeline.svg")
            svg_path = case_dir / f"{ac.key}_timeline.svg"
            svg_sha = write_text(svg_path, svg_txt)
            meta = {
                "figure": str(svg_path.relative_to(out_dir)),
                "svg_sha256": svg_sha,
                "case": case, "arm": ac.arm, "rep": ac.rep, "arm_key": ac.key,
                "source_data": str(ac.data_path.relative_to(results_dir)),
                "source_data_sha256": inputs.get(str(ac.data_path.relative_to(results_dir)), sha256_file(ac.data_path)),
                "source_reconciliation": str(ac.rec_path.relative_to(results_dir)),
                "checks": bc["checks"], "negative_checks": bc["negative_checks"],
                "ok": bc["ok"], "info": bc["info"],
            }
            write_text(case_dir / f"{ac.key}_timeline.meta.json",
                       json.dumps(meta, indent=2, sort_keys=True) + "\n")
            figures.append({"figure": f"{case}/{ac.key}_timeline.svg", "kind": "per_arm_run_timeline",
                            "svg_sha256": svg_sha, "ok": bc["ok"], "checks": bc["checks"],
                            "negative_checks": bc["negative_checks"], "info": bc["info"]})
            for k, v in bc["checks"].items():
                recon_checks[f"{ac.key}:{k}"] = bool(v)
            for k, v in bc["negative_checks"].items():
                if v:
                    recon_checks[f"{ac.key}:negative_{k}_unexpected"] = False

        # case-level checks: determinism across reps, B/C boundaries equal, fixture bounds
        by_arm_rep = {(x.arm, x.rep): x for x in arms}
        case_checks = {}
        for arm in ("A", "B", "C"):
            ext_lists = []
            for rep in (1, 2, 3):
                bc = bcs[by_arm_rep[(arm, rep)].key]
                ext_lists.append([(s["phase"], s["round"], s["before"], s["after"]) for s in bc["steps"]])
            case_checks[f"{case}_{arm}_logical_paths_identical_across_reps"] = ext_lists[0] == ext_lists[1] == ext_lists[2]
        for rep in (1, 2, 3):
            b = by_arm_rep[("B", rep)].arm_data
            c = by_arm_rep[("C", rep)].arm_data
            b_post = [tuple(r["post_round_extrema"]) for r in b["rounds"]]
            c_post = [tuple(r["post_round_extrema"]) for r in c["rounds"]]
            case_checks[f"{case}_r{rep}_B_C_post_round_extrema_equal"] = b_post == c_post
            case_checks[f"{case}_r{rep}_B_C_final_extrema_equal"] = tuple(b["totals"]["final_extrema"]) == tuple(c["totals"]["final_extrema"])
            # B recompute total sum equals totals
            b_round_rec = sum(int(r.get("transition_tokens_recomputed", 0)) for r in b["rounds"])
            case_checks[f"{case}_r{rep}_B_round_recompute_sums_total"] = b_round_rec == int(b["totals"]["total_tokens_recomputed"])
            c_round_rec = sum(int(r.get("transition_tokens_recomputed", 0)) for r in c["rounds"])
            case_checks[f"{case}_r{rep}_C_zero_round_recompute"] = c_round_rec == 0 and int(c["totals"]["total_tokens_recomputed"]) == 0
            case_checks[f"{case}_r{rep}_A_growth_gt_B_C_final"] = int(by_arm_rep[("A", rep)].arm_data["totals"]["total_logical_tokens"]) > int(b["totals"]["total_logical_tokens"])
        # arm order balanced
        order = results.get("arm_order_per_repetition")
        case_checks[f"{case}_balanced_arm_order"] = order == [["A", "B", "C"], ["B", "C", "A"], ["C", "A", "B"]] or order == [["A","B","C"],["B","C","A"],["C","A","B"]]

        # overview
        ov_svg = render_overview(case, arms, bcs, results, out_dir / f"overview_{case}.svg", int(results["n_ctx"]), float(startup["kv_size"]["total_mib"]))
        ov_path = out_dir / f"overview_{case}.svg"
        ov_sha = write_text(ov_path, ov_svg)
        ov_checks = dict(case_checks)
        ov_checks[f"{case}_all_9_arm_runs_present"] = len(arms) == 9 and all(bcs[x.key]["ok"] for x in arms)
        # ensure stack matched/unmatched stats consistent
        ov_checks[f"{case}_all_timeline_sources_ok"] = all(bcs[x.key]["ok"] for x in arms)
        ov_meta = {"figure": f"overview_{case}.svg", "svg_sha256": ov_sha, "checks": ov_checks, "ok": all(bool(v) for v in ov_checks.values())}
        write_text(out_dir / f"overview_{case}.meta.json", json.dumps(ov_meta, indent=2, sort_keys=True) + "\n")
        figures.append({"figure": f"overview_{case}.svg", "kind": "case_overview_small_multiples", "svg_sha256": ov_sha,
                        "ok": ov_meta["ok"], "checks": ov_checks})
        for k, v in ov_checks.items():
            recon_checks[f"overview_{case}:{k}"] = bool(v)

        # capacity occupancy
        co_svg = render_capacity_occupancy(case, arms, bcs, out_dir / f"capacity_occupancy_{case}.svg",
                                           int(results["n_ctx"]), float(startup["kv_size"]["total_mib"]),
                                           int(startup["kv_size"]["cells"]), int(startup["kv_size"]["layers"]))
        co_path = out_dir / f"capacity_occupancy_{case}.svg"
        co_sha = write_text(co_path, co_svg)
        co_checks = {k: v for k, v in case_checks.items() if "logical_paths" in k}
        co_checks[f"{case}_capacity_from_startup_log"] = int(startup["kv_size"]["cells"]) == int(results["n_ctx"])
        co_checks[f"{case}_all_arms_under_capacity"] = all(bcs[x.key]["checks"]["logical_within_capacity"] for x in arms)
        co_checks[f"{case}_all_arm_checks_ok"] = all(bcs[x.key]["ok"] for x in arms)
        co_meta = {"figure": f"capacity_occupancy_{case}.svg", "svg_sha256": co_sha, "checks": co_checks,
                   "ok": all(bool(v) for v in co_checks.values())}
        write_text(out_dir / f"capacity_occupancy_{case}.meta.json", json.dumps(co_meta, indent=2, sort_keys=True) + "\n")
        figures.append({"figure": f"capacity_occupancy_{case}.svg", "kind": "capacity_vs_logical_occupancy",
                        "svg_sha256": co_sha, "ok": co_meta["ok"], "checks": co_checks})
        for k, v in co_checks.items():
            recon_checks[f"capacity_{case}:{k}"] = bool(v)

        # timing
        tm_svg, tm_checks, tm_data = render_timing(case, results, out_dir / f"timing_{case}.svg")
        tm_path = out_dir / f"timing_{case}.svg"
        tm_sha = write_text(tm_path, tm_svg)
        tm_meta = {"figure": f"timing_{case}.svg", "svg_sha256": tm_sha, "checks": tm_checks["checks"],
                   "ok": tm_checks["ok"], "raw_values": tm_data}
        write_text(out_dir / f"timing_{case}.meta.json", json.dumps(tm_meta, indent=2, sort_keys=True) + "\n")
        figures.append({"figure": f"timing_{case}.svg", "kind": "timing_with_dispersion", "svg_sha256": tm_sha,
                        "ok": tm_checks["ok"], "checks": tm_checks["checks"]})
        for k, v in tm_checks["checks"].items():
            recon_checks[f"timing_{case}:{k}"] = bool(v)
        all_data[f"timing_{case}"] = tm_data

        # load vs steady
        ls_svg, ls_checks, ls_data = render_load_steady(case, results, {x.key: x for x in arms}, out_dir / f"load_vs_steady_{case}.svg")
        ls_path = out_dir / f"load_vs_steady_{case}.svg"
        ls_sha = write_text(ls_path, ls_svg)
        ls_meta = {"figure": f"load_vs_steady_{case}.svg", "svg_sha256": ls_sha, "checks": ls_checks["checks"],
                   "ok": ls_checks["ok"], "raw_values": ls_data}
        write_text(out_dir / f"load_vs_steady_{case}.meta.json", json.dumps(ls_meta, indent=2, sort_keys=True) + "\n")
        figures.append({"figure": f"load_vs_steady_{case}.svg", "kind": "load_vs_steady_state", "svg_sha256": ls_sha,
                        "ok": ls_checks["ok"], "checks": ls_checks["checks"]})
        for k, v in ls_checks["checks"].items():
            recon_checks[f"load_steady_{case}:{k}"] = bool(v)
        all_data[f"load_vs_steady_{case}"] = ls_data

        # vram summary
        vs_svg, vs_checks, vs_data = render_vram_summary(case, arms, bcs, out_dir / f"vram_summary_{case}.svg")
        vs_path = out_dir / f"vram_summary_{case}.svg"
        vs_sha = write_text(vs_path, vs_svg)
        vs_meta = {"figure": f"vram_summary_{case}.svg", "svg_sha256": vs_sha, "checks": vs_checks["checks"],
                   "ok": vs_checks["ok"], "raw_values": vs_data}
        write_text(out_dir / f"vram_summary_{case}.meta.json", json.dumps(vs_meta, indent=2, sort_keys=True) + "\n")
        figures.append({"figure": f"vram_summary_{case}.svg", "kind": "vram_baseline_peak", "svg_sha256": vs_sha,
                        "ok": vs_checks["ok"], "checks": vs_checks["checks"]})
        for k, v in vs_checks["checks"].items():
            recon_checks[f"vram_summary_{case}:{k}"] = bool(v)
        all_data[f"vram_summary_{case}"] = vs_data

        for k, v in checks_settings.items():
            recon_checks[f"settings_{case}:{k}"] = bool(v)

    # pilot validation checks (validated gate, not repeated measurement)
    pilot_recon = read_json(results_dir / "vram_reconciliation.json")
    pilot_checks = {
        "pilot_all_plots_reconciled": bool(pilot_recon.get("all_plots_ok")),
        "pilot_plot_count_ge_8": len(pilot_recon.get("plots", [])) >= 8,
        "pilot_plots_checks_true": all(all(bool(v) for v in p.get("checks", {}).values()) for p in pilot_recon.get("plots", [])),
        "pilot_gate_pass": bool(read_json(results_dir / "pilot_gate.json").get("pass")),
        "pilot_reports_n1_not_repeated": "not repeated measurements" in (results_dir / "PILOT_REPORT.md").read_text(encoding="utf-8"),
    }
    for k, v in pilot_checks.items():
        recon_checks[f"pilot:{k}"] = bool(v)

    # aggregate
    all_ok = all(bool(v) for v in recon_checks.values()) and all(f.get("ok") for f in figures)
    payload = {
        "schema": "kv-reuse-report-graphs/v1",
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source_results_branch_base": "wt/t_fc860975 @ af55ff0",
        "pilot_branch_base": "wt/t_ac280b49 @ 309181f",
        "inputs": inputs,
        "figures": figures,
        "checks": recon_checks,
        "check_count": len(recon_checks),
        "checks_failed": sorted([k for k, v in recon_checks.items() if not v]),
        "negative_checks": {
            "synthetic_kv_or_weights_split_present": False,
            "physical_cell_reuse_claimed": False,
        },
        "limitations": [
            "N=3 paired fresh-process repetitions per case; descriptive dispersion only, no precision/significance claim.",
            "NVML 100 ms target cadence; transient peaks shorter than cadence are lower bounds; device usage includes driver/other processes.",
            "Per-process NVML host PID attribution is lifecycle-inferred (namespace_exact=false).",
            "Live/reusable KV cell counters, interior cell occupancy, backend token identity and K/V contents are unavailable; physical cell reuse is unverified.",
            "Logical occupancy is backend seq_pos extrema (max+1), not hardware cell occupancy.",
            "No synthetic weights/KV VRAM split is inferred; KV allocation comes from the runtime startup log.",
            "A is an unmatched growth reference; B/C matched within each case; 8k and 16k are never combined.",
            "Diagnostics are isolated 64-token greedy outputs with EOS masked, excluded from primary timings; not a semantic equivalence or task-quality gate.",
        ],
        "all_ok": all_ok,
    }
    payload["reconciliation_sha256"] = sha256_obj(payload)
    rpath = out_dir / "report_graph_reconciliation.json"
    write_text(rpath, json.dumps(payload, indent=2, sort_keys=True) + "\n")

    print(json.dumps({
        "out_dir": str(out_dir),
        "figures": len(figures),
        "checks": len(recon_checks),
        "checks_failed": payload["checks_failed"][:20],
        "all_ok": all_ok,
        "reconciliation_json": str(rpath),
        "reconciliation_sha256": payload["reconciliation_sha256"],
    }, indent=2))
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
