# Respan v0.4.0 and GoModel v0.2.15 pass OpenAI-only gateway fidelity, failover, and omp integration over Strata; TensorZero fails Stage 1

*Status: complete. Under an OpenAI-only `/v1/chat/completions` gate over Strata v0.1.94 (Qwen4-35B-A3B UD-Q4_K_M + DFlash2) and Ollama on one RTX 3090, `respan-gateway v0.4.0` ranks #1 with zero JSON mutations and `-2.35 ms` 4K TTFT overhead, `GoModel v0.2.15` ranks #2 with additive-only metadata injections, and `TensorZero 2026.6.0` is dropped at Stage 1 for dropping `reasoning_content` and stripping `cache_prompt`.*

## The question

Under a strict dual-API lossless-passthrough gate, [the prior bake-off](https://www.gavmor.com/regular-labs/2026-12-25-gateway-bakeoff-strata-ollama.html) eliminates all three candidate gateways (`respan-gateway v0.4.0`, `GoModel v0.2.15`, and `TensorZero 2026.6.0`) because `/v1/messages` translation drops Anthropic thinking-block signatures and prompt-cache fields. When Strata inference parameters live on the backend (`strata serve`) and the gateway only needs to act as an OpenAI `/v1/chat/completions` pipe for `omp` and Hermes, which candidate passes OpenAI-only fidelity, automatic Strata-to-Ollama failover, and live `omp` tool-calling and reasoning-effort integration within the direct-Strata repeatability floor?

## Method

**Pinned artifacts.** No source is compiled:

- **respan-gateway:** `v0.4.0` (2026-12-21, Apache-2.0, Rust), `respan-gateway-v0.4.0-x86_64-unknown-linux-gnu.tar.gz` (10,691,555 bytes, SHA-256 `076701553b2b0b39bd3c0bf6922c096c434b57f8571f2b8a80d781ec82612317`); 3-line / 83-byte TOML config (9 lines for failover).
- **GoModel:** `v0.2.15` (2026-12-23, MIT, Go), `gomodel_0.2.15_linux_amd64.tar.gz` (20,514,691 bytes, SHA-256 `1b9cf5bdf89b7da19ddb2ce1ceffe21936e5f462bac67b8a6f12641fd37496aa`); 7-line / 128-byte YAML config (20 lines for failover).
- **TensorZero Gateway:** `2026.6.0` (2026-06-04, Apache-2.0, Rust), `/usr/local/bin/gateway` (SHA-256 `6c7362dea23f70224def392e6ac6eefe933b2e51ed1c1390a306c4fc0e516bf5`) extracted from `tensorzero/gateway@sha256:c939db4f…` (~348 MB uncompressed); 12-line / 261-byte TOML config with ClickHouse, Postgres, and Valkey disabled.
- **Backends:** Strata (`strata-q4-lite-0.1.94`, SHA-256 `80857f30…`) serving `Qwen4-35B-A3B` UD-Q4_K_M with DFlash2 drafter (`af02d7e3…`) at 32,768 context; Ollama failover backend serving `hf.co/unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_M` (`b0e667e764df`, 35 GB).

**Four-stage gate (all model-loading jobs under `gpu-lock` in Concourse):**

1. **Stage 1 (OpenAI-only fidelity + 4K/14K/31K overhead):** Concourse `qwen4-gateway-fidelity/engine-ab #4` (build `7417854`, ABCCBA schedule, `n=6` per cell) tests Respan and GoModel on `/v1/chat/completions`; Concourse `qwen4-tensorzero-fidelity/engine-ab #4` (build `7417869`, `n=3` per cell) tests TensorZero on `POST /openai/v1/chat/completions`. Checks `(a)` streaming + usage, `(b)` `reasoning_content`, `(c1)` OpenAI tool calls, `(d)` `finish_reason` + token counts, `(e)` 64K prompt, and `(f)` client abort freeing the backend slot. Dropping or corrupting `reasoning_content`, tool calls, or request parameters (`cache_prompt: false`) is a FAIL; harmless additive metadata is recorded and ranked. The overhead null is the direct-Strata load-to-load repeatability floor (`8.03%` decode, `1.82%` prefill).
2. **Stage 3 (Strata ↔ Ollama failover, `qwen4-gateway-stage3/stage3-failover #7`):** For each Stage-1 survivor, verify `(a)` stopping Strata (`connection refused`) fails over to Ollama, `(b)` Strata returning `503` (`min_free_vram_mib=99999` after unload) fails over to Ollama, and `(c)` restarting Strata restores routing to Strata without restarting the gateway.
3. **Stage 4 (`omp v19.8.4` integration, `qwen4-gateway-stage4/stage4-omp #4`):** Run live `omp` against each Stage-3 survivor via a transparent recording proxy for `bash` tool calling (`STAGE4_BASH_OK_42`, `rc=0`) and reasoning-effort passthrough (`low`, `medium`, `high`).

**Decision rule:** Rank all Stage-4 survivors by (1) fewest JSON mutations/rewrites, (2) lowest latency/throughput overhead, (3) simplest operations, and (4) license/release cadence. If zero survive, clients connect directly.

## Results

**Gate outcomes across all stages:**

| Stage / Metric | `respan-gateway v0.4.0` (#1) | `GoModel v0.2.15` (#2) | `TensorZero 2026.6.0` (Dropped) |
| :--- | :--- | :--- | :--- |
| **Stage 1: OpenAI fidelity (`a, b, c1, d, e, f`)** | **PASS 6/6** — zero JSON field mutations (SSE `Content-Type` strips `; charset=utf-8`) | **PASS 6/6 (additive)** — injects `"provider":"vllm"` + 6 zeroed `usage.*_tokens_details` subfields | **FAIL (DROPPED)** — drops `reasoning_content` / `delta.reasoning_content`, strips `cache_prompt: false`, drops `timings` |
| **Stage 1: 4K TTFT delta vs direct Strata** | `-2.35 ms` (`1090.65` vs `1093.0 ms`) | `+7.25 ms` (`1100.25` vs `1093.0 ms`) | `-134 ms` wall (`stream=False`; `stream_ttft_4k` confounded by stripped `cache_prompt`) |
| **Stage 1: Decode ratio (`4K–31K`)** | `0.974–1.136×` (within `8.03%` floor) | `1.001–1.171×` (within `8.03%` floor) | Unreported (`timings` stripped from response) |
| **Stage 3 (a): Strata stopped → Ollama** | **PASS** (`33.274 s` cold start, `22.69 GB` VRAM) | **PASS** (`34.0689 s` cold start, `22.69 GB` VRAM) | — |
| **Stage 3 (b): Strata `503` → Ollama** | **PASS** (`32.6071 s` cold start) | **PASS** (`34.9878 s` cold start; logs upstream `503`) | — |
| **Stage 3 (c): Auto-recovery to Strata** | **PASS** (`0.3089 s`, `33.015 s` cold start, no restart) | **PASS** (`0.2957 s`, `32.016 s` cold start, no restart) | — |
| **Stage 4: `omp` `bash` tool call** | **PASS** (`rc=0`, `3.471 s`, 2 requests) | **PASS** (`rc=0`, `12.435 s`, 2 requests) | — |
| **Stage 4: `omp` effort (`low`/`med`/`high`)** | **PASS** (`2.027 s` / `1.882 s` / `1.086 s`; `67`/`79`/`74` reasoning tokens) | **PASS** (`1.782 s` / `2.131 s` / `1.601 s`; `12`/`59`/`170` reasoning tokens) | — |

**Verbatim failure evidence for TensorZero `2026.6.0` (build `7417869`):**

- **Dropped/rewritten reasoning:** `choices[].message.reasoning_content` and `choices[].delta.reasoning_content` are removed and rewritten into proprietary `tensorzero_extra_content` (`type: "thought"`, `provider_type`, `insert_index`, `text`).
- **Dropped usage/telemetry fields:** `usage.completion_tokens_details` (`reasoning_tokens`), `usage.service_tier`, and `timings` are stripped; `bench_driver` exits with `RuntimeError: DFlash2 accepted no drafts or acceptance was not reported` (Strata `/metrics` confirms `2501` offered / `1989` accepted).
- **Request mutation:** `cache_prompt: false` is stripped from outbound requests, causing `cached_tokens=69` in `a_stream_usage` (vs `0` direct) and `cached_tokens=4214` in `stream_ttft_4k` (vs `0` direct).
- **Response mutations:** `model` is rewritten from `"qwen3.8-flash-next"` to `"tensorzero::model_name::strata"`, while `episode_id`, `system_fingerprint`, `service_tier: null`, and `usage.tensorzero_cost: null` are injected. `a_stream_usage` shifts `finish_reason` (`direct='length'` vs `via='stop'`), `completion_tokens` (`64` vs `29`), and chunk count (`67` vs `27`).

## Ranking and operational trade-offs

**#1: `respan-gateway v0.4.0`** (`respanai/respan-gateway`, Rust, Apache-2.0, released 2026-12-21) is the primary OpenAI-only gateway in front of Strata and Ollama. It passes all six Stage 1 OpenAI fidelity checks with zero JSON field mutations, adds `-2.35 ms` TTFT at 4K, completes the Stage 4 `omp` bash tool-call test in `3.471 s`, and runs as a single 10.7 MB binary at `13,360 KiB` idle RSS from a 3-line TOML config (9 lines with failover) with no external database or `$HOME` state directory. Its only operational quirk in Stage 3 is that structured request logs record the winning provider (`"provider":"ollama"`) without emitting a separate upstream-`503` warning line.

**#2: `GoModel v0.2.15`** (`ENTERPILOT/GoModel`, Go, MIT, released 2026-12-23) is a capable backup that passes all Stage 1, Stage 3, and Stage 4 functional gates and logs upstream `503` errors explicitly during failover. It ranks second because it mutates `/v1/chat/completions` responses by injecting `"provider":"vllm"` (inaccurate for Strata) and six zeroed `usage.*_tokens_details` subfields, runs heavier (`49,412 KiB` RSS, 20-line YAML failover config, `12.435 s` on the Stage 4 `omp` bash test), and writes SQLite/cache state under `$HOME/.local/share/gomodel` and `$HOME/.cache/gomodel`.

**Dropped: `TensorZero 2026.6.0`** (`tensorzero/tensorzero`, Rust, Apache-2.0, released 2026-06-04) is unsuitable as a transparent OpenAI pipe for Strata or `omp`: it requires `/openai/v1/chat/completions` instead of `/v1/chat/completions`, strips `cache_prompt: false` and `reasoning_content`, and rewrites model identifiers and usage structures.

## What this does not settle

- **Anthropic `/v1/messages` clients.** Neither Respan nor GoModel passes lossless `/v1/messages` passthrough (both fail `c2_messages_tool_use` in build `7417854`); clients requiring `/v1/messages` must still connect directly to Strata.
- **Multi-client concurrency and per-process RSS under load.** Stages 1–4 test single-client sequential and `omp` agent traffic, not high-concurrency gateway memory or CPU scaling.
- **VRAM lifecycle management.** Neither gateway unloads Strata or Ollama on idle or coordinates `gpu-lock`; engine lifecycle and VRAM guards remain backend responsibilities.
- **Methodological errata (post-publication review — do not deploy without resolving):**
  - **Noise-floor & variance over-interpretation:** Against the `1.82%` prefill repeatability floor (`±19.89 ms` at `1,093 ms` 4K TTFT), Respan's `-2.35 ms` and GoModel's `+7.25 ms` deltas sit well inside prefill noise, and the `8.96 s` Stage 4 `omp` bash gap (`3.471 s` vs `12.435 s`) is an unreplicated single-run generation swing rather than proxy overhead. Stage 1 decode ratios (`1.136×` / `1.171×`) also exceed the symmetric `±8.03%` floor (`0.9197×–1.0803×`), reflecting unmodeled DFlash2/GPU variance rather than HTTP proxy speedup.
  - **Stage 3(c) VRAM livelock & 4K context risk:** Stage 3 manually cleared Ollama before testing Strata recovery (`33.0 s`). On a live 24 GiB RTX 3090 (`Strata 23.16 GiB + Ollama 21.13 GiB = 44.29 GiB`), Respan auto-recovering while Ollama's default 5-minute `OLLAMA_KEEP_ALIVE` holds VRAM will hit `min_free_vram_mib` 503, bounce back to Ollama, and reset the keep-alive timer indefinitely until idle. Ollama also defaults to `num_ctx=4096` below 24 GiB free VRAM unless `OLLAMA_CONTEXT_LENGTH=32768` is pinned.
  - **Untested live-agent & failover paths:** Multi-turn `omp` `reasoning_content` replay (Respan's `openai-chat` IR drops past-turn reasoning), **Hermes Agent** (`extra_body["reasoning"]`), and Stage 1/4 on the **Ollama failover leg** (which emits `message.reasoning`, ignores replayed `reasoning_content`, and lacks `tool_choice` support) were not tested.
  - **Archive & abstraction note:** `tensorzero/tensorzero` was archived read-only on June 12, 2026 (unmaintained). Because both Strata and Ollama natively expose `/v1/chat/completions` and `/v1/messages` and Ollama supports `ollama cp` model aliasing, a plain L7 reverse proxy (`nginx`/`Caddy`) + `OLLAMA_KEEP_ALIVE=0` or `llama-swap` is being evaluated in a follow-up alongside GoModel (`RETRY_MAX_RETRIES=0`, circuit breakers, `/metrics`).
- **Retained assets.** `/mnt/DataLinux/data/strata-work` and Ollama `hf.co/unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_M` remain intact on disk.

## Cost

- **Compute time:** `794.3 s` (build `7417854`, Respan/GoModel Stage 1 + overhead), `~14 min` (build `7417869`, TensorZero Stage 1), `~48 min` (Stage 3 `stage3-failover #7` including 6 engine cold starts at `31–35 s` each and earlier profile-fix builds), and `~5 min` (Stage 4 `stage4-omp #4`).
- **Peak memory:** `23.16 GiB / 96.5%` of the 24 GB RTX 3090 during Strata DFlash2 runs; `22.69 GB` (`22,690,345,777 B`) under Ollama failover.
- **Calendar time:** ~1.9 hours from the OpenAI-only bake-off ask (25 December 2026, 21:47 PST) to publication (25 December 2026, 23:38 PST).
- **Failed / retried builds:** `qwen4-tensorzero-fidelity/engine-ab #1–#3` hit a transient `gpu-lock` git SSH error before `#4` (`7417869`) succeeded; `qwen4-gateway-stage3/stage3-failover #1–#6` iterated on `min_free_vram_mib` profile passing and explicit Strata `/unload` before `#7` passed cleanly; `qwen4-gateway-stage4/stage4-omp #1–#3` fixed unversioned MinIO `s3` regexp matching and `gpu-lock` retry attempts before `#4` passed cleanly.

## Files

- Stage 1 Respan/GoModel summary JSON: [`build-7417854-analysis.json`](files/2026-12-25-gateway-bakeoff-openai-only-strata-ollama/build-7417854-analysis.json)
- Stage 1 TensorZero summary JSON: [`tensorzero-stage1-analysis.json`](files/2026-12-25-gateway-bakeoff-openai-only-strata-ollama/tensorzero-stage1-analysis.json)
- Stage 3 failover results JSON: [`stage3_results.json`](files/2026-12-25-gateway-bakeoff-openai-only-strata-ollama/stage3_results.json)
- Stage 4 `omp` integration results JSON: [`stage4_results.json`](files/2026-12-25-gateway-bakeoff-openai-only-strata-ollama/stage4_results.json)
- Prior strict-passthrough report: [None of GoModel, Respan, or TensorZero passes lossless gateway passthrough in front of Strata; go direct](https://www.gavmor.com/regular-labs/2026-12-25-gateway-bakeoff-strata-ollama.html)
- Experiment repo verdict & raw captures: `experiments/gateway-bakeoff/VERDICT.md`, `experiments/qwen3next-engine-ab/results-qwen4-{tensorzero,stage3,stage4}/` in `gavmor/comfyui-workflows` (`wt/t_56c0d74a`)
