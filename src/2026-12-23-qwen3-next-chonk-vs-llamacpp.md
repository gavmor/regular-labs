# chonk.cpp decodes Qwen3-Next-80B-A3B 1–3% faster than stock llama.cpp on one RTX 3090; Ollama's decode is unmeasured

*Status: partially complete. Three llama.cpp-family arms are measured against each other (two loads each, three requests per prompt per load); the Ollama arm yields prefill only, because it generates one token per request. chonk.cpp is 1.4–2.8% faster at decode and level at prefill; prefetch adds nothing.*

## The question

chonk.cpp is an expert-caching fork of llama.cpp built for one 95B mixture-of-experts model. [The NemoChonk run](2026-12-21-chonk-95b-3090-decode-prefill.html) found it decodes 1.6–2.0× faster than stock llama.cpp on that model. Whether it is worth running instead of Ollama, which this rig already serves, depends on what it does for a different model that exceeds 24 GB of VRAM but fits in 62 GiB of host RAM.

The model is `unsloth/Qwen3-Next-80B-A3B-Instruct-GGUF` Q4_K_M, 48,506,100,512 bytes, SHA-256 `f73551b5…e280fd`, revision `6688872b`. Its experts run through the CPU-offload and expert-cache path in every arm.

## Method

Four arms read the same file. GPU tasks mount Ollama's blob store read-only at `/ollama`, so there is one copy on disk and no staging.

- `stock`: llama.cpp `80ca635e`, launched with the same launcher command line as chonk (`-cmoe --moe-cache-fit`), binary swapped.
- `chonk`: chonk.cpp `9166d3c` through its launcher.
- `chonk-prefetch`: chonk with `--experimental-prefetch`.
- `ollama`: the shared daemon as configured (flash attention on, `q8_0` KV cache), `num_ctx` set per request.

32,768-token context, no draft model, 128 output tokens, temperature 0, seed 35028. Five prompts built from the repository's `docs/` (4K, 14K and 31K diverse; 14K and 31K repeated-structure), committed exactly as sent. Order is ABCD DCBA, so each arm loads twice. Each load serves three requests per prompt.

**Null and floor.** The floor for an arm is the gap between its two loads of the same prompt. It is 0.0–1.5% for decode in every cell. A ratio inside the floor is a null; a real effect below 1.10× is reported as small.

**Predictions, set before any number.**

- H1: chonk without prefetch is within the floor of stock.
- H2: chonk with prefetch beats stock by at least 1.10× at decode.
- H3: Ollama decodes at 0.67× stock or slower.

**Guards.** The launcher RAM check is always on. A watchdog stops a load or a request on low available RAM, low free swap, per-attempt swap totals, memory-pressure stall, or swap rate. The first attempt applied the swap-rate check to model loads; five of eight loads tripped it by 0.3–12% while available RAM stayed above 10.7 GiB and 0–940 MiB had swapped. The reported run turns the swap-rate check off during loads only; every other check stays on during loads, and all checks stay on while serving (`PREREGISTRATION.md`, Amendment 1). The job holds the GPU lock, releases it first, then packages the results and puts them to S3 with a verified read-back.

## Results

Decode, tok/s, median of the two loads' medians. Prefill in brackets.

| Prompt | stock | chonk | chonk-prefetch | chonk/stock | prefetch/stock |
|---|---|---|---|---|---|
| diverse 4K | 115.7 (1525) | 118.6 (1534) | 117.8 (1527) | 1.025 | 1.018 |
| diverse 14K | 106.8 (1504) | 109.8 (1517) | 108.6 (1510) | 1.028 | 1.018 |
| repeated 14K | 79.6 (1656) | 81.1 (1654) | 82.2 (1651) | 1.018 | 1.032 |
| diverse 31K | 85.3 (1562) | 86.9 (1566) | 88.0 (1572) | 1.018 | 1.031 |
| repeated 31K | 75.1 (1780) | 76.2 (1774) | 77.1 (1772) | 1.014 | 1.027 |

Prefill ratios to stock are 0.996–1.009 in every cell. Generated text is identical across the three llama.cpp-family arms on every prompt.

![Decode tok/s per prompt for stock, chonk and chonk-prefetch; both loads of each arm are plotted as dots.](files/2026-12-23-qwen3-next-chonk-vs-llamacpp/decode.svg)

**Ollama.** Prefill is 346–401 tok/s on the same prompts, 0.22–0.23× stock. Every Ollama request produced one token (a single stray character) and stopped, so no decode rate exists for that arm. One of its two stages was stopped by the swap-in rate check while serving (12 of 15 requests completed) and is counted in those prefill figures.

## What the numbers say

H1 holds in kind and not in strict terms. Prefill is level. Decode is 1.4–2.8% higher with chonk, above the floor in every cell but far below the 1.10× that would matter. H2 is falsified: prefetch is at most 1.032× stock and is within about a point and a half of plain chonk. H3 is untested.

The NemoChonk speedup does not carry over to this model. Qwen3-Next activates about 3B parameters per token against NemoChonk's 7B, and stock llama.cpp with its own expert cache already decodes at 75–116 tok/s here. Whether a smaller active set explains the shrinking gap is not tested; only the model varies between the two runs, with different weights and a different engine commit.

On decode the answer for this model is that chonk is a small gain over a stock build that this rig can already run. The Ollama comparison is open.

## What this does not settle

- Ollama's decode speed. The one-token result is probably how Ollama serves this particular GGUF (chat template or stop handling), not engine speed, but the cause is not diagnosed.
- Output quality. Text is identical across llama.cpp-family arms at temperature 0, which says nothing about Ollama's output.
- Other models and quantizations, other context sizes, concurrent serving, energy.
- Whether the load-time swap-rate exemption changes any steady-state number. Decode and prefill are measured after load with every check on; a load may swap a few GiB of other processes' idle pages in a burst.
- Two loads per arm gives a floor from one gap each, not a distribution.

## Cost

- Calendar: about two days from the ask on the evening of 2026-12-21 to the end of the second run at 11:57 on 2026-12-23, including mounting the model directory into the GPU worker and pulling the weights.
- Active GPU time: 9 min 45 s for the first attempt, 53 min 26 s for the reported run (eight stages, 73–105 s loads for the seven that completed). Each served load generates about a hundred tokens per request, so the run is bounded by loading and prompt processing, not decode.
- Memory: serving peaks at 44.6 GiB resident of 62 GiB host RAM; minimum available RAM during a load was 9.4 GiB. The Ollama arm holds 24.5 GB of GPU memory.
- Failed first attempt: five of eight loads were stopped by the swap-rate check, and both Ollama stages failed because prompts were built lazily by an earlier stage; both are fixed (`results-run1`, in the experiment repository).

## Files

- [make_figure.py](files/2026-12-23-qwen3-next-chonk-vs-llamacpp/make_figure.py): table and figure from `bench.json`
- [summary.json](files/2026-12-23-qwen3-next-chonk-vs-llamacpp/summary.json), [decode.svg](files/2026-12-23-qwen3-next-chonk-vs-llamacpp/decode.svg)
- [bench.json](files/2026-12-23-qwen3-next-chonk-vs-llamacpp/data/bench.json), [samples.jsonl.gz](files/2026-12-23-qwen3-next-chonk-vs-llamacpp/data/samples.jsonl.gz), [task-env.txt](files/2026-12-23-qwen3-next-chonk-vs-llamacpp/data/task-env.txt)
- [PREREGISTRATION.md](files/2026-12-23-qwen3-next-chonk-vs-llamacpp/PREREGISTRATION.md), [qwen3next-engine-ab-pipeline.yml](files/2026-12-23-qwen3-next-chonk-vs-llamacpp/qwen3next-engine-ab-pipeline.yml) (Concourse pipeline; needs the lab's gpu-lock pool, S3 and the models mount)
- Code and prompts: branch `exp/qwen3next-engine-ab` in `genops-pipelines`.
