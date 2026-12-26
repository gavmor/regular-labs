# None of GoModel, Respan, or TensorZero passes lossless gateway passthrough in front of Strata; go direct

*Status: complete. Three gateways tested against pinned Strata v0.1.94 (Qwen4-35B-A3B UD-Q4_K_M + DFlash2, 32,768 context) on one RTX 3090 and CPU-only canned backends: GoModel v0.2.15 and respan-gateway v0.4.0 both fail Stage 1 `/v1/messages` passthrough fidelity, and reserve TensorZero 2026.6.0 fails Stage 0 route checks with HTTP 404.*

## The question

Can a generic local LLM gateway sit in front of Strata and Ollama on a single RTX 3090 so clients (`omp`, Hermes, benchmark scripts) hold one stable endpoint without mutating payloads? Three candidates are evaluated: `ENTERPILOT/GoModel` (`v0.2.15`, Go, MIT), `respanai/respan-gateway` (`v0.4.0`, Rust, Apache-2.0), and reserve `tensorzero/tensorzero` (`2026.6.0`, Rust, Apache-2.0).

The pre-registered decision rule gates each candidate sequentially:

- **Stage 0 (CPU-only smoke):** Start cleanly in one attempt from a pinned release artifact with a minimal documented config against a canned OpenAI-compatible backend, and serve both `POST /v1/chat/completions` and Anthropic `POST /v1/messages`.
- **Stage 1 (passthrough fidelity, `gpu-lock`):** Identical requests direct to Strata and through the gateway must agree on parsed fields across `(a)` streaming chunks with usage, `(b)` `reasoning_content` / thinking blocks, `(c1)` OpenAI tool calls and `(c2)` `/v1/messages` `tool_use` round trips, `(d)` `finish_reason` and token counts, `(e)` a 64K-token prompt, and `(f)` client abort freeing the backend slot. Any dropped, renamed, buffered, or unrequestedly rewritten field is a FAIL.
- **Stage 2–4 (overhead, failover, `omp` integration):** Only gateways passing Stage 1 proceed; if both primary candidates fail a gate, the reserve TensorZero runs through the cheapest applicable gates first. If zero candidates pass, clients talk directly to the engine.

## Method

**Pinned artifacts.** No source is compiled:

- **GoModel:** `v0.2.15` (2026-12-23), `gomodel_0.2.15_linux_amd64.tar.gz` (20,514,691 bytes), SHA-256 `1b9cf5bdf89b7da19ddb2ce1ceffe21936e5f462bac67b8a6f12641fd37496aa`; 7-line, 128-byte YAML config.
- **respan-gateway:** `v0.4.0` (2026-12-21), `respan-gateway-v0.4.0-x86_64-unknown-linux-gnu.tar.gz` (10,691,555 bytes), SHA-256 `076701553b2b0b39bd3c0bf6922c096c434b57f8571f2b8a80d781ec82612317`; 3-line, 83-byte TOML config.
- **TensorZero Gateway (reserve):** `2026.6.0` (2026-06-04), `tensorzero/gateway@sha256:c939db4f27e41aa3a37a87909430a0c8f898f9c952f402dcbdc17e1708597bcb` (~91.4 MiB compressed, ~348 MiB uncompressed; extracted `/usr/local/bin/gateway` SHA-256 `6c7362dea23f70224def392e6ac6eefe933b2e51ed1c1390a306c4fc0e516bf5`); 12-line, 261-byte TOML config with ClickHouse, Postgres, and Valkey observability disabled.
- **Strata backend:** `strata-q4-lite-0.1.94-linux-x86_64-cuda-cuda13.tar.gz` (SHA-256 `80857f3009a51ae515d605a5e7c7d200246c5d2b5669547b8d017c656a12c324`) serving `Qwen4-35B-A3B` UD-Q4_K_M with DFlash2 drafter (`af02d7e35c0f6f48124096cd695a823e15ae10e3c3770e63493dc8475ab946c3`) at 32,768 context.

**Stage 1 & overhead design.** Concourse pipeline `qwen4-gateway-fidelity`, job `engine-ab`, build `#4` (ID `7417854`, holding `gpu-lock`, S3 artifact `qwen4-gateway-ab-20261226T035804Z-b0.tar.gz` sha256 `cddcbb74…`) runs an ABCCBA schedule across `strata-dflash2` (direct baseline, stages `s1`, `s6`), `gomodel-strata` (`s2`, `s5`), and `respan-strata` (`s3`, `s4`). Each load runs the five committed prompts (`4K`, `14K`, `31K`, 3 reps each = 6 per arm per prompt) with distinct first-line nonces, followed by the six fidelity checks (`a`–`f`) comparing direct Strata payloads against gateway-proxied payloads. The null for overhead is the direct arm's load-to-load repeatability floor (`|L1 − L2| / min` via `bench_floor.py`).

## Results

**Gate outcomes.** Neither primary candidate clears Stage 1, and reserve TensorZero fails Stage 0:

| Gate | GoModel `v0.2.15` | respan-gateway `v0.4.0` | TensorZero `2026.6.0` |
| :--- | :--- | :--- | :--- |
| Stage 0: CPU smoke | **PASS (qualified)** (116.9 ms, 49,412 KiB RSS; default container cache paths outside trap) | **PASS** (115 ms poll-limited, 13,360 KiB RSS) | **FAIL** (`POST /v1/messages` → `404`; `POST /v1/chat/completions` → `404`) |
| Stage 1 (a) Stream + usage | **PASS** (strips `; charset=utf-8` on SSE header) | **PASS** (strips `; charset=utf-8` on SSE header) | — |
| Stage 1 (b) `reasoning_content` | **FAIL** (injects `"provider":"vllm"` + 6 `usage.*_tokens_details` keys) | **PASS** (zero JSON mutations) | — |
| Stage 1 (c1) OpenAI tool-call | **FAIL** (injects `"provider":"vllm"` + 6 `usage.*_tokens_details` keys) | **PASS** (zero JSON mutations) | — |
| Stage 1 (c2) `/v1/messages` `tool_use` | **FAIL** (`signature` → `""`; drops `cache_creation_input_tokens`, `service_tier`; rewrites `input_tokens`) | **FAIL** (drops `signature`, `cache_creation_input_tokens`, `service_tier`; rewrites `input_tokens`; injects `output_tokens_details`) | — |
| Stage 1 (d) `finish_reason` / tokens | **FAIL** (same `/v1/chat/completions` injection) | **PASS** (zero JSON mutations) | — |
| Stage 1 (e) 64K prompt | **FAIL** (same `/v1/chat/completions` injection) | **PASS** (zero JSON mutations) | — |
| Stage 1 (f) Abort frees slot | **PASS** (`live.state == "idle"`, `finish == "disconnect"`) | **PASS** (`live.state == "idle"`, `finish == "disconnect"`) | — |
| Stages 2–4 | **NOT RUN** (gated behind Stage 1) | **NOT RUN** (gated behind Stage 1) | — |

**Verbatim failure evidence:**

- **GoModel `/v1/chat/completions` (`c1_tool_call`):** injects `"provider":"vllm"` (factually wrong for Strata) and six zeroed usage subfields (`"completion_tokens_details":{"reasoning_tokens":17,"audio_tokens":0,"accepted_prediction_tokens":0,"rejected_prediction_tokens":0}`, `"prompt_tokens_details":{"cached_tokens":0,"audio_tokens":0,"text_tokens":0,"image_tokens":0}`).
- **GoModel `/v1/messages` (`c2_messages_tool_use`):** direct `"signature": "strata"` becomes `"signature":""`; `"service_tier": "standard"` and `"cache_creation_input_tokens": 3` are dropped; `"input_tokens": 1` is rewritten to `"input_tokens":4`.
- **Respan `/v1/messages` (`c2_messages_tool_use`):** `"signature": "strata"`, `"service_tier": "standard"`, and `"cache_creation_input_tokens": 3` are dropped; `"input_tokens": 1` is rewritten to `"input_tokens":4`; `"output_tokens_details":{"thinking_tokens":17}` is injected.
- **TensorZero Stage 0:** `POST /v1/messages` and `POST /v1/chat/completions` both return HTTP `404` (`{"error":"Route not found: POST /v1/messages"}` and `{"error":"Route not found: POST /v1/chat/completions"}`). Only `POST /openai/v1/chat/completions` returns `200`, injecting `episode_id`, `system_fingerprint`, `service_tier`, and `usage.tensorzero_cost: null`.

**Overhead against the repeatability floor (build `7417854`, `n=6` per cell):** The baseline `strata-dflash2` load-to-load floor is **8.03%** decode (at 4K) and **1.82%** prefill. Across all five prompts (`4K`–`31K`), decode medians are `208.40–234.05 tok/s` direct, `211.50–250.80 tok/s` (`1.001–1.171×`) via GoModel, and `203.00–243.25 tok/s` (`0.974–1.136×`) via Respan; every comparison overlaps within the repeatability floor (`decode_effect: False`). Median TTFT at 4K (`P1-diverse-4k`) is `1093.0 ms` direct, `1100.25 ms` via GoModel (`+7.25 ms`), and `1090.65 ms` via Respan (`-2.35 ms`), both within the `<= 25 ms` gate.

## Why no gateway wins, and the OpenAI-only fallback

Under the pre-registered dual-API gate, **no gateway earns the slot**: clients (`omp`, Hermes, experiments) should talk directly to Strata and Ollama. Both primary gateways treat `/v1/messages` as a lossy translation layer over OpenAI-shaped responses rather than a lossless passthrough, dropping Anthropic thinking-block `signature` and prompt-cache accounting fields, while TensorZero does not expose `/v1/messages` or root `/v1/chat/completions` at all.

If `/v1/messages` compatibility is waived and only OpenAI `/v1/chat/completions` is required, **respan-gateway `v0.4.0`** is the clean fallback: it passed all six OpenAI-side checks with zero JSON field mutations, added `-2.35 ms` TTFT at 4K, and runs as a single 10.7 MB Rust binary at `13,360 KiB` idle RSS with a 3-line config and no external database.

## What this does not settle

- **Failover and `omp` integration.** Stages 3 (Strata → Ollama failover) and 4 (`omp -p` tool-call smoke) did not run because Stage 1 eliminated both primary candidates.
- **Per-process gateway CPU and RSS under load.** Build `7417854` recorded device-wide memory (`peak_rss_gib` `0.18–0.20 GiB`), not isolated per-gateway RSS/CPU under concurrent requests.
- **VRAM and engine lifecycle management.** Even a passing gateway does not manage GPU memory or load/unload Strata and Ollama on a single 3090; idle-unload and `gpu-lock` coordination are separate.
- **Retained assets.** The Strata DFlash2 files (`/mnt/DataLinux/data/strata-work`) and the Ollama model (`hf.co/unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_M`) remain on disk intentionally for follow-up work.

## Cost

- **Compute time:** `794.3 s` (~13.2 minutes) for Concourse build `7417854` (6 engine loads, 120 timed prompt requests + 48 fidelity checks), plus ~1 minute for CPU-only Stage 0 runs (`7417803`, Respan, and TensorZero).
- **Peak memory:** `23.16 GiB / 96.5%` of the 24 GB RTX 3090 (`samples.jsonl`).
- **Calendar time:** ~4.5 hours from the original ask (25 December 2026, 15:41 PST) to publication (20:11 PST).
- **Failed / invalidated builds:** Concourse build `7417802` (GoModel Stage 0) failed due to an un-gated backend startup race (`connect: connection refused`) and was superseded by build `7417803`.

## Files

- Build `7417854` summary data: [`build-7417854-analysis.json`](files/2026-12-25-gateway-bakeoff-strata-ollama/build-7417854-analysis.json)
- Concourse pipeline & pinned vars: [`qwen3next-engine-ab-pipeline.yml`](https://github.com/gavmor/comfyui-workflows/blob/exp/qwen3next-engine-ab/concourse/qwen3next-engine-ab-pipeline.yml), [`vars-qwen4-gateways.yml`](https://github.com/gavmor/comfyui-workflows/blob/wt/t_9d47bb3e/experiments/qwen3next-engine-ab/ci/vars-qwen4-gateways.yml)
- Stage 0 configs & results: `experiments/gomodel-stage0/`, `experiments/respan-stage0/`, `experiments/tensorzero-stage0/` in `gavmor/comfyui-workflows`
- Concourse build `7417854` S3 archive: `qwen4-gateway-ab-20261226T035804Z-b0.tar.gz` (SHA-256 `cddcbb74721a80647d916e2d2921fb3587bb3e0bb9c47b305e355817775761e0`)
