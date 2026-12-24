# Offloading Qwen4's embeddings and enabling its built-in MTP does not speed up stock llama.cpp on one RTX 3090; MTP slows it by 3–5%

*Status: complete. Three stock llama.cpp configurations serve the same 36 GB Qwen4-35B-A3B file at 32K context, two loads per arm, three requests per prompt per load, five prompts. `-ot per_layer_token_embd=CPU` changes decode by −0.7% to +0.8%, inside the load-to-load floor. `--spec-type draft-mtp --spec-draft-n-max 2` lowers decode by 2.6–4.9% against the same arm without it and lowers prefill by 8–10%. The 160 tok/s a commenter reports on a 24 GB RX 7900 XTX is not reproduced.*

## The question

A [Hacker News commenter](https://news.ycombinator.com/item?id=50957676) reports 160 tok/s on Qwen4-35B-A3B on a 24 GB RX 7900 XTX with stock llama.cpp, using `-ot per_layer_token_embd=CPU` and `--spec-type draft-mtp --spec-draft-n-max 2`. The [previous run](2026-12-23-qwen4-chonk-vs-llamacpp-vs-ollama.html) measured 108–115 tok/s for stock llama.cpp on this card without either flag. Do those two flags raise decode speed here?

## Method

The model is the `qwen4:latest` file from the Ollama store (Q4_K_M, 36,078,191,648 bytes, SHA-256 `daea797e…af1f5`), read in place. The file carries `nextn.*` tensors and `nextn_predict_layers`, so the MTP layer is built in and no separate draft file is used. The commenter used Unsloth UD-IQ4_XS (about 30 GiB), which is not in the store and was not downloaded, so the quantization differs.

Three arms, stock llama.cpp `80ca635e`, 32,768 context, temperature 0, 128 output tokens:

- `stock`: the launcher's stock command line, as before.
- `stock-ple`: `stock` plus `-ot per_layer_token_embd=CPU`.
- `stock-ple-mtp`: `stock-ple` plus `--spec-type draft-mtp --spec-draft-n-max 2`.

Order `stock, stock-ple, stock-ple-mtp, stock-ple-mtp, stock-ple, stock`; each arm loads twice. The five prompts are those of the earlier runs, committed as sent. The statistic is the median of a load's three requests, then the median of the two loads. The [pre-registration](files/2026-12-24-qwen4-ple-mtp-stock-llamacpp/PREREGISTRATION-qwen4-mtp.md) fixed the decision rule before any result existed: the floor of an arm is the gap between its two loads, a ratio inside the floor is a null, and 1.10× against the previous arm in the chain counts as a real effect. The launcher RAM check and the watchdog stay on, the job holds the GPU lock, and the artifact was verified by S3 read-back.

## Results

Decode tok/s, median of the two loads (prefill tok/s in brackets), with ratios to `stock`.

| Prompt | stock | stock-ple | stock-ple-mtp | ple/stock | mtp/stock |
|---|---|---|---|---|---|
| diverse 4K | 114.5 (2148) | 114.2 (2126) | 108.9 (1969) | 0.997 | 0.951 |
| diverse 14K | 111.5 (2641) | 111.9 (2673) | 106.8 (2420) | 1.004 | 0.958 |
| repeated 14K | 114.0 (3124) | 113.2 (3125) | 110.3 (2821) | 0.993 | 0.968 |
| diverse 31K | 108.6 (3066) | 108.7 (3084) | 105.0 (2770) | 1.001 | 0.967 |
| repeated 31K | 110.1 (3394) | 111.0 (3412) | 107.2 (3053) | 1.008 | 0.974 |

Floors (load-to-load gap): `stock` 0–1.4%, `stock-ple` 0–2.2%, `stock-ple-mtp` 0–6.4% (the 14K diverse prompt, loads at 103.4 and 110.1). Every stage served all 15 requests with the full 128 tokens or its own stop, and each arm produced one distinct text per prompt. Peak VRAM is 21.3 GiB for `stock` and `stock-ple` and 21.4 GiB with MTP. In the MTP stage, draft acceptance per request runs 0.58–0.64, mean 0.60, with a mean accepted length near 2.15 tokens.

![Decode tok/s per prompt for stock, stock-ple and stock-ple-mtp; both loads of each arm are plotted as dots.](files/2026-12-24-qwen4-ple-mtp-stock-llamacpp/decode.svg)

## What the numbers say

`-ot per_layer_token_embd=CPU` does nothing measurable. Throughput, prefill and peak VRAM are the same with and without it, which fits the embedding table already sitting in host RAM under the launcher's default placement. That is an inference from identical VRAM use; the server logs in this run do not print buffer placement.

The built-in MTP layer makes decode slower, in all five cells, by 2.6–4.9% against `stock-ple`, and prefill slower by 8–10%. Only the 14K diverse cell has a floor (6.4%) wide enough to blur the gap. The drafts are accepted 60% of the time, so each verification step yields about 2.15 tokens, and the step still costs more than the tokens it saves. A plausible cause is that verifying several tokens at once activates more experts per step, and the experts that miss the GPU live in host RAM; this was not measured. On a card where the whole model is resident, the same verification would be cheap, which is the commenter's case.

Neither flag moves this card toward 160 tok/s. The earlier conclusion stands: stock llama.cpp with the launcher's defaults already decodes at 108–115 tok/s here.

## What this does not settle

- **The commenter's number.** His card, quantization (about 30 GiB against 36 GB here), prompt and sampling (temperature 1.0) differ, and his result is unaudited. Whether a smaller quantization that fits in 24 GB would make MTP pay off on this card was not tested.
- **Why MTP is slower.** The expert-activation explanation is a hypothesis; nothing here isolates it.
- **Draft length and sampling.** Only `--spec-draft-n-max 2` at temperature 0 was run.
- **Floors from two loads.** Each is one gap, not a distribution.
- **Chonk with MTP.** The chonk build was not run with these flags.

## Cost

Calendar: under an hour from the go-ahead to the data, because the pipeline, the mount and the guards already existed. Compute: one build of six stages (18–32 s loads, 15 requests each) under one GPU-lock hold. Failed builds: none. The Ollama store gained no files.

## Files

- [PREREGISTRATION-qwen4-mtp.md](files/2026-12-24-qwen4-ple-mtp-stock-llamacpp/PREREGISTRATION-qwen4-mtp.md)
- [summary.json](files/2026-12-24-qwen4-ple-mtp-stock-llamacpp/summary.json), [decode.svg](files/2026-12-24-qwen4-ple-mtp-stock-llamacpp/decode.svg), drawn by [make_ab_figure.py](files/2026-12-24-qwen4-ple-mtp-stock-llamacpp/make_ab_figure.py) from [summarize_ab.py](files/2026-12-24-qwen4-ple-mtp-stock-llamacpp/summarize_ab.py) output
- [bench.json](files/2026-12-24-qwen4-ple-mtp-stock-llamacpp/data/bench.json), [samples.jsonl.gz](files/2026-12-24-qwen4-ple-mtp-stock-llamacpp/data/samples.jsonl.gz), [task-env.txt](files/2026-12-24-qwen4-ple-mtp-stock-llamacpp/data/task-env.txt), and the server logs of one MTP and one PLE stage
- [vars-qwen4-mtp.yml](files/2026-12-24-qwen4-ple-mtp-stock-llamacpp/vars-qwen4-mtp.yml) with the model-generic [pipeline](files/2026-12-24-qwen4-ple-mtp-stock-llamacpp/qwen3next-engine-ab-pipeline.yml), which needs the lab's gpu-lock pool, S3 and the models mount
- Code and prompts: branch `exp/qwen3next-engine-ab` in `genops-pipelines`.
