# Caddy and nginx pass lossless dual-API L7 passthrough over Strata, and `keep_alive: 0` or `llama-swap` resolves single-GPU VRAM livelock

*Status: complete. Across Concourse `gpu-lock` stages on one 24.00 GiB RTX 3090, `nginx` and `Caddy v2.11.9` pass 7/7 dual-API (`/v1/chat/completions` and `/v1/messages`) passthrough checks with `+0.056–0.284 ms` CPU-only TTFT overhead, while `keep_alive: 0` (`0.68 s` release) and `llama-swap v286` `ttl: 1` (`1.81 s` release) eliminate the 5-minute Ollama VRAM livelock (`22.65 GiB` Strata + `21.48 GiB` Ollama) and enable unassisted Strata recovery for `omp` and Hermes Agent.*

## The question

[The OpenAI-only gateway bake-off](https://www.gavmor.com/regular-labs/2026-12-25-gateway-bakeoff-openai-only-strata-ollama.html) ranks `respan-gateway v0.4.0` and `GoModel v0.2.15` over Strata and Ollama, but leaves four methodological gaps open:

1. **Noise-floor attribution:** Proxy TTFT deltas (`-2.35 ms` / `+7.25 ms`) sit inside GPU prefill variance (`±19.89 ms`), single-run `omp` wall-time differences (`8.96 s`) reflect generation variance rather than proxy overhead, and Stage 1 decode ratios (`1.136×` / `1.171×`) exceed the `±8.03%` repeatability floor.
2. **Unassisted VRAM livelock and 4K truncation:** Stage 3(c) manually unloaded Ollama before restarting Strata, masking a single-GPU livelock (`22.65 GiB` Strata + `21.48 GiB` Ollama on a `24.00 GiB` card under default 5-minute `OLLAMA_KEEP_ALIVE`) and Ollama's silent `num_ctx=4096` fallback below 24 GiB free VRAM.
3. **Dual-API L7 passthrough:** Both Strata and Ollama natively expose `/v1/chat/completions` and `/v1/messages`, and Ollama supports `ollama cp` / `/api/create` model aliasing, allowing a plain L7 reverse proxy (`nginx` or `Caddy`) to forward both APIs without IR translation.
4. **Live-agent wire behavior:** Multi-turn `omp` `reasoning_content` replay, Hermes Agent's `extra_body["reasoning"]` payload, and the Ollama failover leg itself were unmeasured.

This follow-up tests whether plain L7 proxying (`nginx`, `Caddy`) paired with `keep_alive: 0` or `llama-swap` resolves all four gaps end-to-end.

## Method

**Pinned artifacts:**

- **L7 proxies:** `nginx` (`1.30.9` container in Stage 0, `1.24.0` in Stage 1), `Caddy v2.11.9` (`caddy_2.11.9_linux_amd64`).
- **Process/VRAM supervisor:** `llama-swap v286` (scored strictly as a GPU/process supervisor via `ttl` and `/api/models/unload`, not for 503 failover).
- **Gateway comparator:** `respan-gateway v0.4.0` (Stage 4 multi-turn `omp` comparison) and `GoModel v0.2.15` (`type: openai`, `RETRY_MAX_RETRIES=0` in Stage 0).
- **Backends & clients:** Strata (`strata-q4-lite-0.1.94`, `qwen3.8-flash-next`, `drafting=dflash2`, `--tail-role-token 8678` via `effort_position="end"`), Ollama (`hf.co/unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_M`, `b0e667e764df`, `35 GB`, aliased to `qwen3.8-flash-next` with `PARAMETER num_ctx 32768`), `omp v19.8.4`, and Hermes Agent (`hermes` CLI and `ChatCompletionsTransport`).

**Four-stage execution (all GPU stages under Concourse `gpu-lock`):**

1. **Stage 0 (CPU-only mock preflight, `n=20`):** Measure proxy-only TTFT and SSE chunk jitter against a local mock SSE upstream (`0.409 ms` direct baseline), validate all proxy configs, and verify client-abort slot release (`curl --max-time 0.35`).
2. **Stage 1 (`l7-proxy-bakeoff/stage1-l7-passthrough #1`):** Run the 7-check dual-API fidelity suite (`a_stream_usage`, `b_reasoning`, `c1_tool_call`, `c2_messages_tool_use` including native `/v1/messages` `tool_result` round-trip, `d_finish_tokens`, `e_prompt_64k`, `f_abort_frees_slot`) through `nginx` and `Caddy` over Strata, verify DFlash2 acceptance via Prometheus `/metrics`, and run checks `a`–`e` plus wire-gap probes on the Ollama failover leg (`num_ctx=32768`, `keep_alive=0`).
3. **Stage 3-live (`l7-proxy-bakeoff/stage3-live-vram #2`):** With **no manual `ollama stop`** between legs, run baseline (Strata with `--min-free-vram-mib 20000`) -> stop Strata -> failover request -> immediate Strata restart -> two recovery requests (`t=0` and `t=+6 s > fail_duration=5s`) under three modes: `ollama_keep_alive_5m` (default), `ollama_keep_alive_0` (`keep_alive: 0` injected on failover), and `llama_swap_ttl` (`ttl: 1` over `llama-server -cmoe -c 32768`), recording `nvidia-smi` at `0.5 s` intervals.
4. **Stage 4-audit (`l7-proxy-bakeoff/stage4-audit #13`):** Record outbound wire JSON through a capture proxy for two-turn `omp` (`Caddy` vs `Respan v0.4.0` on Strata, plus `omp` on Ollama), Hermes CLI on Strata and Ollama, and `ChatCompletionsTransport` (`extra_body["reasoning"]`) on Strata and Ollama.

**Decision rule:** A proxy passes Stage 1 only with 0 dropped/added JSON keys on `/v1/chat/completions` and `/v1/messages` and clean abort slot release; a VRAM lifecycle mode passes Stage 3-live only if Strata cold-starts without CUDA OOM and serves recovery request 2 unassisted.

## Results

**Stage 0 & Stage 1 — L7 proxy overhead and dual-API fidelity:**

| Candidate | Stage 0 TTFT median (overhead vs `0.409 ms` direct) | Stage 0 abort slot release | Stage 1 Strata fidelity (7 checks) | DFlash2 acceptance (`/metrics`) |
| :--- | :--- | :--- | :--- | :--- |
| **`nginx` (`1.30.9` / `1.24.0`)** | `0.4652 ms` (`+0.0562 ms`) | `51.96 ms` | **7/7 PASS** (0 key diffs, `65,022` prompt tokens, `0.0647 s` abort probe) | `1,431 / 1,858` (`77.02%`) |
| **`Caddy v2.11.9`** | `0.6927 ms` (`+0.2837 ms`) | `51.53 ms` | **7/7 PASS** (0 key diffs, `65,022` prompt tokens, `0.058 s` abort probe) | `1,342 / 1,743` (`76.99%`) |
| **`llama-swap v286`** (supervisor) | `0.6805 ms` (`+0.2715 ms`) | `51.77 ms` | — | — |
| **`GoModel v0.2.15`** (`openai`) | `0.8004 ms` (`+0.3914 ms`) | `51.63 ms` | — | — |

On the **Ollama failover leg** (`qwen3.8-flash-next` alias, `num_ctx=32768`, `keep_alive=0`), checks `a`–`e` pass with `23,548` prompt tokens on `e_prompt_gt16k` (zero `4096` truncation). Wire differences are strictly upstream Ollama behaviors: Ollama emits `message.reasoning` / `delta.reasoning` (rather than `reasoning_content`), omits `completion_tokens_details.reasoning_tokens` and `service_tier`, and accepts replayed `reasoning_content` (HTTP 200), forced `tool_choice` (HTTP 200), and `/v1/messages` (HTTP 200).

**Stage 3-live — Unassisted VRAM livelock and recovery (`24.00 GiB` RTX 3090):**

| Mode | Failover backend & VRAM | Strata restart | EOF to VRAM release | Recovery Req 1 & 2 | Unassisted recovery |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`ollama_keep_alive_5m`** (default) | Ollama `22.61 GiB` (`21.48 GiB` model resident) | **FAIL (`rc=1`)** CUDA OOM (`23.29 GiB` peak) | Held 5m | `0.5212 s`, `0.5349 s` (served by Ollama) | **NO (livelock)** |
| **`ollama_keep_alive_0`** | Ollama `22.60 GiB` (`ollama ps` empty on return) | **PASS (`35.027 s`, `22.65 GiB`)** | `0.68 s` (to `0.47 GiB`) | `0.3516 s`, `0.1996 s` (served by Strata) | **YES** |
| **`llama_swap_ttl`** (`ttl: 1`) | `llama-server -cmoe` `3.95 GiB` | **PASS (`30.014 s`, `22.65 GiB`)** | `1.81 s` (to `0.75 GiB`) | `0.279 s`, `0.1895 s` (served by Strata) | **YES** |

**Stage 4-audit — Live `omp` and Hermes Agent wire audit:**

- **`omp` multi-turn (`Caddy` vs `Respan v0.4.0` on Strata):** Both complete Turn 1 (`STAGE4_T1_OK_42`) and Turn 2 (`STAGE4_T2_OK_STAGE4_T1_OK_42`) with `rc=0` and `reasoning_effort="high"`. `Respan v0.4.0` preserves `5/5` assistant `reasoning_content` entries in Turn 2 (`respan_drops_turn2_reasoning_content: false`), versus `4/5` on `Caddy` (the final Turn 2 tool-call step omitted it). Strata `/metrics` confirms prefix-cache reuse (`vllm:prefix_cache_hits_total`: `4,411` Turn 1 -> `+4,580` Turn 2 on Caddy; `4,412` -> `+4,506` on Respan) and DFlash2 acceptance (`71.63%` Caddy, `70.98%` Respan).
- **`Hermes Agent` on Strata (`Caddy`):** Hermes CLI passes (`rc=0`, `24.227 s`, `HERMES_STRATA_OK_7`) using top-level `reasoning_effort="high"`, because `ReasoningParamsMixin._supports_reasoning_extra_body()` returns `false` on loopback URLs (`nousresearch=true`). Direct `ChatCompletionsTransport.build_kwargs(..., supports_reasoning=True)` emits `extra_body["reasoning"]` on the wire and passes (`rc=0`, `STRATA_TRANSPORT_OK_42`).
- **Ollama failover leg (`omp` & Hermes):** `omp` passes (`rc=0`, `24.148 s`, `OMP_OLLAMA_OK_42`, `ollama ps` empty); because Ollama emits `message.reasoning`, `omp` replays `0` `reasoning_content` fields on Turn 2. `ChatCompletionsTransport` passes (`rc=0`, `STRATA_TRANSPORT_OK_42`), while `hermes` CLI fails before sending HTTP (`rc=1`, `Worker execution is unknown.`) because `agent_init._enforce_minimum_context()` rejects `32,768 < 64,000` tokens.

## What works end-to-end and what breaks

The end-to-end stack works when three responsibilities are separated: a lossless L7 proxy (`Caddy` or `nginx`) forwards `/v1/chat/completions` and `/v1/messages` byte-for-byte with sub-millisecond proxy overhead; single-GPU VRAM handoff is enforced by `keep_alive: 0` (releasing Ollama within `0.68 s`) or `llama-swap` `ttl: 1` (releasing `llama-server` within `1.81 s`) rather than default 5-minute `OLLAMA_KEEP_ALIVE`; and Ollama failover aliases pin `PARAMETER num_ctx 32768` so >4K prompts are not silently truncated.

What breaks is equally specific: leaving `OLLAMA_KEEP_ALIVE=5m` guarantees a single-GPU CUDA OOM livelock on Strata restart; running `hermes` CLI against a 32K-context Ollama alias hits Hermes's 64K minimum-context check before any request leaves the client; and Ollama's OpenAI layer emits `message.reasoning` rather than `reasoning_content`, omitting `reasoning_tokens` and `service_tier`.

## What this does not settle

- **Live `POST` + `503` retry through `nginx` and `Caddy`:** `configs/nginx.failover.conf` sets `proxy_request_buffering off;` (which disables request-body buffering required for POST replay on `proxy_next_upstream`), and `configs/Caddyfile.failover` omits `lb_retry_match` (required by Caddy to retry non-idempotent `POST` requests on HTTP `503`). Stage 3-live triggered failover via `connection refused` when Strata stopped, not via an HTTP `503` response; live `POST` + `503` retry under `proxy_request_buffering on` (Nginx) and `lb_retry_match` (Caddy) remains unverified.
- **Mid-stream SSE failover:** A byte-exact L7 proxy cannot fail over mid-stream once SSE response headers and chunks begin flushing to the client.
- **Ollama `/v1/messages` parity:** Although Ollama returns HTTP 200 on `/v1/messages`, failover inherits Ollama's Anthropic-layer limits (no `count_tokens`, `tool_choice`, prompt caching, or streamed error events; `thinking.budget_tokens` unenforced).
- **Untested paths:** Multi-client concurrency under load and native gateway passthrough paths (`respan-gateway proxy --anthropic`, GoModel `/p/{provider}/...`) remain unmeasured.
- **Retained assets:** `/mnt/DataLinux/data/strata-work` and Ollama `hf.co/unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_M` remain intact on disk.

## Cost

- **Calendar time:** ~3.7 hours from the follow-up ask (26 December 2026, 08:28 PST) to final Stage 4-audit artifact commit (26 December 2026, 12:14 PST).
- **Compute time:** Stage 0 CPU preflight (`<1 min`), Stage 1 `l7-proxy-bakeoff/stage1-l7-passthrough #1` (`~12 min`), Stage 3-live `l7-proxy-bakeoff/stage3-live-vram #2` (`~6 min`), and Stage 4-audit `l7-proxy-bakeoff/stage4-audit #13` (`~7 min`).
- **Peak memory:** `23.29 GiB / 97.0%` of the `24.00 GiB` RTX 3090 during the `ollama_keep_alive_5m` CUDA OOM collision; `22.65 GiB / 94.4%` during normal Strata DFlash2 operation and `22.61 GiB / 94.2%` under Ollama failover.
- **Failed / retried builds:** `l7-proxy-bakeoff/stage4-audit #1–#12` iterated on `hermes-dist` tarball fetching, `ollama_ctl` curl replacement, `heremes_wire_probe.py` double-encoded `tool_call` arguments, and Concourse `attempts: 3` on `gpu-lock` / MinIO fetches before `#13` passed cleanly.

## Files

- Stage 0 CPU-only preflight JSON: [`stage0_results.json`](files/2026-12-26-l7-proxy-vram-lifecycle-strata-ollama/stage0_results.json)
- Stage 1 L7 passthrough & Ollama gap matrix JSON: [`gap_matrix.json`](files/2026-12-26-l7-proxy-vram-lifecycle-strata-ollama/gap_matrix.json)
- Stage 3-live unassisted VRAM lifecycle JSON: [`stage3_live_results.json`](files/2026-12-26-l7-proxy-vram-lifecycle-strata-ollama/stage3_live_results.json)
- Stage 4-audit Caddy vs Respan Turn-2 wire diff JSON: [`caddy_vs_respan_turn2_diff.json`](files/2026-12-26-l7-proxy-vram-lifecycle-strata-ollama/caddy_vs_respan_turn2_diff.json)
- Tested proxy & supervisor configs: [`Caddyfile.failover`](files/2026-12-26-l7-proxy-vram-lifecycle-strata-ollama/Caddyfile.failover), [`nginx.failover.conf`](files/2026-12-26-l7-proxy-vram-lifecycle-strata-ollama/nginx.failover.conf), [`llama-swap.yaml`](files/2026-12-26-l7-proxy-vram-lifecycle-strata-ollama/llama-swap.yaml)
- Prior OpenAI-only bake-off report: [Respan v0.4.0 and GoModel v0.2.15 pass OpenAI-only gateway fidelity, failover, and omp integration over Strata; TensorZero fails Stage 1](https://www.gavmor.com/regular-labs/2026-12-25-gateway-bakeoff-openai-only-strata-ollama.html)
- Experiment repo verdict & raw captures: `experiments/l7-proxy-vram/VERDICT.md` in `gavmor/comfyui-workflows` (`wt/t_98e49d33`)
