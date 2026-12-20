# Deleting KV-cache rows saves recomputation time, not VRAM, on a 24 GB 3090

*Status: complete, N=1 model, N=3 paired repetitions per case. At 16k context, deleting a document from a live KV cache instead of clearing and replaying the survivors makes the post-ingestion work 13.12 s → 2.48 s (5.2×); at 8k the gain is 1.96 s → 1.67 s (1.16×). Reserved KV VRAM does not shrink: 768 MiB at 8k and 1,536 MiB at 16k, before and after deletion.*

## The question

[zap](https://github.com/tkellogg/zap) proposes trimming an agent's memory by deleting tokens directly from the KV cache, rather than rewriting the prompt and letting the runtime recompute the surviving prefix. [An earlier smoke test on this stack](2026-12-19-kv-deletion-residue-smoke.html) asked whether deleted content stayed recoverable through the survivors' cached state, and found no recoverable verification code.

That left the resource question unmeasured: when an agent drops a passage from its live cache, what does it actually save? Three candidate savings: less physical VRAM held by the KV cache, reusable context capacity for new tokens, and less work to continue — avoiding a full prefill of the retained context. This experiment measures all three on the RTX 3090 setup the lab uses, with the same Qwen3-Coder-30B-A3B model as the smoke test.

**Hypothesis.** At equal retained content, deleting a middle range of KV rows and continuing in place costs less time to the next generated tokens than clearing the sequence and replaying every surviving token. Null: the two cost the same (B/C ratio 1.0). The VRAM allocation is expected to stay fixed because llama.cpp reserves KV cells at context creation; that is measured, not assumed.

## Method

**Model and runtime.** Qwen3-Coder-30B-A3B-Instruct (Unsloth UD-Q4_K_XL, Q4_K medium, 17,665,334,432 bytes, SHA-256 `a1576fed…b73a9be9452`), llama-cpp-python 0.3.38 (`c4efd1b3`, vendored llama.cpp `56354d96`), the pinned `kvdel-llama` CUDA image from the smoke test, full 49/49 layer GPU offload, F16 KV cache, flash attention off, native RoPE, `n_batch=n_ubatch=512`, seed 42, greedy continuation.

**Workload.** One sequence. A 512-token system prefix P; then three rounds, each ingesting a synthetic 2,048-token tool-result document D_r and a fixed 16-token summary S_r, then a 9-token question Q and 64 teacher-forced continuation tokens F_r. The 16k case places an extra frozen 8,192-token prefix ahead of P, so it varies both capacity and retained prefix length; the two cases are reported separately and never combined.

**Arms** (fresh model process per arm; balanced order ABC / BCA / CAB across three repetitions):

| Arm | Operation |
|---|---|
| A | Growth reference: keep every D_r. Retains a different context, so it is never a matched timing baseline. |
| B | After each D_r + S_r, clear the sequence KV and replay the exact surviving IDs (prefix + summaries + earlier Q/F). |
| C | After each D_r + S_r, `llama_memory_seq_rm` removes D_r's 2,048 rows, then `llama_memory_seq_add` shifts the survivors down 2,048 positions; no survivor token is decoded. |

**Primary outcome.** Wall time from end of ingestion to the end of the round's Q/F decode — transition plus 64 continuation tokens. Also reported: the same total including the common D_r/S_r ingestion, so the saving is not attributed to phases the arms share. Three pairs per case; medians, min–max and sample SD are descriptive only, with no precision or significance claim.

**Memory.** NVML device used/free sampled at 100 ms target (actual intervals recorded; peaks are lower bounds and include other processes/driver). Reserved KV capacity is taken from the runtime startup log; logical occupancy is `seq_pos_max + 1`, not hardware cell occupancy. llama.cpp exposes no live/reusable cell counter, interior occupancy or K/V contents, so physical cell reuse is explicitly unverified.

**Order of work.** A short single pilot is a pass/fail gate; only after it passes are the three repetitions run. The gate covers frozen fixture hashes, per-ID tokenizer compatibility, effective settings equality across arms, `seq_rm` returning true, `can_shift` true, position extrema matching after each shift, successful appends and artifact read-back.

## Results

**Continuation time.** B (clear + replay survivors) versus C (delete rows in place, shift, 0 survivor decode). Milliseconds-level detail is in the figures' sidecars and the raw bundles.

| Case | Arm | Transition + Q/F, median (min–max) | B/C ratio | Including D/S ingestion | Recomputed survivor tokens, 3 rounds |
|---|---|---:|---:|---:|---:|
| 8k, `n_ctx=8192` | B | 1.9626 s (1.8574–1.9636) | 1.162 (SD 0.017) | 3.8166 s | 1,851 |
| 8k | C | 1.6736 s (1.6307–1.6906) | | 3.5961 s | 0 |
| 16k, `n_ctx=16384` | B | 13.1195 s (12.9297–14.0247) | 5.205 (SD 0.344) | 17.5214 s | 26,427 |
| 16k | C | 2.4840 s (2.4771–2.6299) | | 6.9150 s | 0 |

Including the common ingestion, 8k is B 3.82 s vs C 3.60 s (ratio 1.03, about 3%) and 16k is 17.52 s vs 6.92 s (ratio 2.49). Per-round C removal+shift takes about 0.7–0.8 ms at 8k and 2.2–2.7 ms at 16k; the saving is the survivor tokens B must re-decode, 528/617/706 at 8k and 8,720/8,809/8,898 at 16k per round.

![Timing with dispersion, 8k case: per-round B versus C times, pair totals with and without ingestion, and B/C ratios](files/2026-12-20-kv-deletion-recompute-not-vram/timing_8k.svg)

![Timing with dispersion, 16k case: per-round B versus C times, pair totals with and without ingestion, and B/C ratios](files/2026-12-20-kv-deletion-recompute-not-vram/timing_16k.svg)

**VRAM.** Reserved KV allocation is fixed at context creation and does not change with deletion. Device peak medians differ by about 30–35 MiB between B and C, inside the spread across repetitions.

| Case | KV allocation | Peak device used, median (min–max) | Min free | Floor |
|---|---:|---:|---:|---:|
| 8k | 768 MiB | A 20,334.8; B 20,205.6; C 20,175.4 MiB | 4,241–4,401 MiB | 2,048 MiB free |
| 16k | 1,536 MiB | A 22,006.6; B 21,878.8; C 21,843.8 MiB | 2,524.6–2,754.3 MiB | 2,048 MiB free |

![Aligned small multiples of physical device VRAM against seconds from spawn, 8k case: stacked worker-process VRAM plus non-process residual, three repetitions by three arms, shared 0–24,576 MiB axis](files/2026-12-20-kv-deletion-recompute-not-vram/overview_8k.svg)

![Aligned small multiples of physical device VRAM against seconds from spawn, 16k case: stacked worker-process VRAM plus non-process residual, three repetitions by three arms, shared 0–24,576 MiB axis](files/2026-12-20-kv-deletion-recompute-not-vram/overview_16k.svg)

**Logical occupancy.** Capacity in cells and the runtime's reserved KV are distinct from what the sequence currently occupies. C returns to the same logical occupancy as B after each round; A grows toward the ceiling.

| Case | Arm | Final logical tokens | Final % of capacity | Removed positions |
|---|---|---:|---:|---:|
| 8k | A | 6,923 | 84.5% | none |
| 8k | B/C | 779 | 9.5% | C: 3 × 2,048 |
| 16k | A | 15,115 | 92.3% | none |
| 16k | B/C | 8,971 | 54.8% | C: 3 × 2,048 |

A pilot saturation probe — remove a 2,048-row range starting from 6,923 positions, shift, then append 3,000 tokens — reached 7,875 logical positions, past the original 6,923, and the append succeeded. That demonstrates logical continuation into the reclaimed logical space; it does not show that a particular physical KV cell was overwritten.

![Context capacity versus logical occupancy, 8k case: one panel per arm, capacity 8192 cells, final and peak logical positions, recompute and removal accounting](files/2026-12-20-kv-deletion-recompute-not-vram/capacity_occupancy_8k.svg)

![Context capacity versus logical occupancy, 16k case: one panel per arm, capacity 16384 cells, final and peak logical positions, recompute and removal accounting](files/2026-12-20-kv-deletion-recompute-not-vram/capacity_occupancy_16k.svg)

**Output differences (diagnostic, not a quality gate).** At each round boundary a separate 64-token greedy continuation is generated. B and C agree exactly in all three repetitions at round 2 and round 3 (64/64 tokens, matching-prefix mean log-prob difference ≤ 0.0026), and differ at the very first token in every round-1 pair. That is direct output evidence that the shifted survivors and the recomputed survivors are not numerically identical in the first context they enter.

## What the numbers mean

**Cache surgery buys recomputation time, and the size of the gain depends on how much survivor text would otherwise be replayed.** At 8k the retained prefix is short (about 512 tokens before the round's own additions), so C saves only 0.27 s of a 1.96 s phase; across a whole round including ingestion the difference is about 3%. At 16k the retained prefix is 8,704 tokens, replaying it costs 10.5 s a round, and the ratio reaches 5.2×. The saving is roughly linear in surviving-prefix length and deletion frequency, while C's own cost — remove and shift — is sub-millisecond to a few milliseconds.

**If the goal is memory, this does not help.** The KV allocation is reserved when the context is created: 768 MiB for 8k cells and 1,536 MiB for 16k cells at F16, 48 layers. Deleting rows changes which logical positions are live; it does not return a byte to the device or raise the context ceiling. An agent that wants a longer context or lower VRAM must get it by configuring a smaller `n_ctx` or a different cache type, not by deletion. What deletion can buy is fitting more *rounds* of work into a fixed reservation before the limit is hit — the logical-position reuse demonstrated by the saturation probe.

**Deletion is not erasure, and C is not semantically B.** C's survivors were computed while D_r was present and then K-shifted; B's survivors were computed without D_r. Equal token IDs and positions do not make equal KV tensors, logits or behaviour. The diagnostic continuations agree at rounds 2 and 3 but diverge at token 0 in round 1, so a quality-sensitive use needs its own task-quality evaluation rather than an assumption of equivalence. True erasure, including guaranteed removal of content from hidden state, is not offered by this mechanism.

**The decision for this lab.** On the RTX 3090 + llama.cpp stack, in-place KV deletion is justified as a recomputation-time optimisation where the API supports it (`seq_rm` returning true and `can_shift`), with a recompute fallback. It is not justified as a VRAM-saving mechanism.

## What this does not settle

- **One model, one card, one runtime.** Qwen3-Coder-30B-A3B at Q4_K medium on an RTX 3090 with F16 KV and llama.cpp `56354d96`. Quantized KV caches, other models, other engines, or longer capacity ceilings are untested.
- **Three repetitions, descriptive only.** N=3 balanced pairs per case with no precision or significance claim, and the 16k case changes both capacity and retained-prefix length. Do not read 8k → 16k as a pure capacity effect.
- **Synthetic workload.** Three 2,048-token tool-like documents with fixed 64-token continuations and fixed summaries; not measured agent traffic, a production summariser, or a long-horizon task-quality evaluation. Only three rounds.
- **Physical cell reuse is unverified.** llama.cpp exposes `seq_pos_min/max`, `seq_rm`'s return and `can_shift`, but no live-cell counter, interior occupancy or token identity. The logical-reuse result and the extrema checks are bounded evidence, not per-cell proof. `seq_rm` returning true does not prove every interior cell was removed.
- **Output equivalence is not claimed.** The 64-token diagnostic shows immediate divergence in round 1 and agreement in rounds 2–3; this is neither a proof of equivalence nor a quality measure.
- **Middle contiguous ranges only.** Fragmentation from scattered deletions, multiple sequences, non-contiguous removal and failure behaviour were not exercised.

## Cost

- **Calendar time from the ask:** the measurement request was filed on 19 December 2026 (18:21 UTC), and this report goes out on 20 December 2026, about one calendar day. The active build — protocol, pilot, 8k and 16k repetitions, graphs — ran from 18:21 UTC to about 20:00 UTC on 19 December 2026, roughly 1.7 hours.
- **Compute time:** the 8k repeated arms ran in one 14 m 55 s Concourse build (9 GPU tasks, one arm per gpu-lock hold) and the 16k arms in one 18 m 19 s build (9 GPU tasks); the pilot was a separate build. Each arm is a fresh process: about 4 s model load, plus a one-time ~11 s model SHA-256 check, excluded from the steady-state timings. The pilot's measurements set the schedule; no runtime was assumed before it ran.
- **Speedup as a ratio:** at 16k, 13.12 s of replay replaced by 2.48 s of work, a 5.2× reduction in the post-ingestion phase; at the whole-round level including common ingestion, 17.52 s → 6.92 s (2.5×).
- **Peak memory against capacity:** 22,051 MiB of 24,576 MiB on the RTX 3090 (~90%), with 2,525 MiB minimum sampled free against a 2,048 MiB floor. That was the 16k growth reference; the floor was judged a conservative observed condition, not a safety guarantee.
- **Failed builds:** the first 8k arms build (7417648) ran all 9 arms successfully but failed its final gate check because the analysis counted the 512 warmup decode tokens as steady-state; fixed and re-analysed CPU-only with no GPU re-run. The first re-analysis put failed on a truncated S3 option scalar and was fixed; the 8k result comes from the corrected CPU re-analysis and the raw arms from the original GPU build. The 16k build passed on its first attempt.

## Files

- [Decision report](files/2026-12-20-kv-deletion-recompute-not-vram/DECISION_REPORT.md) with the full tables, caveats and graph index; [measurement report](files/2026-12-20-kv-deletion-recompute-not-vram/MEASUREMENT_REPORT.md); per-case [8k report](files/2026-12-20-kv-deletion-recompute-not-vram/measure-8k-report.md) and [16k report](files/2026-12-20-kv-deletion-recompute-not-vram/measure-16k-report.md).
- [Protocol](files/2026-12-20-kv-deletion-recompute-not-vram/PROTOCOL.md), [measurement plan](files/2026-12-20-kv-deletion-recompute-not-vram/measure-plan.json), and the [graph generator](files/2026-12-20-kv-deletion-recompute-not-vram/report_graphs.py); its 1,055 graph-to-raw checks are in the [reconciliation JSON](files/2026-12-20-kv-deletion-recompute-not-vram/report_graph_reconciliation.json).
- Raw per-arm results: [8k](files/2026-12-20-kv-deletion-recompute-not-vram/measure-8k-results.json.gz) and [16k](files/2026-12-20-kv-deletion-recompute-not-vram/measure-16k-results.json.gz) (gzipped JSON), with gate files [8k](files/2026-12-20-kv-deletion-recompute-not-vram/measure-8k-gate.json) and [16k](files/2026-12-20-kv-deletion-recompute-not-vram/measure-16k-gate.json).
- Figures: [timing 8k](files/2026-12-20-kv-deletion-recompute-not-vram/timing_8k.svg), [timing 16k](files/2026-12-20-kv-deletion-recompute-not-vram/timing_16k.svg), [VRAM overview 8k](files/2026-12-20-kv-deletion-recompute-not-vram/overview_8k.svg), [VRAM overview 16k](files/2026-12-20-kv-deletion-recompute-not-vram/overview_16k.svg), [capacity vs occupancy 8k](files/2026-12-20-kv-deletion-recompute-not-vram/capacity_occupancy_8k.svg), [capacity vs occupancy 16k](files/2026-12-20-kv-deletion-recompute-not-vram/capacity_occupancy_16k.svg).
- Source: [gavmor/genops-pipeline at commit `0f810d7`](https://github.com/gavmor/genops-pipeline/tree/0f810d7/experiments/kv-reuse) (private), path `experiments/kv-reuse/`; the Concourse pipeline generator is [staged alongside](files/2026-12-20-kv-deletion-recompute-not-vram/gen_measure_pipeline.py). Raw arm bundles and summaries are retained in S3 (`s3://blades68-crew-groups/kvdel-reuse/measure/`).
- Builds: [8k arms](https://tower-1.tail4e3622.ts.net:8443/teams/main/pipelines/kvdel-reuse-measure/jobs/measure-8k/builds/1), [16k arms](https://tower-1.tail4e3622.ts.net:8443/teams/main/pipelines/kvdel-reuse-measure/jobs/measure-16k/builds/1).
