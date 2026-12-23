# Qwen3-Next-80B-A3B Q4_K_M: chonk.cpp vs llama.cpp vs Ollama on one RTX 3090

Pre-registered before any number exists. Pipeline: `concourse/qwen3next-engine-ab-pipeline.yml`
(one job, holds `gpu-lock`, S3 egress with read-back). Drivers: `experiments/chonk-95b/ci/`.

## Question

chonk.cpp was built for one model (NemoChonk-95B). Is it worth running instead of what this
lab already runs, on a different 48 GB mixture-of-experts model that does not fit in 24 GB of
VRAM but does fit in host RAM?

## Model and weights

`unsloth/Qwen3-Next-80B-A3B-Instruct-GGUF`, revision `6688872b7a4e5eb8a121ceea08009530a024ba1d`,
`Qwen3-Next-80B-A3B-Instruct-Q4_K_M.gguf`, 48,506,100,512 bytes, SHA-256
`f73551b55e3796526c37772c96227151fa11af328802b8f9865d635104e280fd`.

One copy, in Ollama's own blob store (`ollama pull hf.co/unsloth/...:Q4_K_M`); the blob name is
the file's SHA-256. GPU tasks read it read-only at `/ollama/blobs/sha256-<digest>`. No staging.

## Arms

| Arm | What runs |
|---|---|
| `chonk` | chonk.cpp `9166d3c` through its own launcher, RAM check enforced |
| `chonk-prefetch` | the same, plus `--experimental-prefetch` (off by default outside NemoChonk) |
| `stock` | llama.cpp `80ca635e`, the identical launcher command line (so `-cmoe --moe-cache-fit`), binary swapped |
| `ollama` | the shared daemon as configured (flash attention on, `q8_0` KV cache), `num_ctx` set per request |

No draft model on any arm. 32,768 context. 128 output tokens, temperature 0, seed 35028.
Ollama has no per-request prompt-cache switch, so each Ollama request carries a distinct
`[run N]` first line; its token count is recorded as measured.

Order is ABCD DCBA (two loads of each arm), three requests per prompt per load. Five prompts
(diverse 4K/14K/31K, repeated-structure 14K/31K) built from this repo's `docs/` and counted with
the first server's tokenizer, committed exactly as sent.

## Hypotheses and decision rule

- **H1.** chonk without prefetch is within the repeatability floor of stock on decode and
  prefill (the project's own README reports about +5% on a different Qwen MoE).
- **H2.** `chonk-prefetch` beats stock by more than the floor and by at least 1.10x on decode.
- **H3.** Ollama decodes at 0.67x stock or slower (layer-wise offload against expert caching).
- Floor = the larger gap between two loads of the same arm. A ratio inside the floor is a null.
  A real effect below 1.10x is reported as small.
- If Ollama cannot load the model under the host guard, that is the result for that arm.

## Guards

Launcher RAM check always on (never `--skip-ram-check`). The smoke driver's watchdog (swap rate
64 MiB/s, MemAvailable 6 GiB, swap-free 4 GiB, PSI) covers every arm; for Ollama a trip cancels
the load and unloads the model. The Ollama daemon is never restarted or reconfigured. The run
refuses to start if free VRAM is under 20 GB or another Ollama model is resident.

### Amendment 1 (after run 1, before any comparison number)

Run 1 (build 7417729) stopped 5 of 8 loads on the 64 MiB/s swap-rate check while MemAvailable
stayed >= 10.7 GiB, the swapped total was 0-940 MiB, and peak memory-pressure stall was 9.7-52
(limit 70). The one load that passed had more pressure than three that failed, so the rate check
was not separating harmless bursts from thrash on this rig (`results-run1-guard-aborts/`).
Approved by Gavin (option A): **during LOAD only**, the swap-rate checks are off
(`SWAP_RATE_EXEMPT_LOAD=1`). Still on during load: MemAvailable 6 GiB floor, swap-free 4 GiB
floor, 4 GiB swap-out and 2 GiB swap-in totals per attempt, PSI limit 70. While serving, every
check stays on. The cost: a load may swap a few GiB of other processes' idle pages in a burst.

## What this does not decide

Output quality (engines can diverge in text), other models, other quantizations, concurrent
serving, and energy are out of scope.
