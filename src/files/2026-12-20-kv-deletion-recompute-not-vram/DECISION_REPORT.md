# KV deletion / cache reuse — reconciled resource graphs and decision report

**Scope:** validated pilot (gate only, N=1) and the two matched repeated-run cases (8k: n_ctx=8192; 16k: n_ctx=16384), one model (Qwen3-Coder-30B-A3B-Instruct, Q4_K medium), one RTX 3090, llama.cpp F16 KV, full 49/49 GPU offload, flash attention disabled. 8k and 16k are separate measurements and are never combined. Pilot is used only as a passed validation gate; repeated measurements exist only because that gate passed.

**Gates:** pilot **PASS** (`pilot_gate.json`, 8/8 mandatory items); 8k measurement **PASS** (CPU reanalysis build 7417675 of raw arms from GPU build 7417648); 16k measurement **PASS** (build 7417686). All 18 raw arm bundles retained in S3 with per-arm read-back verification.

---

## Decision (qualified)

**Pursue cache surgery (in-place KV removal + position shift) only as a recomputation-time optimization on this exact RTX 3090 + llama.cpp stack; do not pursue it as a VRAM-saving mechanism, and do not assume semantic equivalence or true erasure.**

- **Time benefit at equal retained content is real and grows with survivor length.** B (clear KV, then replay every survivor) versus C (remove deleted D range in place, shift survivors, 0 survivor decode):
  - **8k:** median post-ingestion transition + Q/F **B 1.9626 s vs C 1.6736 s** (B−C 0.2730 s, ratio 1.1615, ratio sample SD 0.0171, N=3 pairs). Including common D/S ingestion: B 3.8166 s vs C 3.5961 s (ratio 1.0322; ~3%). C saves 1,851 recomputed survivor tokens over 3 rounds.
  - **16k:** median **B 13.1195 s vs C 2.4840 s** (B−C 10.4896 s, ratio 5.2051, ratio sample SD 0.3437). Including common ingestion: B 17.5214 s vs C 6.9150 s (ratio 2.4893, SD 0.1706). C saves 26,427 recomputed survivor tokens over 3 rounds.
  - The jump from ~1.16× at 8k to ~5.2× at 16k is the expected shape: B's replay cost scales with the surviving prefix (512 tokens at 8k; 8,704 tokens at 16k), while C's in-place removal/shift took ~0.7–0.8 ms per round at 8k and ~2.2–2.7 ms per round at 16k. Benefit for a production agent therefore depends on deletion frequency and how long the retained prefix is; it is modest for short prefixes.
- **No physical VRAM reduction was observed or expected.** KV allocation is reserved at context creation: **768 MiB (8k, 8,192 cells)** and **1,536 MiB (16k, 16,384 cells)**, F16, 48 layers. Deletion/shift changes logical positions, not the reserved allocation. B and C sit in the same device-VRAM band within repetition noise; if the goal is fitting longer contexts or relieving VRAM pressure, this mechanism is not a solution.
- **16k is near the measured headroom floor.** Baseline free VRAM was 22,632–22,777 MiB; peak device used reached 21,820–22,051 MiB, leaving 2,525–2,756 MiB sampled free (required floor 2,048 MiB; 100 ms lower bound). The 16k case adds a frozen 8,192-ID prefix ahead of P for all arms, so capacity and retained prefix vary together.
- **Semantics are altered and hidden KV state remains.** C's survivors attended to the deleted D_r content before removal, and K-shift changes numerical state; B recomputed survivors without D_r. Equal survivor IDs/positions do not imply equal KV tensors, logits or task quality. If the requirement is guaranteed erasure or exact equivalence, reject this approach; this experiment provides no erasure proof.
- **Production adoption would need:** a production-shaped workload evaluation with task-quality and failure-rate measures (the 64-token diagnostics here are fixed quality probes only, not a task-quality gate), a manageable middle-range deletion pattern, and the compatible llama.cpp API (`llama_memory_seq_rm` returning true; `llama_memory_can_shift` true; `seq_add`; single sequence; contiguous range). Keep the recompute path (B) as fallback where shift is unsupported.
- **If the goal is memory** (more context, less VRAM, guaranteed deletion of content from hidden state), the measured evidence does **not** justify cache surgery.

---

## 1. What exists and what was measured

| stage | build / provenance | outcome |
|---|---|---|
| pilot (N=1 gate) | `kvdel-reuse-pilot`, build 7417636, branch `wt/t_ac280b49` @ `9f4cefb`; CPU reanalysis build 7417643 | **PASS**, 8/8 gate items; 8k A/B/C once with 2 rounds, saturation probe, isolated 64-token diagnostics, 16k preflight passed; **not repeated measurements** |
| 8k repeated case | GPU arms build 7417648 (all 9 arms succeeded, raw bundles read-back verified); CPU-only reanalysis build 7417675, commit `77d0514`; summary `kvdel-reuse-measure-summary-8k-20261219T192649Z-3ff0ca72.tar.gz` SHA-256 `9bc274a5254aff717d3b3e499fb7686be5256eca73a095a6157be798a3d8c797` | **PASS**; 3 balanced reps (ABC/BCA/CAB) × A/B/C × 3 rounds; gate failed only on analysis warmup-token accounting in 7417648, fixed/reanalyzed CPU-only with no GPU rerun |
| 8k first reanalysis attempt | build 7417656 | gate passed but summary S3 put failed on truncated `disable_ssl` scalar; fixed in `3ff0ca7` |
| 16k repeated case | build 7417686, commit `3ff0ca7` (18 m 19 s); summary `kvdel-reuse-measure-summary-16k-20261219T194543Z-3ff0ca72.tar.gz` SHA-256 `5de6e950a6d13d96fbb496b087cd188a7a88fe81b13d3660d03c453d126e3449` | **PASS** first build; 3 balanced reps × A/B/C × 3 rounds; adds frozen 8,192-ID P8K prefix ahead of P for all arms |

- Repeated-run reports: [`measure-8k-report.md`](measure-8k-report.md), [`measure-16k-report.md`](measure-16k-report.md), combined [`MEASUREMENT_REPORT.md`](MEASUREMENT_REPORT.md); pilot [`PILOT_REPORT.md`](PILOT_REPORT.md).
- Protocol: [`../PROTOCOL.md`](../PROTOCOL.md) (design only; executed via pilot then repeats). Predeclared schedule/bounds/stop conditions: [`measure-plan.json`](measure-plan.json).
- One arm per fresh model process and one bounded GPU task per `gpu-lock` hold; 9 lock cycles per case. Build IDs and lock acquire/release step timestamps were captured from the Concourse API in [`measure-build-provenance.json`](measure-build-provenance.json) (`BUILD_*` env vars were not exposed to task shells).

---

## 2. A/B/C roles and what they compare

All arms use the same deterministic fixture per case, fresh model process, F16 K/V, F16-pinned cache type, `n_batch=n_ubatch=512`, seed 42, flash attention disabled, full offload, native RoPE (`freq_scale=1`), greedy teacher-forced continuation F. Per round: decode ~2,048-token D_r, decode explicit fixed summary S_r, then act:

- **A — growth reference only (unmatched).** Retains every D_r and continues; grows to 6,923 tokens (8k) or 15,115 tokens (16k). Its context, positions and lengths differ from B/C; it is never a matched baseline for the B/C timing contrast.
- **B — recompute comparator.** After ingesting D_r and S_r, clears all sequence KV, verifies empty extrema where supported, replays the exact survivor IDs (P + S + earlier Q/F + S_r), then appends Q and F_r. Reports original D ingestion and survivor recomputation separately.
- **C — in-place cache surgery.** After D_r and S_r are decoded, calls `llama_memory_seq_rm(seq 0, [start,end))` requiring `true`, requires `can_shift`, then `llama_memory_seq_add(seq 0, end, -1, -2048)`, verifies extrema match, and appends Q/F_r with **0 survivor tokens decoded**. Physical cells are not reconstructed or reloaded.

B and C are compared **at equal retained content**: equal survivor token-ID arrays and contiguous logical positions at post-surgery boundaries (gate-verified; final logical positions match exactly in every repetition). Equal IDs/positions are a logical match, not KV-tensor equivalence (see §7).

---

## 3. Timing with dispersion (N=3 pairs per case; descriptive only)

Raw values are in [`measure-8k-report.md`](measure-8k-report.md), [`measure-16k-report.md`](measure-16k-report.md), and the gzipped result JSON; dispersion below is median, min–max and sample SD (n−1) across 3 balanced fresh-process pairs. No precision or significance claim is made.

### 8k (n_ctx=8192)

| outcome | raw values (s) | median | min–max | sample SD |
|---|---|---:|---:|---:|
| B post-ingestion transition + Q/F | [1.857448, 1.962594, 1.963607] | **1.9626** | 1.8574–1.9636 | 0.0610 |
| C post-ingestion transition + Q/F | [1.630664, 1.673596, 1.690576] | **1.6736** | 1.6307–1.6906 | 0.0309 |
| B−C post-ingestion | [0.226784, 0.288998, 0.273031] | **0.2730** | 0.2268–0.2890 | 0.0323 |
| B/C ratio post-ingestion | [1.1391, 1.1727, 1.1615] | **1.1615** | 1.1391–1.1727 | 0.0171 |
| B incl. D/S ingest | [3.616008, 3.819282, 3.816584] | 3.8166 | 3.6160–3.8193 | 0.1166 |
| C incl. D/S ingest | [3.503113, 3.596097, 3.701458] | 3.5961 | 3.5031–3.7015 | 0.0992 |
| B−C incl. ingest | [0.112895, 0.223185, 0.115126] | 0.1151 | 0.1129–0.2232 | 0.0630 |
| B/C ratio incl. ingest | [1.0322, 1.0621, 1.0311] | 1.0322 | 1.0311–1.0621 | 0.0176 |

Per-round medians (sample SD across 3 reps): round 1 B 0.6439 (0.0256) / C 0.5844 (0.0132), ratio 1.0825; round 2 B 0.6374 (0.0176) / C 0.5355 (0.0157), ratio 1.1410; round 3 B 0.6584 (0.0234) / C 0.5343 (0.0129), ratio 1.1980. B recomputed tokens per round: 528, 617, 706 (total 1,851); C: 0, 0, 0.

### 16k (n_ctx=16384)

| outcome | raw values (s) | median | min–max | sample SD |
|---|---|---:|---:|---:|
| B post-ingestion transition + Q/F | [13.119498, 14.024739, 12.929740] | **13.1195** | 12.9297–14.0247 | 0.5852 |
| C post-ingestion transition + Q/F | [2.629924, 2.477070, 2.484037] | **2.4840** | 2.4771–2.6299 | 0.0863 |
| B−C post-ingestion | [10.489574, 11.547669, 10.445703] | **10.4896** | 10.4457–11.5477 | 0.6239 |
| B/C ratio post-ingestion | [4.9885, 5.6618, 5.2051] | **5.2051** | 4.9885–5.6618 | 0.3437 |
| B incl. D/S ingest | [17.521370, 18.768000, 17.213787] | 17.5214 | 17.2138–18.7680 | 0.8230 |
| C incl. D/S ingest | [7.358750, 6.911815, 6.914995] | 6.9150 | 6.9118–7.3587 | 0.2571 |
| B−C incl. ingest | [10.162620, 11.856185, 10.298792] | 10.2988 | 10.1626–11.8562 | 0.9409 |
| B/C ratio incl. ingest | [2.3810, 2.7154, 2.4893] | 2.4893 | 2.3810–2.7154 | 0.1706 |

Per-round medians (sample SD): round 1 B 4.3917 (0.1955) / C 0.8516 (0.0341), ratio 5.0175; round 2 B 4.3627 (0.1668) / C 0.8190 (0.0246), ratio 5.2617; round 3 B 4.3651 (0.2267) / C 0.8134 (0.0276), ratio 5.3445. B recomputed tokens per round: 8,720, 8,809, 8,898 (total 26,427); C: 0.

### Throughput and steady-state decode rates (median of 3 reps; raw values stored)

- 8k continuation tok/s: A 31.59, B 39.72, C 35.90; D-prefill tok/s: A 12.54, B 16.80, C 16.17; B survivor-recompute rate 4,093.4–4,323.7 tok/s.
- 16k continuation tok/s: A 22.20, B 26.55, C 24.22; D-prefill tok/s: A 6.07, B 6.95, C 6.90; B survivor-recompute rate 2,282.3–2,475.1 tok/s.
- B's faster continuation than C in this table includes its shorter effective retained context after clearing; C carries the shifted survivors' state. Rates are descriptive, not a controlled throughput comparison.

---

## 4. Physical VRAM: baseline and peak

Device total 24,576 MiB (RTX 3090). Direct NVML, 100 ms target; actual intervals recorded per arm (median ~100 ms). **Peaks are lower bounds** (transients shorter than cadence can be missed); device usage includes driver/other processes. Per-process attribution is lifecycle-inferred (`namespace_exact=false`). No synthetic weights/KV split is inferred; the KV allocation below is the runtime startup-log reservation.

### 8k — per arm across 3 reps: median (min–max) MiB

| arm | baseline free | window peak used | steady-state max used | window min free | worker process max (inferred PID) |
|---|---:|---:|---:|---:|---:|
| A (ref) | 22,819.6 (22,795.0–22,894.3) | 20,334.8 (20,327.9–20,368.4) | 20,334.8 (20,323.9–20,368.3) | 4,241.2 (4,207.6–4,248.1) | 18,582.0 |
| B | 22,835.5 (22,739.3–22,889.4) | 20,205.6 (20,199.8–20,296.1) | 20,205.6 (20,199.8–20,296.1) | 4,370.4 (4,279.9–4,376.2) | 18,454.0 |
| C | 22,838.9 (22,835.5–22,871.9) | 20,175.4 (20,168.4–20,201.8) | 20,168.4 (20,167.4–20,201.8) | 4,400.6 (4,374.2–4,407.6) | 18,456.0 |

### 16k — per arm across 3 reps: median (min–max) MiB

| arm | baseline free | window peak used | steady-state max used | window min free | worker process max (inferred PID) |
|---|---:|---:|---:|---:|---:|
| A (ref) | 22,732.8 (22,664.3–22,767.6) | 22,006.6 (21,947.8–22,051.4) | 22,000.0 (21,947.8–22,050.9) | 2,569.4 (2,524.6–2,628.3) | 20,134.0 |
| B | 22,767.6 (22,632.4–22,776.7) | 21,878.8 (21,819.8–21,936.9) | 21,876.6 (21,819.8–21,907.8) | 2,697.3 (2,639.1–2,756.3) | 20,006.0 |
| C | 22,745.6 (22,702.3–22,767.6) | 21,843.8 (21,821.8–21,892.9) | 21,843.8 (21,821.8–21,887.0) | 2,732.3 (2,683.1–2,754.3) | 20,008.0 |

- Baseline device used (device total − baseline free) was ~1,681–1,837 MiB (8k) and ~1,799–1,944 MiB (16k), reflecting driver/background before each arm.
- Required floors passed in all 18 arms: baseline free ≥ 20,480 MiB and sampler-observed free ≥ 2,048 MiB at observed peak. **16k clearance above the 2,048 MiB floor is only ~477 MiB at the lowest observed sample** (2,524.6 MiB); treat 16k peak minima as lower bounds and not a safety guarantee.
- C and B device-VRAM peak medians differ by only ~30–35 MiB (16k: C 21,843.8 vs B 21,878.8; 8k: C 20,175.4 vs B 20,205.6), within the spread across repetitions — no meaningful VRAM release from C's logical deletion. Startup logs also report CUDA0 model buffers 16,674.37 MiB and CPU-mapped model buffers 166.92 MiB; those are backend allocation logs, not a measured NVML split.

**Stacked-area check:** in the per-arm timelines, only additive non-overlapping measured categories are stacked: worker process VRAM (includes weights + KV reservation + CUDA context; no split inferred) + non-process residual (= device used − worker process; driver + other processes). Residual was non-negative at **every** matched sample (minimum 1,660.4 MiB across all 18 arms); stack values reconcile to device used exactly. The stack is omitted where per-process attribution is absent: 78 of 5,983 timeline samples (4–6 per arm, at spawn/exit edges) are drawn as device-used dots without stack; those gaps are recorded in each figure's meta file.

---

## 5. Logical cache reuse versus allocation, context capacity versus occupancy

- **Runtime-observed capacity:** 8k = 8,192 cells / 768.0 MiB KV (K 384 MiB F16 + V 384 MiB F16, 48 layers); 16k = 16,384 cells / 1,536.0 MiB KV (K/V 768 MiB each, 48 layers). `n_ctx = n_ctx_seq = 8192/16384`; `n_batch=n_ubatch=512`; full offload 49/49 layers; flash attention disabled; `freq_scale=1.0`.
- **Logical occupancy (backend `seq_pos_max + 1`; NOT hardware cell occupancy):**

| case | arm | final logical tokens | final % of capacity | peak logical tokens | recomputed survivors | removed positions |
|---|---|---:|---:|---:|---:|---:|
| 8k | A (ref) | 6,923 | 84.5% | 6,923 | 0 | none |
| 8k | B | 779 | 9.5% | 2,754 | 1,851 (528+617+706) | none (clear + replay) |
| 8k | C | 779 | 9.5% | 2,754 | 0 | 3 × 2,048 = 6,144 (ranges [512,2560), [601,2649), [690,2738)) |
| 16k | A (ref) | 15,115 | 92.3% | 15,115 | 0 | none |
| 16k | B | 8,971 | 54.8% | 10,946 | 26,427 (8,720+8,809+8,898) | none (clear + replay) |
| 16k | C | 8,971 | 54.8% | 10,946 | 0 | 3 × 2,048 = 6,144 (ranges [8704,10752), [8793,10841), [8882,10930)) |

- **Reuse versus allocation:** the 768/1,536 MiB KV allocation is reserved at context creation and stays flat through deletion. C reuses surviving logical positions after each `seq_rm` + `seq_add` shift and decodes **0** survivor tokens at surgery; B clears and replays survivors (1,851 / 26,427 tokens). This is a logical continuation result, not proof of physical cell reuse.
- **Physical cell reuse is unverified.** The pinned llama.cpp API exposes `seq_pos_min/max` extrema, `seq_rm`'s boolean return, and `can_shift`; `seq_add` has no boolean return. Live/reusable cell counters, interior cell occupancy, backend token identity and K/V contents are **unavailable**. The Python shadow ledger is bookkeeping only and is never reported as hardware occupancy.
- **Logical reuse probe (pilot saturation probe):** starting from 6,923 logical positions, removing `[2649,4697)` (2,048 wide) and shifting gave 4,875 surviving positions; appending 3,000 tokens reached **7,875** positions > original 6,923 (would require 9,923 > 8,192 without reclaim). `seq_rm` returned true, `can_shift` true, extrema matched; `physical_cell_reuse_verified = false`, `logical_reuse_demonstrated = true`.
- **Pilot evidence (gate only, not repeated):** 8k pilot B vs C post-ingestion transition+Q/F over 2 rounds: B 1.245935 s vs C 1.113984 s (B−C 0.131951 s, ratio 1.1184), round 1 B 0.62163 / C 0.574927 (B recomputed 528, C 0), round 2 B 0.624305 / C 0.539057 (B recomputed 617, C 0); A growth 4,786 tokens; 16k preflight passed (high-water min free 2,570.25 MiB; dry-run min free 2,632.6 MiB). Pilot plots: 8 SVGs, all reconciled (`vram_reconciliation.json`, `all_plots_ok=true`).

---

## 6. Load versus steady-state behavior

Every arm is a fresh model process: model load (GGUF load, offload, KV reservation) is one-time and excluded from steady-state timing. Each arm also verifies model SHA-256 before load (parent step; reported separately from steady-state). Diagnostics replay/generation overhead is excluded from primary timings and shown separately.

### 8k — medians (reps)

| arm | cold load s (3 reps) | model hash s | warmup s | steady timed transition+Q/F s (median ± SD) | diagnostics phase s | unload s |
|---|---|---:|---:|---:|---:|---:|
| A | 4.11 (72.59, 4.11, 4.00) | 10.997 | 0.342 | 1.899 ± 0.074 | 7.885 | 0.063 (one 0.304) |
| B | 4.06 (4.51, 4.06, 4.01) | 10.927 | 0.335 | 1.963 ± 0.061 | 1.893 | 0.059 |
| C | 4.05 (4.00, 4.11, 4.05) | 10.873 | 0.329 | 1.674 ± 0.031 | 6.855 | 0.058 |

### 16k — medians (reps)

| arm | cold load s (3 reps) | model hash s | warmup s | steady timed transition+Q/F s (median ± SD) | diagnostics phase s | unload s |
|---|---|---:|---:|---:|---:|---:|
| A | 3.99 (37.50, 3.99, 3.88) | 10.856 | 0.340 | 2.702 ± 0.052 | 25.045 | 0.079 (one 0.322) |
| B | 3.96 (3.40, 4.09, 3.96) | 10.803 | 0.338 | 13.119 ± 0.585 | 13.394 | 0.074 |
| C | 3.91 (3.49, 3.95, 3.91) | 10.780 | 0.326 | 2.484 ± 0.086 | 23.974 | 0.078 |

- **Cold-load outliers:** 8k arm A rep 1 took **72.59 s** and 16k arm A rep 1 took **37.50 s**, versus ~3.5–4.5 s for all other arms. Steady-state timed phases were unaffected; cause not inferred. The outlier is retained in raw data and plotted explicitly.
- **Diagnostics overhead** is large for A and C (replay of retained prefix / shifted state) and smaller for B after clearing; it is excluded from primary timings and reported separately. Total wall time for a fresh-process arm includes load + model hash + warmup + steady state + diagnostics + unload + small gaps; it is not attributed to deletion.

---

## 7. Disclosures, limits and functional-probe results

### Positional shifts and altered contextual KV semantics
- **C** removes a contiguous middle D_r range `[start,end)` of 2,048 tokens and shifts every later survivor position down by 2,048 via `seq_add`; B clears and replays survivors at compact positions from 0; B/C intended survivor IDs and logical positions match at each post-surgery boundary and final extrema (gate-verified; final logical positions equal in every rep).
- **A** keeps every D_r, so its positions, lengths and context differ; it is a growth reference only and is never treated as a matched baseline.
- **C's retained survivors attended to D_r before deletion**, and K-shift changes numerical state. B recomputed survivors without D_r. Equal survivor IDs/positions therefore do **not** imply equal KV tensors, logits or task quality; no erasure or semantic-equivalence claim is made. Equivalence is inherently untestable with the available instrumentation (K/V contents and logits for all layers are not observable).

### Explicit notes versus hidden KV state
- **Explicit remaining text after C surgery / B replay:** P (512 tokens; plus frozen 8,192-ID P8K ahead of P in 16k), each round's fixed summary S_r (16 tokens), Q (9 tokens) and teacher-forced F_r (64 tokens). D_r (2,048 tokens per round) is excluded from the explicit survivor sequence in B/C. S_r is a fixed literal summary, not a generated summarizer and not a claim to preserve all payload meaning.
- **Hidden KV state:** C keeps surviving KV entries that were computed while D_r was present in context, now at shifted positions; interior cell/token identity and K/V values are unavailable. A Python shadow ledger tracks submitted tokens only and is not backend/hardware occupancy. Physical cell reuse is unverified. No claim is made that deleted content has been erased from hidden state.

### Functional-probe results and limits
Separate from timings: at each boundary, an isolated fresh-replay branch generated exactly 64 greedy tokens (seed 42, EOS/stop logits masked, no early stop); teacher-forced F tokens are fixed and identical across arms. These are **quality diagnostics only**, not an equivalence gate and not a production task-quality evaluation.

| case | round | B/C exact greedy agreement (3 reps) | first divergence | matching-prefix mean logprob Δ (B−C) |
|---|---|---:|---:|---:|
| 8k | 1 | 0/3 reps exact | token 0 in all 3 | n/a (no matching prefix) |
| 8k | 2 | 3/3 exact (64/64 tokens) | none | +0.002553 (all 3 reps) |
| 8k | 3 | 3/3 exact (64/64 tokens) | none | +0.000513 (all 3 reps) |
| 16k | 1 | 0/3 reps exact | token 0 in all 3 | n/a (no matching prefix) |
| 16k | 2 | 3/3 exact (64/64 tokens) | none | +0.001362 (all 3 reps) |
| 16k | 3 | 3/3 exact (64/64 tokens) | none | +0.000030 (all 3 reps) |

Probe limits: only 64 greedy tokens per boundary on this synthetic tool-like workload; round 1 diverges immediately between B and C in every pair (showing non-equivalence is visible in output as well as hidden state); rounds 2–3 agreement does not prove semantic equivalence or task quality; no long-horizon agent evaluation, no human/LLM judge, no EOS-early-stop behavior (masked by design); generated texts and per-token logprobs are preserved in `measure-*-results.json.gz` and raw bundles.

### Sampling and observability blind spots
- NVML target 100 ms; actual intervals recorded; peaks shorter than the cadence are lower bounds; device usage includes driver and other processes. Stack residual is measured device used minus lifecycle-inferred worker process, not a weights/KV split.
- Per-process NVML host PID attribution is lifecycle-inferred (container PID namespace hides host PID; `namespace_exact=false`); 4–6 samples per arm at spawn/exit lack process attribution and have no stack.
- Available: device total/used/free, per-process VRAM, phase-synchronized timing (one monotonic clock), runtime-log KV capacity/type/layers, backend extrema/cache-op returns. **Unavailable:** live/reusable KV cell counters, interior cell occupancy, backend token identity, K/V contents, per-cell verification of `seq_add`, and a measured weights/KV VRAM split.
- Physical cell reuse is unverified; successful append into reclaimed logical positions and matched extrema are logical continuation only.

### Scope limits
- **N=3 paired repetitions per case** → descriptive dispersion only; no precision or significance claim.
- One model (Qwen3-Coder-30B-A3B-Instruct GGUF Q4_K medium), one GPU (RTX 3090, 24,576 MiB), one llama.cpp build (`llama-cpp-python 0.3.38`, vendored llama.cpp `56354d9`), one sequence, F16 KV, flash attention disabled, full offload.
- Fixed synthetic fixture: 2,048-token tool-like D_r insertions and 16-token fixed summaries, 3 rounds, 8k and 16k separate cases. 16k adds a frozen 8,192-ID prefix ahead of P for all arms, so context capacity and retained prefix vary together; do not read the 8k→16k difference as a pure capacity effect and never combine cases.
- Workload is not measured agent traffic; no scheduler/summarizer/production integration; no long-run drift evaluation beyond three rounds.
- C's `seq_rm` returned true and `can_shift` true in all measured rounds; failure behavior, fragmentation from non-contiguous deletions, multiple sequences, and other backends are untested.

---

## 8. Graphs (checked time-series, one chart or aligned small multiples per arm)

All 28 report figures were generated by [`../report_graphs.py`](../report_graphs.py) from the committed artifacts and verified against source data: **1,055 checks, 0 failed, `all_ok = true`**. Reconciliation and hashes: [`graphs/report_graph_reconciliation.json`](graphs/report_graph_reconciliation.json) (internal `reconciliation_sha256` `63a1de9cdb73c35982cb68f50028b63434bc095a7abca0b32acbbd76acdfafe7`; file SHA-256 `5200abbd7e25fb878b164b26ae9602b0c06b27d65be8fb08edd43e3404942097`). Each SVG has a sidecar `.meta.json` with per-figure checks, values and SHA-256.

- **Per-arm-run timelines (18 SVGs, 2 aligned panels each, time on x-axis):** 8k: [`graphs/8k/arm-8k-r1-a_timeline.svg`](graphs/8k/arm-8k-r1-a_timeline.svg), [`arm-8k-r1-b`](graphs/8k/arm-8k-r1-b_timeline.svg), [`arm-8k-r1-c`](graphs/8k/arm-8k-r1-c_timeline.svg), [`arm-8k-r2-a`](graphs/8k/arm-8k-r2-a_timeline.svg), [`arm-8k-r2-b`](graphs/8k/arm-8k-r2-b_timeline.svg), [`arm-8k-r2-c`](graphs/8k/arm-8k-r2-c_timeline.svg), [`arm-8k-r3-a`](graphs/8k/arm-8k-r3-a_timeline.svg), [`arm-8k-r3-b`](graphs/8k/arm-8k-r3-b_timeline.svg), [`arm-8k-r3-c`](graphs/8k/arm-8k-r3-c_timeline.svg). 16k: [`graphs/16k/arm-16k-r1-a_timeline.svg`](graphs/16k/arm-16k-r1-a_timeline.svg), [`arm-16k-r1-b`](graphs/16k/arm-16k-r1-b_timeline.svg), [`arm-16k-r1-c`](graphs/16k/arm-16k-r1-c_timeline.svg), [`arm-16k-r2-a`](graphs/16k/arm-16k-r2-a_timeline.svg), [`arm-16k-r2-b`](graphs/16k/arm-16k-r2-b_timeline.svg), [`arm-16k-r2-c`](graphs/16k/arm-16k-r2-c_timeline.svg), [`arm-16k-r3-a`](graphs/16k/arm-16k-r3-a_timeline.svg), [`arm-16k-r3-b`](graphs/16k/arm-16k-r3-b_timeline.svg), [`arm-16k-r3-c`](graphs/16k/arm-16k-r3-c_timeline.svg). Top panel: additive stack worker process + non-process residual = device used, with device-used, device-free and device-total lines and phase bands (load+setup, warmup, prefix + 3 rounds, diagnostics excluded, unload). Bottom panel: logical positions from backend `seq_pos` extrema vs runtime capacity and reserved KV allocation. Stack only on matched per-process samples; unmatched samples marked; sampling and semantic blind spots printed on the figure.
- **Aligned small multiples per arm and repetition:** [`graphs/overview_8k.svg`](graphs/overview_8k.svg), [`graphs/overview_16k.svg`](graphs/overview_16k.svg) — 3×3 grid (rows reps, columns A/B/C), y-axis shared 0–24,576 MiB, per-panel peak/min-free/load/steady annotations and arm order.
- **Context capacity vs logical occupancy:** [`graphs/capacity_occupancy_8k.svg`](graphs/capacity_occupancy_8k.svg), [`graphs/capacity_occupancy_16k.svg`](graphs/capacity_occupancy_16k.svg) — one panel per arm, capacity line and KV allocation annotation, per-round recompute/removal accounting; rep 2 shown (all 3 reps verified to have identical logical extents).
- **Timing with dispersion:** [`graphs/timing_8k.svg`](graphs/timing_8k.svg), [`graphs/timing_16k.svg`](graphs/timing_16k.svg) — per-round B/C raw pairs + median + ± sample SD; pair totals post-ingestion and incl. ingest; B/C ratio per pair.
- **Load vs steady-state:** [`graphs/load_vs_steady_8k.svg`](graphs/load_vs_steady_8k.svg), [`graphs/load_vs_steady_16k.svg`](graphs/load_vs_steady_16k.svg) — cold-load outlier callouts, steady-state timed dispersion, and ancillary one-time/excluded phases (model hash, warmup, diagnostics, unload; log scale).
- **Physical VRAM baseline/peak:** [`graphs/vram_summary_8k.svg`](graphs/vram_summary_8k.svg), [`graphs/vram_summary_16k.svg`](graphs/vram_summary_16k.svg) — device used baseline/peak and device free baseline/minimum per arm, with 20,480 MiB baseline floor and 2,048 MiB peak free floor marked.
- **Pilot figures (existing, reconciled):** `vram_pilot8k_arm_{A,B,C}.svg`, `vram_pilot8k_saturation.svg`, `vram_preflight16k_arm_{A,B,C}.svg`, `vram_preflight16k_highwater_A.svg`; reconciliation in [`vram_reconciliation.json`](vram_reconciliation.json) (`all_plots_ok=true`). Pilot figures are gate evidence (N=1), not repeated measurements.

---

## 9. Reproducible inputs, configuration, hashes and raw data

### Pins (identical across all 18 measurement arms)
- Model: `Qwen3-Coder-30B-A3B-Instruct` GGUF (Unsloth UD-Q4_K_XL), 17,665,334,432 bytes, SHA-256 `a1576fedd41618e838b197824cef6cdfe994f88833387f9f4bb10b73a9be9452`; effective `model_desc=qwen3moe 30B.A3B Q4_K - Medium`, ftype 15, `n_ctx_train=262144`.
- Tokenizer: revision `b2cff646eb4bb1d68355c01b18ae02e7cf42d120`, tokenizer.json SHA-256 `19564a48c4f71a2a1b937cce34c737a1e662b171c5f5d7edf641a15cd896f07d`; per-ID compatibility gate ok (fingerprint `f97f0bb5718cb8bf296231972720a1387a9185190e4d812bf0f29ed9b347faf0`); `add_bos=false`, EOS 151645.
- Runtime image: `192.168.16.1:5000/kvdel-llama@sha256:1599924676c64b7a5a9e19367614a954f90a19576988422b577f050f3df1a371` (`llama-cpp-python 0.3.38`, vendored llama.cpp `56354d960f6da37d0de1d52f3cc5254b24298423`).
- **Fixtures:** 8k SHA-256 `7fcc927e3bc35d6b8c29f49ab8089a484a488e0ae41afd11a9c9e2006d18b27d` (manifest `fbbb74ad32aeb2b5f490635d283bccabefb7e330a6a9d261cd0dbe4ee00b5df3`); 16k SHA-256 `50874a8bad7522832b28f050278183a5ff4d58348399649b248c64d0e591f3f5` (manifest `5977f9255a6c3797efa0cc11bbf4152ecc68a8ed2a0df45bcf2a7b5324a1631e`); generator SHA-256 `8ce35e67c7b5337e608860f2a8dfd5b0707d025d65b87481d796858d26f00f05`; see [`../fixture/manifest_8k.json`](../fixture/manifest_8k.json), [`../fixture/manifest_16k.json`](../fixture/manifest_16k.json).
- Requested/effective settings (all arms, both cases): `type_k=F16`, `type_v=F16`, `n_gpu_layers=-1` (49/49 offloaded), `n_batch=512`, `n_ubatch=512`, `flash_attn=false` (runtime log `disabled`), `seed=42`, native RoPE `freq_scale=1.0`, `n_seq_max=1`, no truncation/shift. Settings equality was gate-checked across all 9 arms per case (`settings_comparison_across_all_arms.ok=true`).

### File hashes (SHA-256 of committed inputs)

| input | SHA-256 |
|---|---|
| [`measure-8k-results.json.gz`](measure-8k-results.json.gz) | `5cfffb04547a912fe1ccd63eba4d9504e24adcdc42168d10caeedb15c01a2110` |
| [`measure-16k-results.json.gz`](measure-16k-results.json.gz) | `19a175d09a187a85068d7b165447c0c4abe708fe498b222fbdbffa6123efbf4a` |
| [`measure-8k-report.md`](measure-8k-report.md) | `cfb7d3e0aa746caad3cd382ca356492665bc4a40fe8858cd2b68e28bbebdc1ce` |
| [`measure-16k-report.md`](measure-16k-report.md) | `68fb7d6cd00f3471e337478385e8f23dcae7ef632efa0d43ab3ba5ea2d99c3f0` |
| [`MEASUREMENT_REPORT.md`](MEASUREMENT_REPORT.md) | `ff0ab2ab2332b0b609def7de8ae34e1532c41a8928df72596d97cab866e017f4` |
| [`PILOT_REPORT.md`](PILOT_REPORT.md) | `09f9d24bd807b741c40b647490728fdcc4511427f1e63bb35e27a7357fdf6d85` |
| [`pilot_gate.json`](pilot_gate.json) | `2987900c1e5f9deed38e45b029394d44c18b750453fa54764443c7d2030a6a1e` |
| [`analysis.json`](analysis.json) | `f81f1ae33074110a89ef4737bbe85c84abdc20d48e4b49556168343c73cbf12a` |
| [`vram_reconciliation.json`](vram_reconciliation.json) | `718c2c092cee49617ff8b14c5b35f02ba6e949a18d2c089849390b82cd9bd60b` |
| [`measure-plan.json`](measure-plan.json) | `3e315f9f7dc863861288dfb00b4dae6bd15c06f0417e57f4580ef969a6cb5d75` |
| [`measure-build-provenance.json`](measure-build-provenance.json) | `84d4e4fd46db58c138bec0fa929fd868140f49b388571e875ba6f1394f05cb4b` |
| [`measure-8k-gate.json`](measure-8k-gate.json) | `185b0080bc153005c9f0230e5fff0e445f4310d3600e682ae02f72ffb00354dd` |
| [`measure-16k-gate.json`](measure-16k-gate.json) | `2db8aef7a731bff705e2530f7b707bb94a34fda4a6f0ed3258f977986b752619` |
| [`raw-egress-8k-build7417648.json`](raw-egress-8k-build7417648.json) | `6bd32e61100a0dfd11fd71601c82e0c02b617322c24efdbd54b46508c5a10b0a` |
| [`raw-egress-16k-build7417686.json`](raw-egress-16k-build7417686.json) | `bc1bbd12352718956432ff74aaad57a2ab72e76a907ee100d2f87f22c8ec387d` |
| [`measure-8k-provenance.json`](measure-8k-provenance.json) | `5d6ae2c03d5755eda47ed1c8599ba5bbb56c0ea7e63f3b260d9cb9e34e60649f` |
| [`measure-16k-provenance.json`](measure-16k-provenance.json) | `147d18bdb6f048822cc0bef2992a204e9052d3f24efcc12946ed90837d687cfb` |
| [`../PROTOCOL.md`](../PROTOCOL.md) | `e81148ca4b2a68c8c08165a4504f1046fd865a1557dcdfa2a78ab2166585f3c2` |
| [`../fixture/fixture_8k.json`](../fixture/fixture_8k.json) | `7fcc927e3bc35d6b8c29f49ab8089a484a488e0ae41afd11a9c9e2006d18b27d` |
| [`../fixture/fixture_16k.json`](../fixture/fixture_16k.json) | `50874a8bad7522832b28f050278183a5ff4d58348399649b248c64d0e591f3f5` |
| [`../fixture/manifest_8k.json`](../fixture/manifest_8k.json) | `fbbb74ad32aeb2b5f490635d283bccabefb7e330a6a9d261cd0dbe4ee00b5df3` |
| [`../fixture/manifest_16k.json`](../fixture/manifest_16k.json) | `5977f9255a6c3797efa0cc11bbf4152ecc68a8ed2a0df45bcf2a7b5324a1631e` |
| [`../report_graphs.py`](../report_graphs.py) | `e32656888b5eb037478392ea521cdcea33a0a8187c2a34c742dc8581948dbd21` |
| [`graphs/report_graph_reconciliation.json`](graphs/report_graph_reconciliation.json) | `5200abbd7e25fb878b164b26ae9602b0c06b27d65be8fb08edd43e3404942097` |

The reconciliation JSON also records SHA-256 for every per-arm `vram_*.data.json` and `vram_reconciliation.json` input (61 inputs total) and a `reconciliation_sha256` over the canonical payload.

### Raw data and build/provenance locations
- **Raw arm bundles (S3):** `s3://blades68-crew-groups/kvdel-reuse/measure/raw/` — 18 bundles (9 per case). Exact object names and SHA-256 are pinned in [`raw-egress-8k-build7417648.json`](raw-egress-8k-build7417648.json), [`raw-egress-16k-build7417686.json`](raw-egress-16k-build7417686.json), and each per-case report's "Raw artifacts and reproducibility" list; every bundle was put and read-back verified.
- **Authoritative summary bundles:** 8k `s3://blades68-crew-groups/kvdel-reuse/measure/summary/kvdel-reuse-measure-summary-8k-20261219T192649Z-3ff0ca72.tar.gz` (SHA-256 `9bc274a5254aff717d3b3e499fb7686be5256eca73a095a6157be798a3d8c797`, build 7417675); 16k `.../kvdel-reuse-measure-summary-16k-20261219T194543Z-3ff0ca72.tar.gz` (SHA-256 `5de6e950a6d13d96fbb496b087cd188a7a88fe81b13d3660d03c453d126e3449`, build 7417686). Provenance JSONs: [`measure-8k-provenance.json`](measure-8k-provenance.json), [`measure-16k-provenance.json`](measure-16k-provenance.json).
- **Pilot raw/reanalysis artifacts:** raw bundle `kvdel-reuse-raw-20261219T184632Z-9f4cefb8.tar.gz` SHA-256 `b41a41a86e0599202b5a9141a05e8ae311f6e6afbb1d3b99413c2ddb0f7dc090`; authoritative pilot summary `kvdel-reuse-summary-20261219T184921Z-29c78a36.tar.gz` SHA-256 `2e3db1da5a4ee8ca4acb1438acd9bfd11723b4d155c9a3602e8acd34086c232c` (reanalysis build 7417643, commit `29c78a3`).
- **Reanalysis/reproduction scripts in repo:** [`../ci/MEASURE.md`](../ci/MEASURE.md), [`../ci/reanalyze_measure_from_raw.sh`](../ci/reanalyze_measure_from_raw.sh), [`../ci/measure_gate_check.py`](../ci/measure_gate_check.py), [`../measure_analyze.py`](../measure_analyze.py), [`../plot_vram.py`](../plot_vram.py), [`../measure.py`](../measure.py), [`../kvrun.py`](../kvrun.py).

### Reproduce this report's graphs and checks
```bash
cd experiments/kv-reuse
python3 report_graphs.py
```
Pure Python 3 standard library; reads committed artifacts in `results/`; writes `results/graphs/` (28 SVGs + meta JSON + reconciliation JSON). Exit code 0 only when all checks pass. Output is deterministic except the `generated_utc` timestamp in the reconciliation JSON. Last verified run: exit 0, 28 figures, 1,055 checks, 0 failed, `all_ok=true`.

### Source branches/commits
- Measurement results and report inputs: `wt/t_fc860975` @ `af55ff0` (fast-forwarded into this task branch `wt/t_702041c4`, based on `d3ba097`).
- Pilot gate/report: `wt/t_ac280b49` @ `309181f` (pilot build at `9f4cefb`; reanalysis fix `29c78a3`).
- Protocol: `wt/t_01eeada3` @ `8e9b8b5`.
- This decision report, `report_graphs.py` and `results/graphs/` are added on `wt/t_702041c4`.

---

## 10. Deviations and anomalies (explicit)

- **8k analysis accounting discrepancy:** first GPU build 7417648 had all 9 arms succeed, but the final gate failed because the analysis counted 512 warmup decode tokens as steady-state timed tokens. Fixed and reanalyzed CPU-only from SHA-256-verified raw bundles in build 7417675 (no GPU rerun, no gpu-lock). First reanalysis build 7417656 reached gate PASS but failed summary S3 put on a truncated `disable_ssl` scalar; fixed in commit `3ff0ca7`. 16k build 7417686 passed on first build.
- **One arm per fresh GPU task/lock hold** (9 per case); each arm re-hashes the full 17.67 GB model before load. Cold-load outliers 72.59 s (8k r1 A) and 37.50 s (16k r1 A) are reported separately and do not affect steady-state timings; cause not inferred.
- **VRAM peaks:** 100 ms sampler cadence means peaks are lower bounds; device usage includes driver/other processes; per-process host PID attribution is lifecycle-inferred (`namespace_exact=false`). Baseline free used in plots is the pre-spawn sampler baseline; first in-window samples differ by up to 0.75 MiB on one arm (`arm-16k-r2-a`), recorded in its meta file.
- **No cross-case combination:** 16k adds the 8,192-ID P8K prefix for every arm, varying capacity and retained prefix together; B/C are only compared within each case.
- **Diagnostics vs primary timing:** diagnostic replay/generation is excluded from primary timings and reported separately; teacher-forced F is fixed across arms; greedy diagnostics mask EOS/stop to force exactly 64 tokens and are quality probes only.
- **Limitation of occupancy claims:** actual capacity is directly observed from runtime startup logs; logical positions are backend extrema; interior cell occupancy and hardware cell reuse are unobservable/unverified. The Python shadow ledger is bookkeeping only.
- **BUILD_* env vars** were not exposed to task shells; build IDs and lock acquire/release timestamps were captured from the Concourse API in [`measure-build-provenance.json`](measure-build-provenance.json).

---

*Generated from the validated pilot and repeated-run artifacts at `results/`; figures and 1,055 reconciliation checks are in `results/graphs/`.*
