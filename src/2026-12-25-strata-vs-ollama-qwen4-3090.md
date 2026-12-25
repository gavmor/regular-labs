# Strata decodes Qwen4-35B-A3B 1.50–2.65× faster than Ollama on one RTX 3090; neither no-drafter Strata arm is plain decode

*Status: complete. Four arms on one UD-Q4_K_M GGUF at 32,768 context, two loads per arm, five prompts at 4K–31K tokens. Strata's two no-drafter arms decode 1.50–1.70× Ollama and its DFlash2 arm 2.26–2.65×; prefill is 1.13–1.54×. Every ratio clears the 16.4% load-to-load floor. Arms B1 and B2 still run Strata's default suffix and prompt-lookup drafting, so plain-decode Strata is not measured; tool-call behaviour is untested.*

## The question

Does upstream Strata serve Qwen4-35B-A3B faster than Ollama on the lab's single RTX 3090? The question follows a [JetBrains Junie Local post](https://blog.jetbrains.com/junie/2026/12/qwen4-35b-junie-local/) reporting 321 tok/s decode on a 3090. Those figures are vendor-run on a JetBrains fork with a different quantization and an earlier llama.cpp baseline, not on upstream Strata or Ollama, so they are not a reproducible target.

[An earlier report](2026-12-25-strata-ollama-qwen4-not-testable.html) recorded this comparison as not testable, with no ratio, because expert packing failed. That failure is caused by this lab's merged file, not by a Strata–Qwen4 incompatibility: `llama-gguf-split --merge` rewrote all 912 tensors of the merged GGUF to rank 4, and Strata's packer correctly rejects that padded layout. Packing from Unsloth's original shards succeeds, and the comparison below runs on that pack.

The pre-registered rule decides before any result exists: a Strata arm at ≥1.5× the Ollama decode rate, with no worse malformed tool-call rate, is real and supports recommending a second serving path; 1.1× to 1.5× is real but smaller and supports no switch recommendation; a difference inside the load-to-load repeatability floor is null.

## Method

**Weights and the packing error.** `unsloth/Qwen4-35B-A3B-GGUF` UD-Q4_K_M ships as two original shards (SHA-256 checked against the Hugging Face API's `lfs.oid` for each file):

- Shard 1, `UD-Q4_K_M/Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf`: 23,664,328,800 bytes, SHA-256 `d37d19099ff3c2eebc58c0bea9e0919fb4a1a4697d61e6081660762489b5f433`; 911 tensors, canonical rank histogram `{1: 264, 2: 524, 3: 123}`, expert tensors rank 3 `[2048, 512, 256]`.
- Shard 2, `UD-Q4_K_M/Qwen4-35B-A3B-UD-Q4_K_M-00002-of-00002.gguf`: 11,520,258,240 bytes, SHA-256 `419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4`; one tensor, `per_layer_token_embd.weight`, rank 2 `[128, 160003584]`, IQ4_NL.

The Ollama model `hf.co/unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_M` is blob `sha256-80a11c8d4dbf47e431c1e99f27c9b4eb806897a2c66e73c153f4001140bd3ee2`, 35,184,602,624 bytes, 912 tensors. A header-only read shows all 912 tensors at rank 4 with trailing singleton dims (for example experts `[2048, 512, 256, 1]`, `per_layer_token_embd` `[128, 160003584, 1, 1]`). Per-tensor payload checksums match the two verified shards on all 912 tensors; only the header shapes differ. The padding is introduced by the merge step: `llama-gguf-split --merge` (llama.cpp 1.2.0, build 13368) rewrote every tensor as rank 4.

Preflight from shard 1 against pinned Strata v0.2.42, commit `64056e7d70b1a39ab2a69bb5bb33896e881a7bfd`: `qwen4_split_gguf.py` writes `trunk40.gguf` (1021 tensors, 40 trunk layers, 320 splits, `blk.40` stripped); `iq_pack.py --compat-bf16` writes `pack-trunk40` (901 tensors: 252 served natively, 382 converted, 302 compat BF16; the expert layout guard passes). The DFlash2 drafter from RadixArk/Qwen4-35B-A3B-Dflash2 @ `e2d57346` is packed with `dflash2_pack.py --q4_0 --q4_0-selector` to 222,655,488 bytes, 81 tensors, SHA-256 `af02d7e35c0f6f48124096cd695a823e15ae10e3c3770e63493dc8475ab946c3`.

Three claims carried into the redo were checked against the pinned source and the run:

- **(a) The YWtheGod/Strata `a3dfc86e` singleton-dim fix.** Confirmed as a separate commit that trims trailing singleton dims in `iq_pack.py` and `qwen4_split_gguf.py`; refuted as part of the pinned commit (`git merge-base --is-ancestor a3dfc86e 64056e7` fails). No patch is applied.
- **(b) Native GGUF packs need `--spec` ≥ 2 and still run prompt-lookup drafting with no drafter, printing an "MTP windows" line.** Confirmed at source level (`engine/src/program/generate.cpp:6995-7001` requires `spec >= 2`; `docs/QWEN4_35B.md:99-101` says lookup works without a drafter; `generate.cpp:22187-22189` prints the windows line whenever `lookup_max_t > 0`). Confirmed in the run: B1/B2 engine startup lines contain no `--mtp` and no `--draft`/`--draft-model`, the engine log reports `+0 MiB` for the draft head, and B1 accepted drafts (`219` of `686`).
- **(c) Unsloth's `{% generation %}` chat-template tags cause silent warm-up exits in some `server.py` builds.** Not established: the pinned frontend implements the tag and its startup test covers generation compilation; no silent warm-up exit occurs in this run (all 8 stages load and serve).

**Arms.** One GGUF, one card, 32,768 context per request, temperature 0, seed 35028, 128 output tokens:

- **A, Ollama.** Shared daemon 0.40.21, model above, `num_ctx` 32,768 per request, `draft_num_predict` 0 on the bench client (plain decode). Host-wide environment `OLLAMA_FLASH_ATTENTION=1`, `OLLAMA_KV_CACHE_TYPE=q8_0`. The daemon is never restarted or reconfigured.
- **B1, Strata with drafting off** (arm `strata`). Prebuilt engine tarball SHA-256 `80857f30…`, launched through `strata serve --profile`: `--pack pack-trunk40 --native trunk40.gguf --native-dense-gguf trunk40.gguf --ple-gguf <shard 2> --expert-profile expert-profile.bin --expert-cache auto --prefill 4096 --max-context 131072 --kv int8 --kv-resident 73728 --vram-reserve-mib 768 --spec 2`. Prompt lookup runs at the engine default `--lookup-max-t 12`.
- **B2, B1 with `--lookup-max-t 0`** (arm `strata-plain`). The flag is accepted and documented as `0 = off`, but suffix drafting (`--suffix-draft 3` default) still runs: `234` of `709` drafts accepted.
- **C, Strata with DFlash2** (arm `strata-dflash2`). B1 profile plus `--spec 5 --draft dflash2 --draft-model dflash2-q4-selector.pack --draft-tap block-input --draft-conf 0.5 --draft-fallback none`. The live startup line names that pack and its SHA-256 matches the pinned pack; drafts are accepted on every request (`1,024/1,341` and `1,032/1,384` across the two loads), and the engine reports windows up to 7 tokens and 449 MiB drafter VRAM with a 220.6 MiB draft head.

There is no strict plain-decode Strata arm in this run. B1 and B2 both accepted speculative drafts, so their throughput includes drafting.

**Ordering and prompts.** Schedule ABCCBA with two loads per arm, Ollama first and last: `ollama, strata, strata-plain, strata-dflash2, strata-dflash2, strata-plain, strata, ollama`. Five prompts committed in the driver's `experiments/qwen3next-engine-ab/prompts`, each requested three times per load: diverse 4K (4,205 server tokens), diverse 14K (14,318), repeated 14K (14,702), diverse 31K (31,696), repeated 31K (32,548), counting a distinct first-line nonce on every request. This is the existing driver's committed 4K/14K/31K prompt set; the originally planned 8k/32k/64k set is not used because the run was redirected to reuse the existing engine A/B driver. Thirty requests per arm, 120 total, all returning 128 tokens.

**Timing and the null.** Decode and prefill are the server-reported per-request rates (Ollama `/api/chat` eval fields; Strata OpenAI-response `timings.prompt_per_second` and `predicted_per_second`). For Strata, the reported timings match the engine log line (prompt ms, generated ms) on all 90 requests, within 0.2 tok/s prefill and 0.1 tok/s decode. The reported statistic is the median of a load's three requests, then the median of the two loads; ratios divide those medians. Distinct first-line nonces defeat prompt caching on every arm; Strata reports `cached_tokens = 0` and 0 reused tokens on all 90 requests, and Ollama does not expose a cached-token count.

The repeatability floor is the gap between the two loads of the same arm. The largest decode gap is 16.4% (`|L1 − L2| / min`: C, diverse 14K, 224.4 and 261.3 tok/s) or 14.12% in the `|L1/L2 − 1|` form; the largest prefill gap is 1.74% (A, diverse 4K). A ratio inside the floor is a null.

**Guards.** Concourse pipeline `qwen4-engine-ab`, job `engine-ab`, build #3 (ID 7417799, commit `8d43d75`), holds `gpu-lock` and writes its archive to S3 with read-back verified. Preflight passes; `ollama ps` is empty and the card idles at 902 MiB after every stage. Build 2 of the same pipeline failed in stage 2 on the 64 MiB/s swap-rate watchdog because the unprivileged task could not lock the 10.7 GiB PLE table; build 3 ran the bench task privileged with `ulimit -l unlimited`, as the lab's Strata runtime does, and no threshold was relaxed.

## Results

Decode tok/s, median of the two loads (prefill tok/s in brackets), followed by decode ratios to Ollama.

| Prompt (server tokens) | A Ollama | B1 Strata | B2 Strata, lookup off | C Strata + DFlash2 | B1/A | B2/A | C/A |
|---|---|---|---|---|---|---|---|
| diverse 4K (4,205) | 96.6 (3402) | 145.7 (3890) | 144.5 (3922) | 239.4 (3840) | 1.51 | 1.50 | 2.48 |
| diverse 14K (14,318) | 91.6 (3480) | 146.2 (4940) | 145.6 (4938) | 242.9 (4865) | 1.60 | 1.59 | 2.65 |
| repeated 14K (14,702) | 92.6 (3596) | 142.3 (5040) | 143.8 (5036) | 211.6 (4948) | 1.54 | 1.55 | 2.29 |
| diverse 31K (31,696) | 84.2 (3260) | 142.4 (5028) | 140.3 (5020) | 190.6 (4959) | 1.69 | 1.67 | 2.26 |
| repeated 31K (32,548) | 84.5 (3366) | 143.2 (5097) | 143.3 (5097) | 203.5 (5044) | 1.69 | 1.70 | 2.41 |

Median across the five prompts: A 91.6 / 3402, B1 143.2 / 5028 (1.56× / 1.48×), B2 143.8 / 5020 (1.57× / 1.48×), C 211.6 / 4948 (2.31× / 1.45×). Prefill ratios run 1.14–1.54× for B1, 1.15–1.54× for B2 and 1.13–1.52× for C; the 4K cell is the lowest (1.13–1.15×) and the two 31K cells the highest (1.50–1.54×).

Floors (largest load-to-load gap per arm, decode / prefill): A 2.5% / 1.74%, B1 5.6% / 1.27%, B2 1.7% / 0.30%, C 16.4% / 0.46%. No ratio lies inside the floor.

Memory is device-wide, not per process. Peak GPU memory during a stage: A 22.96 GiB, B1 23.24 GiB, B2 23.18 GiB, C 23.16 GiB of 24 GiB (95.7–96.8%), including about 0.9 GiB idle. Lowest host `MemAvailable` during an arm's requests: A 47.33 GiB, B1 19.12 GiB, B2 19.39 GiB, C 19.19 GiB, against 62.7 GiB total and 54.0 GiB at baseline. Loads take 10.1 s and 30.4 s for Ollama, 40.0 s and 30.0 s for B1, 34.0 s and 30.0 s for B2, 32.0 s and 30.0 s for C. Draft acceptance over all requests: B1 219/686 (31.9%), B2 234/709 (33.0%), C 2,056/2,725 (75.4%); A runs none.

The omp session replay and the malformed tool-call rate are **not measured**: the existing driver has no tool-call or omp-replay arm, so those rows are absent rather than zero.

![Decode tok/s per prompt for Ollama, Strata B1, Strata B2 and Strata C; bars are the median of two loads, black dots the two load medians.](files/2026-12-25-strata-vs-ollama-qwen4-3090/decode.svg)

## What the numbers say

Strata is faster than Ollama at every prompt length. The no-drafter arms decode at 1.50–1.70× Ollama and the gap grows with prompt length: Ollama falls from 96.6 tok/s at 4K to 84.5 at 31K while Strata stays at 140–146 tok/s. DFlash2 raises decode to 2.26–2.65× Ollama, with the widest load spread on the table (16.4% floor on diverse 14K). Prefill is also higher for Strata, 1.13–1.54× Ollama; at 4K the engines are close (1.13–1.15×), at 14K and 31K Strata prefills 1.38–1.54× faster.

Two qualifications decide what the decision rule can say. First, the 4K prompt sits on the 1.5× line: 1.51× and 1.50× by this statistic, and 1.49× and 1.50× when all six requests per cell are pooled (`analysis.json`), so the answer there depends on the median definition. At the other four prompts both no-drafter arms are clearly above 1.5× (1.54–1.70×), and DFlash2 clears it at all five. Second, the rule's ≥1.5× branch also requires a malformed tool-call rate no worse than Ollama's, and that condition is unmeasured here. The run therefore establishes the decode and prefill ratios; it does not close the switch-recommendation branch.

The B1 and B2 arms accepted 32–33% of their drafts, so part of their advantage comes from Strata's default suffix and prompt-lookup drafting rather than from plain engine speed. Strata without any drafting is not measured in this run.

## What this does not settle

- **Tool calls and real agent prompts.** No omp replay and no malformed tool-call rate were measured; the pre-registered "tool calls no worse" condition is untested. An earlier bespoke Arm A harness included scripted tool probes, but it was retired as not comparable when the run moved to the shared driver.
- **Plain-decode Strata.** B1 and B2 both run suffix drafting (`--suffix-draft 3` default). A strictly plain-decode arm was not run, so the no-drafter arms' gain cannot be split into engine speed and drafting.
- **Prompt lengths.** The committed prompts are 4K/14K/31K, not the planned 8k/32k/64k.
- **Output quality.** One quantization (UD-Q4_K_M), one card, one context (32,768), temperature 0, 128 tokens. Whether the engines produce equivalent-quality text was not assessed.
- **Floors.** Each arm's floor is one gap between two loads, not a distribution; the 16.4% figure is a single pair for C.
- **Memory attribution.** GPU and host memory are device-wide samples. The lower host `MemAvailable` under Strata (about 19 GiB against 47 GiB under Ollama) shows more host memory in use; it does not prove which tensors sit in RAM, and the placement of `per_layer_token_embd` under Ollama was not re-established.
- **The vendor figure.** JetBrains' 321 tok/s is from a fork, a different quantization and its own baseline; nothing here reproduces or refutes it.
- **Other builds.** DFlash2 loaded on this prebuilt release and this card; other releases, cards or quantizations were not tested.

## Cost

Calendar time from the original ask (24 December 2026, 20:15 PST, card `t_4bc94b62`) to this publication is about 19 hours. The corrected redo ran from 10:36 PST on 25 December to publication, about 4.7 hours, including the shard download, preflight pack, pipeline adaptation and one benchmark build.

Compute: one locked Concourse build, 8 stages and 120 requests, 15.4 minutes (922 s) including loads (10–40 s each), teardowns and the repeatability holds; 15,360 output tokens at 84–243 tok/s. Peak memory: 23.24 GiB of 24 GiB GPU (96.8%) and host `MemAvailable` down to 19.1 GiB of 62.7 GiB.

Failed work: build 2 of the same pipeline failed in stage 2 on the swap-rate watchdog because the task lacked memlock for the PLE table; one preflight pack attempt failed on a missing Python `regex` module in the tokenizer subprocess and succeeded once installed; an earlier bespoke Arm A harness (three builds) was retired as not comparable and is not reported. Disk: 35.2 GB of original shards, a 22 GiB trunk view, a 782 MiB pack and a 213 MiB drafter pack; all removed after the report.

## Files

- Data: [summary.json](files/2026-12-25-strata-vs-ollama-qwen4-3090/summary.json), [floor.json](files/2026-12-25-strata-vs-ollama-qwen4-3090/floor.json), [analysis.json](files/2026-12-25-strata-vs-ollama-qwen4-3090/analysis.json), [summary.txt](files/2026-12-25-strata-vs-ollama-qwen4-3090/summary.txt); raw [bench.json](files/2026-12-25-strata-vs-ollama-qwen4-3090/data/bench.json), [samples.jsonl.gz](files/2026-12-25-strata-vs-ollama-qwen4-3090/data/samples.jsonl.gz), [task-env.txt](files/2026-12-25-strata-vs-ollama-qwen4-3090/data/task-env.txt).
- Figure: [decode.svg](files/2026-12-25-strata-vs-ollama-qwen4-3090/decode.svg), drawn by [make_figure.py](files/2026-12-25-strata-vs-ollama-qwen4-3090/make_figure.py) from `summary.json`.
- Packing evidence: [unsloth-shard-header-dims.txt](files/2026-12-25-strata-vs-ollama-qwen4-3090/unsloth-shard-header-dims.txt), [ollama-blob-header-dims.txt](files/2026-12-25-strata-vs-ollama-qwen4-3090/ollama-blob-header-dims.txt), [gguf_dims.py](files/2026-12-25-strata-vs-ollama-qwen4-3090/gguf_dims.py), [split.log](files/2026-12-25-strata-vs-ollama-qwen4-3090/split.log), [pack-retry.log](files/2026-12-25-strata-vs-ollama-qwen4-3090/pack-retry.log), [drafter-pack.log](files/2026-12-25-strata-vs-ollama-qwen4-3090/drafter-pack.log).
- Launch config: [strata-profiles](files/2026-12-25-strata-vs-ollama-qwen4-3090/strata-profiles/baseline.json) (`baseline.json`, `baseline-plain.json`, `dflash2.json`), [vars-qwen4-strata.yml](files/2026-12-25-strata-vs-ollama-qwen4-3090/vars-qwen4-strata.yml), and the model-generic [pipeline](files/2026-12-25-strata-vs-ollama-qwen4-3090/qwen3next-engine-ab-pipeline.yml), which needs the lab's gpu-lock pool, S3 and model mounts.
- Prompts as sent: [prompts/](files/2026-12-25-strata-vs-ollama-qwen4-3090/prompts/P1-diverse-4k.txt) (five files).
- Code: `genops-pipelines` branch `wt/t_8e23639a` at commit `dc36d9e` (`experiments/chonk-95b/ci/bench_driver.py`, `experiments/qwen3next-engine-ab/ci/summarize_ab.py`).
- Archive: `s3://blades68-crew-groups/qwen4-strata-ab/qwen4-strata-ab-20261225T224341Z-b0.tar.gz`, SHA-256 `c5c96d27c091729a1f2116235e0ae99a564ca5688e58c6a42eaa374a1743dbb3`, read back by the pipeline; Concourse build logs for `qwen4-engine-ab/engine-ab` #3 (ID 7417799) require lab access.
