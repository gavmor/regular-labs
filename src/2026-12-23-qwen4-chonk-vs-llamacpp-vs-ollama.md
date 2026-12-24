# chonk.cpp decodes Qwen4-35B-A3B 2.5–4.5% faster than stock llama.cpp and 1.3–1.5× faster than Ollama on one RTX 3090

*Status: complete. Three engines serve the same 36 GB GGUF at 32K context, two loads per arm, three requests per prompt per load, five prompts. chonk.cpp decodes 2.5–4.5% faster than stock llama.cpp, a small gain; both are 1.3–1.5× faster than Ollama at decode, and Ollama's prefill falls from level at 4K to 0.66× at 31K.*

## The question

[The Qwen3-Next run](2026-12-23-qwen3-next-chonk-vs-llamacpp.html) found chonk.cpp 1–3% ahead of stock llama.cpp on a 48 GB MoE, and could not measure Ollama's decode. The open question is the one that matters for this rig: for a current-generation MoE that does not fit in 24 GB of VRAM, is chonk.cpp worth running instead of Ollama, which already serves it?

The model is Qwen4-35B-A3B, the `qwen4:latest` entry in the Ollama store: architecture `qwen4exp`, 41 blocks, 256 routed experts with 8 used per token, 36,078,191,648 bytes, SHA-256 `daea797e…af1f5`. It exceeds the card's 24 GB of VRAM, so experts spill to host RAM in every arm.

## Method

Three arms read one file. GPU tasks mount Ollama's blob store read-only at `/ollama`, so there is one copy on disk and no staging.

- `stock`: llama.cpp `80ca635e`, launched with the same launcher command line as chonk, binary swapped.
- `chonk`: chonk.cpp `9166d3c` through its launcher (`--model-family auto`, prefetch off).
- `ollama`: the shared daemon, version 0.40.21, as configured (flash attention on, `q8_0` KV cache), `num_ctx` set per request. The daemon is not restarted or upgraded.

32,768-token context, no draft model, 128 output tokens, temperature 0. The five prompts are the ones from the Qwen3-Next run, committed exactly as sent (4K, 14K, 31K diverse; 14K, 31K repeated-structure). Order is chonk, stock, Ollama, Ollama, stock, chonk, so each arm loads twice. The reported statistic is the median of a load's three requests, then the median of the two loads.

**Null and floor.** The floor for an arm is the gap between its two loads of the same prompt: 0.0–2.4% for stock and chonk, 0.2–7.5% for Ollama. A ratio inside the floor is a null. A real effect below 1.10× is reported as small.

**Decision rule, carried over from the Qwen3-Next run.** chonk without prefetch within the floor of stock counts as no effect; a decode gain of at least 1.10× counts as a real effect; Ollama at 0.67× stock or slower would confirm that layer-wise offload loses to expert caching.

**Guards.** The launcher RAM check is on. A watchdog stops a load or request on low available RAM, low free swap, swap totals or memory-pressure stall; the swap-rate check is off during loads only and on while serving. The job holds the GPU lock, releases it first, then puts the results to S3 and verifies the read-back.

## Results

Decode tok/s, median of the two loads (prefill tok/s in brackets), with ratios to stock.

| Prompt | stock | chonk | ollama | chonk/stock | ollama/stock |
|---|---|---|---|---|---|
| diverse 4K | 113.9 (2128) | 119.0 (2206) | 81.6 (2117) | 1.045 | 0.716 |
| diverse 14K | 111.6 (2647) | 116.0 (2654) | 87.4 (2270) | 1.039 | 0.783 |
| repeated 14K | 114.5 (3126) | 117.8 (3105) | 82.1 (2383) | 1.029 | 0.717 |
| diverse 31K | 108.0 (3044) | 112.7 (3007) | 73.9 (2161) | 1.044 | 0.684 |
| repeated 31K | 111.3 (3427) | 114.1 (3371) | 76.9 (2275) | 1.025 | 0.691 |

Prefill ratios to stock: chonk 0.984–1.037; Ollama 0.995 at 4K, 0.76–0.86 at 14K, 0.66–0.71 at 31K. Every request generated the full 128 tokens or stopped on its own. Stock and chonk produce identical text on every prompt. Ollama's text differs per request because each request carries a distinct first line to defeat its prompt cache, so its text is not comparable.

![Decode tok/s per prompt for stock, chonk and ollama; both loads of each arm are plotted as dots.](files/2026-12-23-qwen4-chonk-vs-llamacpp-vs-ollama/decode.svg)

The same decode speeds beside the two earlier chonk runs, as a treemap. Within each model's box, tile area is proportional to decode tok/s, and the × on each tile is speed relative to stock llama.cpp on that model. Box sizes across models are only approximate, because each box carries a fixed-height header. The hatched tiles are the chonk author's own claim (108 against 28 tok/s on NemoChonk 95B), not a measurement from this rig. Ollama on Qwen3-Next is absent because it produced no valid decode rate.

![Treemap of decode tok/s at 32K context for NemoChonk 95B (measured and claimed), Qwen3-Next 80B and Qwen4 35B, by engine. chonk is 1.74× stock on NemoChonk, 1.02–1.03× on Qwen3-Next and 1.04× on Qwen4; Ollama is 0.73× on Qwen4.](files/2026-12-23-qwen4-chonk-vs-llamacpp-vs-ollama/treemap_speed.png)

## What the numbers say

chonk is faster than stock at decode in all five cells, by 2.5–4.5%, and level at prefill. The gap is more than a point above the floor in the three diverse-prompt cells and within a point of it in the two repeated-structure cells (2.9% against a 2.4% stock gap; 2.5% against a 1.6% chonk gap). It is far below the 1.10× that would justify a different engine on its own.

Against Ollama the effect is large. Stock decodes 1.28–1.46× faster and chonk 1.33–1.53× faster, at every context length, and prefill diverges with context: Ollama matches stock at 4K and falls to about two-thirds at 31K. Ollama's decode ratio to stock of 0.68–0.78 is slightly better than the 0.67 that the rule treats as confirming the offload penalty; the 31K prompts (0.684 and 0.691) come closest.

For this model on this card, the pivot that matters is from Ollama to any llama.cpp build with expert caching. Choosing chonk over stock adds 2.5–4.5% decode and nothing at prefill. Stock llama.cpp with the launcher's flags already decodes at 108–115 tok/s.

**Speed × intelligence.** To put the models on one axis, multiply decode speed by the Artificial Analysis Intelligence Index v5.0.2, which lists both in one table: NemoChonk 95B (listed as Mistral 5 Nano Preview, max effort) 35.7, Qwen4 35B-A3B (xhigh effort) 24.7. NemoChonk is 1.45× higher on the index, mostly on agentic and coding items; on GPQA Diamond the gap is about 92 against 87–88. Qwen4 decodes faster by more than that:

- stock llama.cpp: NemoChonk 35.7 × 34.0 = 1,214; Qwen4 24.7 × 111.6 = 2,757 (Qwen4 2.3× ahead)
- chonk: NemoChonk 35.7 × 59.2 = 2,113; Qwen4 24.7 × 116.0 = 2,865 (Qwen4 1.36× ahead)
- Qwen4 on Ollama: 24.7 × 81.6 = 2,016, about level with NemoChonk on chonk

chonk narrows the gap because it speeds NemoChonk up 1.74× and Qwen4 up 1.04×. The product ranks the pairings; it is not a unit with meaning.

## What this does not settle

- **Intelligence per second.** The index scores are third-party figures quoted from a Hugging Face model card, measured at max or xhigh reasoning effort on full-precision weights, not in this harness on the quantized files run here. Tokens per second does not measure time to an answer, because long reasoning traces change how many tokens an answer takes. Answers per second needs tokens per answer, which was not measured.

- **Quality.** Ollama's output at temperature 0 is not compared with the others. Equal text between chonk and stock says nothing about Ollama.
- **Ollama configuration.** The daemon is version 0.40.21 with the lab's environment (flash attention, `q8_0` KV). A newer Ollama build or a different KV type could narrow the gap; neither was tried.
- **Quantization.** The file is whatever quantization the `qwen4` tag carries; other quantizations and the roughly 20 GB of n-gram embeddings that Qwen4 can stream from disk are not varied.
- **Other models and contexts.** One model, 32K context, no draft model or speculative decoding, one request at a time.
- **Floors from two loads.** Each floor is one gap, not a distribution.

## Cost

- Calendar: about half an hour from the ask to the data, because the pipeline, the models mount and the guards already existed. The infrastructure behind that took two days; see the [Qwen3-Next report](2026-12-23-qwen3-next-chonk-vs-llamacpp.html).
- Compute: 16 min 13 s for the build (six stages of 15 requests each, 7–36 s loads): the run is dominated by prompt processing, not decode.
- Memory: llama.cpp-family arms peak at 19.2 GiB resident of 62 GiB host RAM, with at least 35 GiB available throughout and 1.4 MiB or less swapped. VRAM peaks at 21.3 GiB for stock and chonk, 21.8–23.0 GiB for Ollama, of 24 GiB.
- Failed builds: none.

## Files

- [summarize_ab.py](files/2026-12-23-qwen4-chonk-vs-llamacpp-vs-ollama/summarize_ab.py) and [make_ab_figure.py](files/2026-12-23-qwen4-chonk-vs-llamacpp-vs-ollama/make_ab_figure.py): table and figure from `bench.json`
- [summary.json](files/2026-12-23-qwen4-chonk-vs-llamacpp-vs-ollama/summary.json), [decode.svg](files/2026-12-23-qwen4-chonk-vs-llamacpp-vs-ollama/decode.svg)
- [treemap_speed.png](files/2026-12-23-qwen4-chonk-vs-llamacpp-vs-ollama/treemap_speed.png), drawn by [treemap_speed.py](files/2026-12-23-qwen4-chonk-vs-llamacpp-vs-ollama/treemap_speed.py) from [absolute.json](files/2026-12-23-qwen4-chonk-vs-llamacpp-vs-ollama/absolute.json), which [build_viz_data.py](files/2026-12-23-qwen4-chonk-vs-llamacpp-vs-ollama/build_viz_data.py) builds from this run, the Qwen3-Next run and the NemoChonk run (paths are the lab's checkout; the NemoChonk and Qwen3-Next inputs are in those reports' files); [relative.json](files/2026-12-23-qwen4-chonk-vs-llamacpp-vs-ollama/relative.json) holds the per-prompt ratios
- [bench.json](files/2026-12-23-qwen4-chonk-vs-llamacpp-vs-ollama/data/bench.json), [samples.jsonl.gz](files/2026-12-23-qwen4-chonk-vs-llamacpp-vs-ollama/data/samples.jsonl.gz), [task-env.txt](files/2026-12-23-qwen4-chonk-vs-llamacpp-vs-ollama/data/task-env.txt)
- [qwen3next-engine-ab-pipeline.yml](files/2026-12-23-qwen4-chonk-vs-llamacpp-vs-ollama/qwen3next-engine-ab-pipeline.yml) with [vars.yml](files/2026-12-23-qwen4-chonk-vs-llamacpp-vs-ollama/vars.yml) and [vars-qwen4.yml](files/2026-12-23-qwen4-chonk-vs-llamacpp-vs-ollama/vars-qwen4.yml): a Concourse pipeline that needs the lab's gpu-lock pool, S3 and the models mount. The file name is historical; it is model-generic.
- Code and prompts: branch `exp/qwen3next-engine-ab` in `genops-pipelines`.
