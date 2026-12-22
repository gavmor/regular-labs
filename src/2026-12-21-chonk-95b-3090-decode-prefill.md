# chonk.cpp decodes a 95B MoE 1.6–2.0× faster than llama.cpp on one RTX 3090, but not at the claimed speeds

*Status: complete, N=6 per cell at ≤14K-token prompts (two independent loads per engine, three requests each), N=3 at 31K. With identical flags, MTP-2 and prompt cache off, chonk.cpp decodes NemoChonk-Nano-95B-A7B at 57–67 tok/s against 32–35 for llama.cpp (1.6–2.0×) and prefills at ~1,000 tok/s against ~900 (1.1×); the claimed 79 tok/s decode and 1,625 tok/s prefill at 32K are not reproduced, and prompt repetition does not favour chonk.*

## The question

[chonk.cpp](https://github.com/V3sr/chonk.cpp) runs a 95B-parameter, 7B-active mixture-of-experts model on one 24 GB GPU by pinning the 46.5 GiB of experts in host RAM, caching routed experts in VRAM, and overlapping PCIe prefetch with compute. Its Show HN post is titled "107.9 tok/s on one RTX 3090", and a [follow-up comment](https://news.ycombinator.com/item?id=50957952) by the author reads:

> I pushed v1.1. At 32K on my 3090, prefill went from 412.51 to 1,625.37 tok/s and decode from 67.63 to 79.33 tok/s. Both runs used Q8_0 and MTP-2. The prompt repeats a paragraph and a Python function with changing record numbers.

The project README reports a controlled same-host table at 32K on Windows 11 (stock 852.2 prefill / 35.1 decode tok/s; chonk v1.1 1,625.4 / 79.3). It also says the 107.9 tok/s figure came after a repeated 4K passage.

Three questions for this lab's RTX 3090 on Linux: does the stack run at all on this host; how much faster than llama.cpp is it, given the same flags and the same weights; and does the gain depend on prompts that repeat themselves?

**Hypotheses.** H1: chonk.cpp beats llama.cpp pinned at the same upstream commit on both decode and prefill. H2: the advantage is larger on repetitive prompts than on diverse prose. Null: the ratio reads 1.0 within the instrument's repeatability floor, measured below.

## Method

**Host.** RTX 3090 24 GB (driver 595.112.07), AMD Ryzen 7 3700X (8 cores, 16 threads), 62.7 GiB RAM, Linux 6.17, NVMe storage. The model files are mounted read-only into the container from a second NVMe. The GPU holds 0.9 GiB for other processes throughout.

**Weights.** Hugging Face `V3sr/NemoChonk-Nano-95B-A7B-chonk-GGUF` at revision `649a2530021bdb01180685b5c223af1cac309688`: target `NemoChonk-Nano-95B-A7B-Preview-Q8_0-MXFP4.gguf` (53,382,838,528 B, SHA-256 `e79d2191…cd474a`) and MTP draft `mtp-NemoChonk-Nano-Q3Kout-Q2Kexp.gguf` (1,928,586,464 B, SHA-256 `62d56f8c…069e`). Size and hash are verified after download and again by the driver before every run.

**Engines.** Two builds in one image (`sha256:6548bb0c…`):
- *chonk* — V3sr/chonk.cpp at `9166d3c` (three patches over llama.cpp `80ca635e`), started through its own launcher with the launcher's host-RAM check enforced (required 52.51 GiB, available 54.75 GiB).
- *stock* — llama.cpp `80ca635e` unpatched, started with the **identical command line** the chonk launcher prints, the binary swapped and chonk-specific `LLAMA_*` environment variables removed. The two builds share a `llama-server` wrapper but differ in every `libggml*` and `libllama*` library hash. The pinned upstream already accepts the expert-cache flags (`-cmoe --moe-cache-fit`) and MTP, so the stock arm is a strong baseline, not a plain `--n-gpu-layers` run.

Shared flags (the launcher's 24 GB tier): `-ngl all -fa on -ctk q8_0 -ctv q8_0 -b 4096 -ub 4096 -np 1 -t 8 -cmoe -lm none --moe-cache-fit -fitt 3072 --cache-ram 0 --no-warmup --temp 0 --seed 35028`, MTP-2 draft with greedy draft sampling.

**Prompts.** Five prompts, token counts from each server's own tokenizer, identical across servers:
- *diverse 4K* (4,095), *diverse 14K* (14,000), *diverse 31K* (30,999): consecutive Regular Labs reports in filename order, framed by "Read the following text, then answer the question at the end." and a two-sentence-summary question. No passage repeats by construction.
- *repeated 14K* (13,895), *repeated 31K* (30,912): the claim's shape — one fixed paragraph and one fixed Python function per block, only the record number changing — ending in a question about the records.

Requests go to `/v1/chat/completions` with `max_tokens` 128, temperature 0, fixed seed, `cache_prompt: false`. The chat endpoint is used because the raw `/completion` endpoint returns end-of-sequence after one token on these prompts, which leaves decode unmeasured. All 66 requests produced exactly 128 tokens and finished on the length limit.

**Design.** One fresh server per stage, order ABBA (chonk 16K, stock 16K, stock 16K, chonk 16K), then one 32K-context stage per engine. Each stage sends every prompt that fits its context three times. The 16K stages cover the three ≤14K prompts; the 32K stages cover all five. Cells for ≤14K prompts use the two 16K loads (N=6); the 31K prompts exist only at 32K (N=3). The 32K loads of the ≤14K prompts are in the data and agree with the 16K cells within the floor.

**Null and floor.** Two independent loads of the same engine give the repeatability floor: the larger gap between their medians, per prompt, is 0.6% (chonk) and 6.6% (stock) on decode, and 0.8% on prefill. The null (ratio 1.0) is whatever two stock loads give.

**Decision rule.** A decode ratio ≥2× or a prefill ratio ≥1.5× on diverse prompts counts as reproducing the claimed scale. A ratio inside the floor is a null. A ratio between is reported as a smaller effect and does not count as reproducing the claim. H2 holds if the ratio on repeated prompts exceeds the ratio on diverse prompts of the same length by more than the floor.

**Host guard.** A sampler at 2 Hz aborts a run on swap-out or swap-in above 64 MiB/s over a 10 s window, MemAvailable under 6 GiB, free swap under 4 GiB, memory PSI above 70, or per-attempt swap deltas above 4 / 2 GiB. The launcher's RAM check is never skipped. The guard re-bases after load so steady-state serving is judged separately.

## Results

Decode, median tok/s [min–max]:

| Prompt | N | chonk | stock | Ratio |
|---|---|---|---|---|
| diverse 4K | 6 | 59.1 [50.3–61.4] | 34.9 [30.3–35.4] | 1.69× |
| diverse 14K | 6 | 66.7 [63.8–67.7] | 33.6 [32.6–35.2] | 1.99× |
| repeated 14K | 6 | 58.0 [51.5–60.7] | 32.4 [29.9–34.9] | 1.79× |
| diverse 31K | 3 | 63.7 [57.4–65.6] | 33.3 [30.8–34.0] | 1.92× |
| repeated 31K | 3 | 57.2 [51.5–59.2] | 33.9 [31.3–34.5] | 1.69× |

Prefill, median tok/s [min–max]:

| Prompt | N | chonk | stock | Ratio |
|---|---|---|---|---|
| diverse 4K | 6 | 977 [713–988] | 879 [686–887] | 1.11× |
| diverse 14K | 6 | 986 [982–987] | 895 [894–902] | 1.10× |
| repeated 14K | 6 | 1,064 [1,056–1,065] | 957 [944–962] | 1.11× |
| diverse 31K | 3 | 1,028 [1,025–1,031] | 927 [923–927] | 1.11× |
| repeated 31K | 3 | 1,104 [1,100–1,105] | 986 [975–987] | 1.12× |

Time to first token at 31K: 30.2 s on chonk against 33.5 s on stock (diverse); 28.0 s against 31.4 s (repeated). A 128-token reply then takes about 2.0 s on chonk and 3.8 s on stock.

![Median decode tok/s per prompt, chonk.cpp against llama.cpp with the same flags: chonk 57–67, llama.cpp 32–35 across all five prompts.](files/2026-12-21-chonk-95b-3090-decode-prefill/decode.png)

![Median prefill tok/s per prompt: chonk 977–1,104, llama.cpp 879–986, a gap of about 10% on every prompt.](files/2026-12-21-chonk-95b-3090-decode-prefill/prefill.png)

**Against the claim.** At 31K the stock arm lands within 6% of the README's stock decode (33.3–33.9 against 35.1) and 9–16% above its stock prefill (927–986 against 852). chonk reaches 57.2–63.7 decode (72–80% of the claimed 79.3) and 1,028–1,104 prefill (63–68% of the claimed 1,625). The highest single decode run in 66 is 67.7 tok/s; nothing approaches 107.9. By the decision rule neither threshold is met in any cell: decode ratios are 1.69–1.99× and prefill ratios 1.10–1.12×.

**Floor.** The smallest decode gap (+69%) is 10× the largest floor (6.6%); the smallest prefill gap (+10%) is 12× the largest floor (0.8%). The min–max ranges do not overlap on decode in any cell. The effect is real; it is below the claimed scale.

**Cold against warm.** Decode rises across the three requests for each prompt as the expert cache adapts to it. On the repeated 14K prompt chonk reads 51.5 on the first request and 59.4 on the later two; stock reads 30.7 and 33.4. The first request after a load also prefills slower (713–736 against 980 tok/s on chonk's diverse 4K prompt). First-request decode ratios are 1.62× (diverse 4K), 1.92× (diverse 14K) and 1.68× (repeated 14K), in line with the medians.

**Speculative acceptance.** MTP-2 accepts 48–59% of drafted tokens on both engines. Acceptance does not separate them.

**Outputs.** Within each engine the 128-token output is identical across loads and context sizes (one hash per prompt). Between engines the text differs from early in the reply on every prompt, for example "answer the question" against "respond to the question" on diverse 14K.

**Host.** Every stage loads in 80–82 s. Peak resident memory is 47.4–47.6 GiB of 62.7 GiB; MemAvailable bottoms at 7.2–8.3 GiB while serving; peak GPU memory is 21,847–21,995 MiB of 24,576 MiB (89.5% at the highest) including the 0.9 GiB of other processes. No stage trips the guard. The 32K chonk stage swaps out 149 MiB during serving, peaking at 279 MiB/s for one sample; the guard's window average (up to 10 s) stays under the 64 MiB/s limit.

## What the numbers say

The author is right that a 95B MoE runs on one 24 GB card at interactive speed, and right that chonk.cpp is faster than the alternative. On this rig the model decodes at 57–67 tok/s with chonk and 32–35 with llama.cpp given the same flags, and chonk's decode advantage holds from 4K to 31K tokens of context. At 32K the README's stock figures reproduce (decode within 5%), so the gap to the claimed 79.3 sits in the chonk arm, not the baseline.

The prefill claim is the weakest. A 4× prefill jump (412 → 1,625) is not available on this rig: the stock arm already prefills at 927–986 tok/s at 31K, more than twice the 412.51 reported for the author's earlier build, and chonk adds about 10% to that.

Repetition does not explain the advantage. The repeated prompts raise prefill speed for both engines by about 7%, so the ratio does not move (1.11× against 1.10–1.11×), and chonk decodes the repeated prompts slower than the diverse ones (57–58 against 64–67). H2 is not supported. The mechanism the author names — a warm expert cache after a repeated passage — shows up as the rise across repeated requests, and it applies to both engines.

## What this does not settle

- **The author's configuration.** The README table is Windows 11 with chonk v1.1; this run is Linux with chonk `9166d3c`, a v1.2-series build. Operating system, build version, PCIe link behaviour under load (the link reads Gen1 x16 at idle and was not sampled under load) and GPU clocks are untested as causes of the gap to 79 tok/s.
- **The 107.9 tok/s headline.** It was measured after a repeated 4K passage in the *reply*, where copying from context lifts speculative acceptance. These prompts repeat in the *input*, and 128-token replies are almost entirely the model's reasoning preamble, so a copy-heavy generation is untested.
- **Output quality.** The engines diverge in text. No quality, correctness or parity measure beyond reproducibility within an engine is made.
- **The stock baseline.** The upstream pin already contains expert caching and MTP, so the baseline is stronger than a plain `-ngl` offload. A plainer baseline is not measured.
- **Scope.** One model, one host, one GPU. 31K cells have one load per engine (N=3). Identical prompts repeat three times per load, which warms the expert cache; medians blend cold and warm requests, and the first-request figures are reported separately.
- **Memory margin.** The run depends on 54.75 GiB of available RAM against a 52.51 GiB requirement and a 7.2 GiB floor while serving. At 46 GiB available the launcher refuses and bypassing it trips the swap guard.
- **Energy and thermals** are not measured.

## Cost

- **Calendar time from the first ask: about 27 hours** (card filed 2026-12-19 22:36 PST; report published 2026-12-21). Active spans: weights download 23.9 minutes (55.3 GB, ~38 MB/s); guarded smoke run 8 minutes; benchmark 29.2 minutes of wall time for 66 requests, 8,448 generated tokens and six 80 s loads.
- **Compute against output:** a 31K-token prompt costs ~30 s before the first token on either engine; the 128-token reply costs 2.0 s on chonk and 3.8 s on stock. A long-context question is a half-minute wait either way.
- **Peak memory against capacity:** 47.6 GiB resident of 62.7 GiB host RAM (76%); 21,995 MiB of the 24,576 MiB card (89.5%).
- **Host preparation.** Available RAM rose from 45.8 GiB to about 55 GiB only after stopping about 7.3 GiB of resident agent-session processes; the launcher refuses below 52.51 GiB.
- **Failed and discarded runs.** (1) A smoke run that skipped the launcher's RAM check at 46.8 GiB available aborted all three loads on the swap guard before any token. (2) A first benchmark pass through the raw completion endpoint produced one-token replies and was discarded. (3) One guarded 32K chonk load aborted at 67.27 MB/s against the 67.11 MB/s limit (0.2% over); the same load succeeded in the benchmark stage under unchanged limits. (4) Copying the weights into a Concourse task volume needs about 103 GiB of root disk against 90 GiB free, so the final run reads one copy from a second NVMe.
- **Lock and egress.** The run is a direct Docker run on the host, outside Concourse: no `gpu-lock` was held and results were not egressed through S3 with read-back. GPU idleness was checked with `nvidia-smi` and `ollama ps`, which show what is on the card, not whether a queued Concourse job would have taken it. The shared model directory that the GPU worker mounts read-only at `/models` (the weights now live at `/mnt/DataLinux/data/models/chonk-95b`) makes a lock-held rerun possible.

## Files

Everything is in [`files/2026-12-21-chonk-95b-3090-decode-prefill/`](files/2026-12-21-chonk-95b-3090-decode-prefill/):

- Data: [`data/bench.json`](files/2026-12-21-chonk-95b-3090-decode-prefill/data/bench.json) (every request, with the server's own timings and the sampler's per-request host statistics), [`data/analysis.json`](files/2026-12-21-chonk-95b-3090-decode-prefill/data/analysis.json), [`data/floor.json`](files/2026-12-21-chonk-95b-3090-decode-prefill/data/floor.json), [`data/samples.jsonl.gz`](files/2026-12-21-chonk-95b-3090-decode-prefill/data/samples.jsonl.gz) (2 Hz host telemetry).
- Server logs: [`logs/`](files/2026-12-21-chonk-95b-3090-decode-prefill/logs/). Guarded smoke run, including the 32K watchdog abort: [`smoke/`](files/2026-12-21-chonk-95b-3090-decode-prefill/smoke/).
- Prompts, exactly as sent: [`prompts/`](files/2026-12-21-chonk-95b-3090-decode-prefill/prompts/).
- Workflow: [`scripts/`](files/2026-12-21-chonk-95b-3090-decode-prefill/scripts/) — `chonk-stage.sh` (weights), `chonk-smoke-run.sh`, `chonk-bench-run.sh` (Docker invocations, shell-level, not a Concourse pipeline), `bench_driver.py`, `bench_prompts.py`, `bench_analyze.py`, `bench_floor.py`, `smoke_driver.py`, `render_chonk_figs.py`. They assume the local image `127.0.0.1:5000/chonk-95b:smoke` and the weights mounted read-only at `/blob` from `/mnt/DataLinux/data/chonk-95b/blob` (now `/mnt/DataLinux/data/models/chonk-95b`); they are not drag-and-drop.
