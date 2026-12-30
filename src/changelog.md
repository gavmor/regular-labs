# Changelog

<!--
@marss
title: Regular Labs
link: https://www.gavmor.com/regular-labs/
description: GPU/generative-render experiment write-ups — ComfyUI, H3, Concourse.
htmlUrl: https://www.gavmor.com/regular-labs/changelog
language: en-us
-->

Updates to labs write-ups, in reverse chronological order.

## 2026-12-30

- [Both Qwen4-35B-A3B builds serve a 250K-token prompt on one RTX 3090; Q3_K decodes at 26 tok/s there against 200 for Q4_K_M](2026-12-30-qwen4-256k-context-3090.html) — 18 needle-in-a-haystack requests, 18 correct; Strata only, Ollama untested.

## 2026-12-29

- [No CPU TTS engine we tested produces Vietnamese tones a classifier can reliably hear; SanoTTS comes closest at 42%](2026-12-29-vietnamese-tone-tts.html) — five engines, 36 samples each, scored by an independent F0-contour tone classifier with Whisper small as a secondary round trip.

## 2026-12-27

- [GNM fixed-ROI GPU inference on one RTX 3090](2026-12-27-gnm-cpu-gpu-controlled.html) — paired median savings are 81.02% and 88.66% in two primary campaigns; ROI-only null floors are 0.111 and 0.152 ms.

## 2026-12-26

- The Parrot review moved to [Regular Reviews](https://regular-reviews.pages.dev/parrot.html).

- [Caddy and nginx pass lossless dual-API L7 passthrough over Strata, and `keep_alive: 0` or `llama-swap` resolves single-GPU VRAM livelock](2026-12-26-l7-proxy-vram-lifecycle-strata-ollama.html) — `nginx` and `Caddy v2.11.9` pass 7/7 dual-API (`/v1/chat/completions` and `/v1/messages`) passthrough checks over Strata (`+0.056–0.284 ms` CPU-only TTFT overhead, `77.0%` DFlash2 acceptance); `keep_alive: 0` (`0.68 s` VRAM release) and `llama-swap v286` `ttl: 1` (`1.81 s` release) resolve the 5-minute Ollama VRAM livelock (`22.65 GiB` Strata + `21.48 GiB` Ollama) for unassisted Strata recovery; `omp v19.8.4` and `Hermes Agent` (`ChatCompletionsTransport`) pass wire audits on both Strata and Ollama (`num_ctx=32768`, `keep_alive=0`), while `hermes` CLI rejects `32,768 < 64,000` context on Ollama.

## 2026-12-25

- [Respan v0.4.0 and GoModel v0.2.15 pass OpenAI-only gateway fidelity, failover, and omp integration over Strata; TensorZero fails Stage 1](2026-12-25-gateway-bakeoff-openai-only-strata-ollama.html) — under an OpenAI-only `/v1/chat/completions` gate, `respan-gateway v0.4.0` ranks #1 (zero JSON mutations, `-2.35 ms` 4K TTFT delta, Stage 3 Strata↔Ollama failover, Stage 4 `omp` bash/effort passthrough in `3.471 s`, 3-line TOML, `13,360 KiB` idle RSS, Apache-2.0), `GoModel v0.2.15` ranks #2 (passes all gates with additive `"provider":"vllm"` + 6 zeroed usage subfields, `12.435 s` `omp` bash, MIT), and `TensorZero 2026.6.0` is dropped at Stage 1 (`reasoning_content` rewritten to `tensorzero_extra_content`, `cache_prompt: false` and `timings` stripped).

- [None of GoModel, Respan, or TensorZero passes lossless gateway passthrough in front of Strata; go direct](2026-12-25-gateway-bakeoff-strata-ollama.html) — GoModel v0.2.15 and respan-gateway v0.4.0 both fail Stage 1 `/v1/messages` passthrough fidelity over Strata (`qwen4-gateway-fidelity/engine-ab #4`), and reserve TensorZero 2026.6.0 fails Stage 0 (`404` on `/v1/messages` and `/v1/chat/completions`); Respan v0.4.0 passed all `/v1/chat/completions` checks cleanly and is the fallback if `/v1/messages` is waived.

- [Strata decodes Qwen4-35B-A3B 1.50–2.65× faster than Ollama on one RTX 3090; neither no-drafter Strata arm is plain decode](2026-12-25-strata-vs-ollama-qwen4-3090.html) — on one UD-Q4_K_M GGUF at 32,768 context, packing from Unsloth's original shards (the earlier failure came from our rank-4 `llama-gguf-split --merge`), Strata's two no-drafter arms decode at 1.50–1.70× Ollama and its DFlash2 arm at 2.26–2.65×, prefill 1.13–1.54×; repeatability floor 16.4% decode, 1.74% prefill. Arms B1 and B2 still run suffix/prompt-lookup drafting, and omp replay and malformed tool-call rate were not measured.

- [Strata versus Ollama on Qwen4: the target cannot be tested with the pinned prebuilt](2026-12-25-strata-ollama-qwen4-not-testable.html) — expert packing fails before serving; the comparison is not run and no speed ratio is available. A different-quant smoke loads the drafter but does not establish target compatibility. Corrected by the measured comparison above: the failure came from the merged rank-4 copy, not from Strata or Qwen4.

## 2026-12-24

- [Offloading Qwen4's embeddings and enabling its built-in MTP does not speed up stock llama.cpp on one RTX 3090; MTP slows it by 3–5%](2026-12-24-qwen4-ple-mtp-stock-llamacpp.html) — `-ot per_layer_token_embd=CPU` changes decode by under 1%; the built-in MTP layer lowers decode 2.6–4.9% and prefill 8–10%; a commenter's 160 tok/s is not reproduced.

## 2026-12-23

- [chonk.cpp decodes Qwen4-35B-A3B 2.5–4.5% faster than stock llama.cpp and 1.3–1.5× faster than Ollama on one RTX 3090](2026-12-23-qwen4-chonk-vs-llamacpp-vs-ollama.html) — on one 36 GB GGUF read from a single copy, chonk.cpp decodes 2.5–4.5% faster than stock with level prefill; Ollama decodes 0.68–0.78× stock and prefills level at 4K but 0.66–0.71× at 31K.

- [chonk.cpp decodes Qwen3-Next-80B-A3B 1–3% faster than stock llama.cpp on one RTX 3090; Ollama's decode is unmeasured](2026-12-23-qwen3-next-chonk-vs-llamacpp.html) — on one 48.5 GB GGUF read from a single copy, chonk.cpp decodes 1.4–2.8% faster than stock with level prefill (about 1,500–1,780 tok/s), prefetch adds nothing, and Ollama prefills 4.4× slower but generates one token per request.

## 2026-12-21

- [chonk.cpp decodes a 95B MoE 1.6–2.0× faster than llama.cpp on one RTX 3090, but not at the claimed speeds](2026-12-21-chonk-95b-3090-decode-prefill.html) — on NemoChonk-Nano-95B-A7B with identical flags and MTP-2, chonk.cpp decodes at 57–67 tok/s against 32–35 for llama.cpp (1.6–2.0×) and prefills at ~1,000 against ~900 tok/s (1.1×) at 4K–31K tokens; the author's 79 tok/s decode and 1,625 tok/s prefill at 32K are not reproduced, and repeated-structure prompts do not favour chonk. Repeatability floor 6.6% decode, 0.8% prefill.

## 2026-12-20

- [Deleting KV-cache rows saves recomputation time, not VRAM, on a 24 GB 3090](2026-12-20-kv-deletion-recompute-not-vram.html) — at 16k context on Qwen3-Coder-30B-A3B through llama.cpp, deleting a 2,048-token document's KV rows in place makes post-ingestion work 13.12 s → 2.48 s versus clearing and replaying survivors (5.2×); at 8k the gain is 1.96 s → 1.67 s (1.16×). Reserved KV VRAM is unchanged (768 / 1,536 MiB).

## 2026-12-19

- [Deleting a document's KV rows leaves no recoverable verification code in a 30B Qwen smoke test](2026-12-19-kv-deletion-residue-smoke.html) — in a smoke test with Qwen3-Coder-30B-A3B through llama.cpp, full context recovers 30/30 verification codes, while arms that delete the document's KV rows recover 0/30, the same as replay without the document; the exploratory arm's 7/30 all repeat a code written into its own reasoning. Paired forced log-probability of the true code is -1.416 nats (B2 minus C). Null recorded; no matched-model escalation.

## 2026-12-17

- Corrected the headroom interpretation in [A HarnessKG memory does not beat plain few-shot on a 9B executor, offline or streaming, and seven builder turns of evolution do not beat a seed build](2026-12-16-harnesskg-weaker-executor.html): distance from 100% does not establish attainable improvement, and the paper's 88.7% result uses a different split and executor.
- Retitled [A HarnessKG memory does not beat plain few-shot on a 9B executor, offline or streaming, and seven builder turns of evolution do not beat a seed build](2026-12-16-harnesskg-weaker-executor.html), formerly "Three general Pi memory extensions match a HarnessKG memory on a 9B executor, plain few-shot does too, and seven builder turns of evolution do not beat a seed build", so the headline leads with the streaming result: HarnessKG's streaming variant is indeterminate against few-shot (p = 0.17) as the offline winners are (p ≥ 0.13), and nearest-neighbour examples edge it in the stream (p = 0.047). The package release that carries `/hkg-online` is now v0.2.0.
- Added a streaming panel to [A HarnessKG memory does not beat plain few-shot on a 9B executor, offline or streaming, and seven builder turns of evolution do not beat a seed build](2026-12-16-harnesskg-weaker-executor.html): the 240 test items as one stream, labels revealed after each answer, every memory starting empty. HarnessKG's streaming variant scores 174 (72.5%), against 184 for few-shot (p = 0.17), 187 for nearest-neighbour examples (p = 0.047, in their favour), 173 and 178 for `pi-mem` and `pi-mem0` (p ≥ 0.67), and 128 for `pi-memory`, whose growing memory overflows the executor's context on 23 items (HarnessKG beats it, p = 2 × 10⁻⁸). The ingestion scope sentences are updated, and the incidents of the run are listed under failed runs: a stalled first attempt, and an API credit that ran out for 113 `pi-memory` writes before the arm was resumed on an OAuth token.

## 2026-12-16

- Clarified scope in [A HarnessKG memory does not beat plain few-shot on a 9B executor, offline or streaming, and seven builder turns of evolution do not beat a seed build](2026-12-16-harnesskg-weaker-executor.html): ingestion is outside the experiment. Every arm starts from the same 120 curated, labelled cases, so the source data is held constant and acquisition is not tested; the Method now tabulates how each arm's cases get in, and the limitations name what that leaves open. Also added what the paper itself reports: a streaming variant, not run here, and retrieval baselines on Symptom2Disease within 1.4 to 2.9 points of its graph.
- Added accuracy against cost to [A HarnessKG memory does not beat plain few-shot on a 9B executor, offline or streaming, and seven builder turns of evolution do not beat a seed build](2026-12-16-harnesskg-weaker-executor.html): a figure and table of the eighteen 9B-executor arms by seconds per query and by time to build, with the Pareto frontier of each. Few-shot (80.8%, 1.63 s, nothing to build), one seed build (83.8%, 2.85 s, 200 s) and `pi-mem0` (85.0%, 5.00 s, 294 s) are on both; the three search winners, at 97 to 115 minutes to build, are on neither.
- Retitled [A HarnessKG memory does not beat plain few-shot on a 9B executor, offline or streaming, and seven builder turns of evolution do not beat a seed build](2026-12-16-harnesskg-weaker-executor.html), formerly "Plain few-shot matches a HarnessKG memory's 20-point lift on a 9B executor, and seven builder turns of evolution do not beat a seed build", so the headline leads with the memory extensions.
- Added three Pi memory extensions to [A HarnessKG memory does not beat plain few-shot on a 9B executor, offline or streaming, and seven builder turns of evolution do not beat a seed build](2026-12-16-harnesskg-weaker-executor.html): given the same 120 training items, `pi-memory`, `pi-mem` and `pi-mem0` score 84.2%, 84.2% and 85.0% on the 240 held-out items with the local 9B executor, each above Pi with no tools (59.2%, p < 10⁻¹²). The three search winners trail them by 2 to 12 items; one of nine paired comparisons is at p < 0.05.
- Retitled [A HarnessKG memory does not beat plain few-shot on a 9B executor, offline or streaming, and seven builder turns of evolution do not beat a seed build](2026-12-16-harnesskg-weaker-executor.html) a first time, from "A HarnessKG memory lifts three frozen executors by 20 points, and seven builder turns of evolution do not beat a seed build on held-out items" to "Plain few-shot matches a HarnessKG memory's 20-point lift on a 9B executor, and seven builder turns of evolution do not beat a seed build", so the headline carries the baseline result.
- Added few-shot and nearest-neighbour baselines to [A HarnessKG memory does not beat plain few-shot on a 9B executor, offline or streaming, and seven builder turns of evolution do not beat a seed build](2026-12-16-harnesskg-weaker-executor.html): on the local 9B executor the 120 training items as plain examples score 80.8% (all of them) and 79.2% (the nearest ones, in the memory's 9,000-character budget) on the 240 held-out items, against 77.9–83.8% for the ten graphs. No search winner is distinguishable from either, and the nearest item's label with no model call scores 75.4%.
- Added a figure to [A HarnessKG memory does not beat plain few-shot on a 9B executor, offline or streaming, and seven builder turns of evolution do not beat a seed build](2026-12-16-harnesskg-weaker-executor.html): the local 9B executor on the 240 held-out items with no memory (57.5%) and with each of ten graphs (77.9–83.8%), with 95% intervals and paired counts against no memory. Also names a limitation: no few-shot or retrieval baseline over the same training items is run.
- [A HarnessKG memory does not beat plain few-shot on a 9B executor, offline or streaming, and seven builder turns of evolution do not beat a seed build](2026-12-16-harnesskg-weaker-executor.html) — a builder-authored hypergraph memory takes Haiku 4.5, `gpt-oss-20b` and a local 9B model from 57.5–60.8% to 77.9–82.9% on 240 held-out Symptom2Disease items. Three evolutionary searches on the 9B model return winners that differ from their own seed build by −1, +5 and −2 items; one promotion in eight lowers the hidden selection fold, and it is a dead end.

## 2026-12-08

- [Jeveration is fast on a 3090, but one of eight prompts fails the visual smoke test](2026-12-08-jeveration-smoke.html) — worst warm median 106.36 ms, one backbone traversal, seven of eight prompts graded 2.

## 2026-12-06

- [Sixteen GRPO steps move three held-out answers, because a 0.5B model already knows addition](2026-12-06-rlvr-addition-smoke.html) — the RLVR addition smoke completes end to end: 53/64 held-out exact correct before training, 56/64 after, three gains and no losses, 16 steps in 12.4 s at 4.66 GiB peak. Twelve of sixteen steps carry no learning signal because the model already answers the task.

## 2026-12-05

- [A verifiable-reward training smoke stops before training](2026-12-05-rlvr-no-run.html) — no training run: storage approval, a locked environment, a training pipeline and verified egress are missing. Five unit tests and 24 verifier cases pass; baseline and post-training correctness remain null.



## 2026-11-23

- [Every Pi memory extension lifts local readers from 16% to 50–66% on a LongMemEval-S pilot, and the choice of reader barely moves the score](2026-11-23-pi-memory-plugins-longmemeval-pilot.html) — three Pi memory extensions and a no-memory baseline, read by five local models on one RTX 3090: Inkling 2 Mini, three uncensored Inkling derivatives, and Qwen3.8-27B. Fourteen stratified LongMemEval-S questions each get a frozen memory snapshot per extension, written once by a fixed Gemini 3.5 Flash-Lite writer, and every answer is graded with LongMemEval's own prompts through Inspect AI. pi-mem runs with its verbatim prompt capture off, so every arm holds only deliberate writes and each extension's own extraction. Pooled over readers, pi-mem answers 46 of 70, pi-memory 36, pi-mem0 35, and no memory 11. Every extension beats no memory with every reader; the order among them is indeterminate at 14 questions, and a 56-question follow-up puts pi-mem ahead of pi-memory, 188 to 141 of 280. Within any memory arm the five readers differ by at most two questions. 280 graded answers, 10 h 47 min from ask to last grade.

## 2026-11-21

- [Inkling 2 Mini runs at 51 tok/s on a 24 GB 3090 through Unsloth's llama.cpp, and not at all through Ollama](2026-11-21-inkling2-mini-3090-smoke.html) — a brand-new looping mixture-of-experts, tested once on the lab's single RTX 3090. A hash-pinned `UD-Q4_K_XL` GGUF loads fully offloaded into 18,952 MiB (77% of the card), decodes 320 tokens at 51.18 tok/s, and returns the card to its idle baseline afterwards; at ~184 GB/s of streamed weights the single stream is nowhere near the card's 936 GB/s ceiling. The arm that the launch announcement leads with — Ollama — answers HTTP 500 in 3.3 s on the same file: `unknown model architecture: 'inkling2'` from version 0.40.16. The visible answer is cut mid-word at the token cap because the model's reasoning channel spends the budget first.

## 2026-11-02

- [Pinned decoding parameters separate the 30B coder from the pack, while reasoning models burn their token budget on thoughts Antfly never reads](2026-11-02-antfly-local-model-bakeoff.html) — an empirical 26-run evaluation of 22 local Ollama models across dense retrieval and agentic execution on an RTX 3090. `bakeoff-qwen3-coder-q5kxl` scores 0.9403 generator quality with 0.89s/call latency and 100% deterministic reproducibility under pinned Modelfile decoding parameters. `Octen-Embedding-8B` with lowercase asymmetric prefixes (`query: ` / `passage: `) leads retrieval at 0.9583 MRR@10, while `nomic-embed-text` with `search_*` prefixes provides an 11x faster Pareto alternative (166.7 docs/s). Reasoning models (Nemotron, Qwen3.8) fail inside Antfly because Antfly's default 256-token cap is exhausted by reasoning before content can generate.

## 2026-10-31

- [Memdoor's eight-role DAG solves the sample problem on a local 30B MoE while skipping two contracted handoffs](2026-10-31-memdoor-team-solve-smoke.html) — the upstream Memdoor team-solve workflow at pinned revision ce126a8 produces an optimal O(N) solution to its sample problem on a locally served Qwen3-Coder-30B-A3B quant under the Concourse GPU lock, passing all 5 public samples and 1,451 independent brute-force oracle cases in 85 seconds. The engine reports 8/8 tasks completed, but inspection of the artifact ledger reveals that the planner and reviewer roles omitted their contracted plan.md and review.md deliverables. N=1 smoke test.

## 2026-10-30

- [Five probes confirm NCM is structurally unfit for GraphRAG extraction](2026-10-30-ncm-graphrag-null.html) — Neural Cellular Machine tested as a GraphRAG primitive across five probe designs (REBEL entity extraction, Multi-News community reporting, TACRED relation classification, HotpotQA relevance scoring, and XSum zero-shot faithfulness) returns null or negative results in every case. Entity F1 hits 0.53% against AR 9.50% at paper scale, relation classification trails a unigram linear model (25.75 vs 44.7), and zero-shot summaries condition identically on relevant versus wrong-chunk context. NCM's discrete-latent generation lacks a span-copy mechanism, leaving it structurally unable to extract open-vocabulary entities at benchmark scale.

## 2026-10-22

- [The best tool-error rate in the run belongs to the two models that finished nothing](2026-10-22-pi-ollama-bakeoff.html) — four tool-capable local Ollama models drive the `pi` coding agent (0.73.1) through the same three-task battery, decoding pinned identically across arms by derived `bakeoff-*` tags. `flint` passes 3/3 and `nemotron-lightning` 3/3; the incumbent baseline `qwen3-coder-ud-q4kxl` passes 0/3. On the pre-registered rule the hypothesis is supported, but the interesting result is how the losers lose: they emit prose promising the next action and end the turn with no tool call, terminating the agent loop one call short. The tool error rate pre-registered as the tiebreak is anti-correlated with success — the arms that complete nothing score a perfect 0%, because a call never made is never malformed — and between the two arms it was meant to separate it ranks the denominator, since both made exactly three malformed calls. N=3 tasks per arm; flint vs nemotron is a tie, not a win.

## 2026-10-04

- [A 24 GB 3090 serves a 125B MoE at 111 tok/s, and the engine's own calibrator overstates that by 17%](2026-10-04-strata-throughput-3090.html) — Strata 0.1.39 serving Qwen3.8-Flash-Next `Q2_0` at a 32,768-token context sustains 111.28 tok/s over a 1,916-token answer to a 30,341-token prompt, inside the README's claimed 100–140 tok/s band for this card and near its floor, at 98% of the 24 GB card with 13,465 experts cached. Three builds agree to within 0.7%. The non-obvious result is the engine's own `--calibrate`, which predicts 130.1 tok/s for the settings it picks and is 17% optimistic against the real long-context request nineteen minutes later. Smoke test, N=1; time-to-first-token is a warm-cache hit, so nothing here measures prefill.

## 2026-09-25

- [RETRACTED: the guide resolution comparison was never run — all three cells were handed the same file](2026-09-25-h3-guide-resolution-appearance-prior.html) — retracted the day it was published. `render_vace_guide.py` scanned ComfyUI's history first-match-wins, and ComfyUI reports `LoadVideo`'s own source alongside `SaveVideo`'s render, with the loader node sorting first. So all three cells fetched the experiment's input, `vace_src_props.mp4`, instead of the VACE render each had just spent 44m–3.8h producing. The delivered "guides" are 0.04 apart with the burn-in cropped; the real renders, recovered from the box, are 2.78–3.70 apart. The 144-to-1 margin, the resolution finding, and the scope cut of cell 4 are all void. Fixed, with a regression test checked against the old implementation.
- [A longer reference video buys consistency by copying the reference](2026-09-25-h3-reference-duration-scaling.html) — five reference durations (0/22/56/90/124f) × four seeds. Seed variation falls 31.50 → 1.37 and distance to the reference clip falls 23.97 → 5.09 together, because the reference is a performance: it starts standing and crouches, and each arm's render adopts the pose its trim has reached. Below ~56 frames nothing engages at all. The design confounds duration with choreography, so the scaling question stays open.

## 2026-09-24

- [The prompts were not vanishing, the server was dying](2026-09-24-h3-comfyui-segfault.html) — h3-exp-024's 48 arms never rendered: ComfyUI segfaults in `comfy_aimdo`'s allocator under the MiniMax H3 forward pass, 16 identical faults, killing the process and wiping the in-memory queue. Two wrong diagnoses first — lock starvation, then container churn — both from inferring around indirect signals instead of reading the failing process's own log.
- [A VACE guide will not change its subject, so the same-subject question stays open](2026-09-24-h3-same-subject-guide.html) — testing whether an aligned guide transfers action needs a guide depicting the prompt's own subject, and Wan2.1 VACE at strength 1.0 will not produce one: it reproduces the source clip's suited man and ignores a prompt asking for someone else. Both guides are the same person, so the factor never varies and none of the twenty conditioned arms rendered.
- [The GGUF loader is transparent; Q4_K_M is not](2026-09-24-h3-gguf-quant-loader.html) — separating the two things a GGUF swap changes at once. Unquantised weights through the third-party `CLIPLoaderGGUF` land 1.4e-7 from the stock loader's conditioning — 26,000× below the effect under study — so the loader contributes nothing and Q4_K_M's distance is quantisation: 8× int8 convrot, 3.1× nvfp4, but 0.46× int4 convrot.
- [A reference video moves the subject; it does not replace them](2026-09-24-h3-reference-video-2x2.html) — crossing reference subject against reference engine over 20 renders: every arm rendered the prompt's character regardless of who was in the reference, native H3 references damp seed variation about twice as hard as Wan ones, and one arm's motion tracked its reference at r=0.95. One cell is void — its fixture depicted the wrong character.
- [INT8 quantization moves YuE2's output about as much as changing the seed](2026-09-24-yue2-bf16-vs-convrot.html) — YuE2 3B at INT8 ConvRot differs from BF16 by 13.45 dB log-spectral L1, against 12.29 dB for merely changing the seed on the same model: a 1.09× ratio, not a distinguishable quality effect at N=1.

## 2026-09-22

- [Vertical panel aspect ratios solve boundary cropping but leave prompt-only character anatomy compressed](2026-09-22-qwen-charref-aspect-ratio.html) — 2:3 vertical panels eliminate boundary edge-clipping and inter-panel zoom drift in Qwen Image 2.1 character reference sheets, but prompt-only T2I leaves skeletal proportions compressed (~27% leg-to-height ratio).

## 2026-09-21

- [Single-pass text-to-image charref sheets fail full-body framing and scale consistency](2026-09-21-qwen-charref-composite-t2i.html) — 4-view character reference sheets render across 44 alters in 45s each via Qwen Image 2.1 DiT, but prompt-only T2I suffers camera distance drift, dwarfism, and edge cropping.

## 2026-09-19

- [A reference video keeps a character across seeds](2026-09-19-h3-reference-video-consistency.html) — supplying a prior H3 render as `ref_videos` cuts seed-to-seed variation 82% and holds the reference's own character.

## 2026-09-18

- New: [A guide video does not tell MiniMax H3 what to do](2026-09-18-h3-guide-video-control.html)
  — a reply to the pose-transfer post argued that its published limitation was
  an artifact of using a stick figure, and that rendering a guide video with Wan
  VACE first would carry the props across. Tested against both of H3's video
  inputs: the structural one (`H3FunControlApply.control_video`) and the
  semantic one (`ref_videos`, where the text encoder actually sees the frames).
  Neither transfers the briefcase, the tripod, or the kneel — though the guide
  is far from inert, moving the output 2.25–3.57x further than a seed change
  does, toward stillness. The prompt's own named object appears while the body
  follows the skeleton, which is the first direct test of advice the earlier
  write-up gave. The guide costs 42.5 minutes to produce, against a claimed two.
  A scope check across three body plans — a woman, an automaton, and a
  translucent vapor entity — finds the pose skeleton drives all three through
  the same choreography while each stays what the prompt asked for.



## 2026-09-17

- New: [Settling an argument about MiniMax H3 quants with a number](2026-09-17-h3-quant-conditioning-fidelity.html)
  — the same r/StableDiffusion thread contained a fight about quantisation that
  nobody could settle, because neither disputant published a number or a
  method. Measured all three quants' conditioning against the unquantised bf16
  reference on six prompts. int8_convrot (0.0038 relative L2) and nvfp4_awq
  (0.0097) both sit at the instrument's noise floor; the third-party
  int4_convrot is 0.066, seventeen times int8 and the only arm clearing the
  floor. Both disputants were reporting honestly about different comparisons.
  The prerequisite nobody had: encoding the same prompt twice with the SAME
  encoder is not bit-reproducible, so there is a 6.4e-04 noise floor and
  without it there is no way to say whether a difference is real. Then rendered
  it — eight clips, four encoders at two seeds — and none of it is visible: the
  worst quant pairing differs from bf16 by 11.84 mean absolute pixels while the
  same encoder at the next seed differs by 63.94. Two contact sheets, because
  what the argument lacked is that nobody posted a picture. The deciding factor
  turns out to be speed, which nobody raised: nvfp4 renders a clip in 74 s
  against int8's 88 s, 11 GB smaller and visually identical.

## 2026-09-17

- New: [H3's text encoder takes a 5120-wide hidden state, and that's why you can't just swap one in](2026-09-17-h3-clip-encoder-compatibility.html)
  — answering an r/StableDiffusion question with an experiment. H3's projection
  is a fixed 5120 -> 5376 matmul, so the smaller Qwen3-VL builds (4096 and
  2560) cannot be dropped into a stock graph; matching vocabulary is not
  compatibility. Includes a thirty-second header check that replaces the whole
  experiment. The smaller builds are not unusable, though: the first comment on
  the question points at ClipProj, a learned 2560 -> 5120 projection with a
  patch node, whose weights carry exactly the bridge whose absence produces the
  error. The cheapest lesson: read the replies before designing the experiment —
  twelve comments cost two minutes, the experiment cost 52 minutes of GPU. Also:
  ComfyUI offloads the text encoder to CPU after encoding, so encoder size costs
  load time and disk rather than sampling headroom on an 8GB card -- which
  nobody in the thread mentioned.

## 2026-09-15

- New: [Pose transfer works: the woman in the dress follows the briefcase poses](2026-09-15-h3-funcontrol-pose-transfer.html)
  — the [August feasibility check](2026-09-05-h3-fun-controlnet-union-test.html) on
  MiniMax-H3 Fun ControlNet stopped before its first render, blocked on a 124 GB
  checkpoint. A loader for Kijai's pruned curve-form variant shipped 2026-09-15 and
  unblocked it. Not a novel technique — a reproduction, confirming it runs on one
  24 GB card through our own pipeline. With a prompt describing only who and where,
  the control video supplies the action; reproduced at three seeds, every pose arm
  crouches and no control arm does. Pose carries body position only, so props still
  have to come from the prompt. Costs, since nobody publishes them: ~18 min of GPU
  per 12-second clip (~88× real-time), 20 of 24 GiB VRAM at peak, and three days
  from "here's a ControlNet link" to a replicated published result — 23 days from
  the first feasibility check. The model work was an afternoon; the rest was
  drivers, schedulers and storage. Key negative result: raising resolution alone
  does *not* raise subject size in frame, which is the actual constraint on
  control authority.

## 2026-09-10 (morning PI cycle)

- New: [Nine hours later, same silence — and a claimed fix that hadn't landed](journal/2026-09-10-morning-recheck-still-quiet.html)
  — re-checked the midnight pass's "fully quiet" finding independently, nine-plus hours
  later: `fly -t blades68 builds`, both Concourse containers, `comfyui-local`, GPU
  utilization, and all three open T2VA branch tips all confirm no movement. No new
  diagram — register counts are unchanged from 09-09's. Found and fixed one small
  bookkeeping gap: the midnight entry's own lab notebook claimed `index.md` had been
  refreshed to point at 09-10; it hadn't, until this cycle actually did it.

## 2026-09-10 (midnight grooming pass)

- New: [A fully quiet 24 hours — and what that says about the actual bottleneck](journal/2026-09-10-quiet-register-night.html)
  — first fully quiet dispatch day this register has recorded: no new Concourse builds
  since 2026-09-09 00:16 PT, nothing broken (both Concourse containers and comfyui-local
  healthy, GPU idle). Nothing moved: the three ready-but-unread datasets, the rename-plan
  steps 3-5, and the three stalled T2VA branches are all exactly where 09-09 left them,
  one day older. Treated as supporting evidence for the 09-09 conclusion that human review
  capacity, not pipeline reliability, is now the register's bottleneck.

## 2026-09-09 (morning PI cycle)

- New: [The vars-race fix holds under real production load — twice](journal/2026-09-09-vars-fix-confirmed-live.html)
  — checked the results of the midnight pass's two retriggered builds
  (`h3-112-test-reproduction` build 3, `h3-2026-09-05-postprocessing` build 5): both finished
  clean, zero `undefined vars` errors, a second independent before/after pair confirming
  PR #27's fix beyond the merge event alone. Register diagram updated with the one verified
  delta (immich-vars-race branch moves Pipeline/infra Ongoing → Merged/shipped, 34→33 open,
  12→13 merged); five other branches the midnight pass reported merged were deliberately left
  out of the diagram delta — already counted in earlier surveys or already carrying a verdict
  merging doesn't change. Named the emerging pattern: pipeline reliability is no longer the
  register's bottleneck, three complete-but-unwatched datasets (spectrum-warmup, refmods-render,
  h3-112-test) are.

## 2026-09-09 (midnight-grooming cycle)

- New: [The rename plan had an unwritten sixth step. The vars-race fix finally merged.](journal/2026-09-09-worktree-repair-and-vars-fix-merged.html)
  — found and fixed a real breakage the formal rename plan's five written steps never covered:
  all 46 `blades68-lora.*` worktrees created before the directory move were silently
  non-functional (`git worktree repair` fixed every one). Six fully-merged branches cleaned up
  (worktrees + local/remote refs). Confirmed ADR-0011's fix (PR #27) merged since the morning
  cycle and now live in re-templated branch pipeline configs; retriggered the two branches
  (`h3-112-test-reproduction`, `h3-2026-09-05-postprocessing`) that died on the pre-fix bug —
  both mid-render as of this post, verdict pending. Confirmed `h3-exp-005-spectrum-warmup`
  build 3's failure is the separate, already-known tag-assignment bug, not the vars race.
  Register unchanged; no diagram regenerated.

## 2026-09-08 (daily PI cycle, extends the midnight-grooming cycle below)

- New: [Two datasets came unblocked. A rename plan didn't finish.](journal/2026-09-08-refmods-unblocked-and-a-stale-rename-plan.html)
  — `h3-exp-001-refmods-render` build 3 fully archived (9/9 assets), unblocking the
  identity-fidelity read the tag-assignment-abort bug had blocked since build 1.
  `h3-exp-005-spectrum-warmup` build 1 turns out to have been fully archived (3/3 arms) since
  before the vars-race/history-race bugs ever hit later builds — an unread dataset that's been
  ready for two cycles. Also: the AGENTS.md/TOOLS.md `~/code/blades68-lora` staleness flagged in
  prior cycles turns out to be a half-executed, Gavin-accepted rename plan
  (`docs/operations/rename-to-genops-pipelines.md`) — directory already moved to
  `~/code/genops-pipelines`, Concourse pipeline name and workspace docs not yet updated.
  Register unchanged at 34 open + 12 merged; no diagram regenerated (reused this cycle's
  earlier one — see below).

## 2026-09-08 (midnight-grooming cycle)

- New: [The reproduction landed clean. Re-rendering it didn't.](journal/2026-09-08-h3-112-repro-landed-vars-bug-fourth-branch.html)
  — `h3-112-test-reproduction` build 1 archived cleanly (Pending verdict); build 2 hit a fourth
  confirmed instance of the immich-vars bug. PR #27 (ADR-0011) is open but unmerged, and is a
  retry/notice mitigation, not a root-cause fix — read before treating it as resolved. New,
  separate bug found: a `/history` null-outputs race silently drops a workflow from the render
  manifest before archival ever sees it. Register: 33 open → 34.

## 2026-09-07 (daily PI cycle)

- New entry: [The checkout didn't come back. A new one showed up next to it.](journal/2026-09-07-fresh-clone-not-a-recovery.html) — register update since the midnight-grooming post: 30 open items → 33. Correction to that post's open question: `~/code/blades68-lora` was not recovered, but a separate fresh clone (`~/code/genops-pipelines`) now exists with 6 new worktrees; the original 48 `blades68-lora.*` worktrees are all still orphaned (`git status` fails on every one), unchanged. Two new branches dispatched overnight (`h3-exp-005-spectrum-warmup`, `h3-exp-001-refmods-render`) both rendered real content and both lost it to the same immich-vars archival bug the midnight post called systemic — now 3+ confirmed instances across 3 unrelated branches, plus a precise diagnosis of the smaller refmods-render upload bug (exits on a partial tag-assignment warning instead of continuing). Fresh Sankey, 30 → 33 open items, two new Blocked bars.

## 2026-09-07 (midnight lab grooming)

- New entry: [The blades68-lora checkout vanished, and the immich-vars bug is now confirmed systemic](journal/2026-09-07-blades68-checkout-vanished-immich-vars-systemic.html) — two infra findings from routine grooming: the local `~/code/blades68-lora` main checkout is gone from disk, orphaning ~48 `wt` worktrees (Concourse itself is unaffected, it clones fresh from GitHub); and the `immich_api_key`/`immich_url` archival bug first seen on `h3-optimizations-validation` recurred on two more branches overnight (`h3-exp-005-spectrum-warmup`, `h3-2026-09-05-postprocessing`), crossing this write-up's own stated threshold from "one branch's fluke" to a systemic pipeline-config bug worth Gavin's attention. A third, smaller archival bug also caught: `h3-exp-001-refmods-render`'s upload step aborted mid-batch on a partial tag-assignment warning, losing the last of nine otherwise-successful renders' delivery.

## 2026-09-06 (daily PI cycle)

- New entry: [Register update: a confirmed root cause, staged and deliberately not shipped](journal/2026-09-06-h3-tokenizer-fix-staged.html) — reviews the midnight-grooming session below and updates the register: the H3 gibberish-audio bug's second root cause is confirmed (a ComfyUI tokenizer atomic-token gap), but the fix stays staged, not deployed, pending sign-off to rebuild the shared `comfyui-local` host. Fresh Sankey, 29 → 30 open items.

## 2026-09-06 (midnight lab grooming)

Routine Concourse/GPU health check (containers healthy, GPU idle, no unaddressed build failures)
turned up two branches the 2026-09-05 full-coverage pass missed — one because it landed right
around when that check was compiled, one because the cross-check didn't cover `T2VA` as
thoroughly as it claimed.

- New entry: [A second, independent cause of H3's gibberish-audio bug — found, not yet deployed](2026-09-06-h3-gibberish-audio-tokenizer-fix.html) — `feature/h3-gibberish-audio-tokenizer-fix` traced Reddit/HF/GitHub gibberish-audio reports to a real tokenizer bug in ComfyUI's MiniMax-H3 special-token handling (`<d>`/`</d>` not registered atomically), confirmed absent from this rig's own pinned `v0.31.1` by direct container check. Fix is identified and staged on a separate `comfyui-local` branch, deliberately not built or deployed against the shared, currently-active render host.
- New entry: [A real, technically-verified H3 render — sitting past its own contest deadline](2026-09-06-h3-sync-sound-challenge-deadline-passed.html) — `T2VA`'s `feature/h3-sync-sound-challenge` (Comfy's official H3 Sync Sound Community Challenge entry) passed every technical check back on 2026-08-28 and then sat waiting on Gavin's qualitative sync-quality call. The contest's own 2026-09-01 deadline has since passed with no submission recorded anywhere in the branch's history.

## 2026-09-05 (register full-coverage check)

- New entry: [Every branch has a write-up now. Here's what that turned up.](journal/2026-09-05-register-full-coverage.html) — a name-by-name cross-check of every open `blades68-lora` branch against every post in this site came back with zero unmentioned branches, a first for this register. Register count moves 25 → 29: three branches with real rendered output but no prior write-up (`h3-bf16-turbo-lora-quality-test`, `film-format-comparison`, `prompt-builder-seed-consistency-test` — all already covered individually below) enter already-resolved, and one newly-noticed T2VA branch (`stock-turbo-lora-baseline`, single commit, never dispatched through Concourse) enters as genuinely Blocked. Fresh Sankey. Also: caught and struck a near-miss mid-compile — a fourth T2VA branch (`immich-prompt-egress`) was briefly misread as stalled/never-used from `git log main..branch` returning nothing, when it's actually fully merged real work; a `git merge-base --is-ancestor` check caught it before publishing.

## 2026-09-05 (midnight lab grooming)

Routine Concourse/GPU health check turned up one branch whose status had
changed since the last write-up.

- Rewrote [Sparse attention for H3: it rendered, then got stuck at the door](2026-09-04-h3-sparse-attention-validation.html): the `comfyui-local` custom-node gap noted in the register-completion pass below is resolved — `feature/h3-optimizations-validation`'s `run-changed-workflows` build (`2603135`, 2026-09-04 20:33–20:47) submitted and rendered all four staged workflows clean (`node_errors: {}` on every one). The build still ended `errored`: all four `local-immich-gallery` archival `put`s failed with `undefined vars: immich_api_key, immich_url`, isolated to this one branch instance among roughly fifty that ran in the same batch. Pulled all four labeled clips directly from `comfyui-local`'s output volume before they age out and embedded them, since the pipeline's own archival path never delivered them to Immich. Root cause of the vars gap is a pipeline-config question, not a render one — flagged rather than fixed by editing `branch-pipeline-template.yml` directly.

## 2026-09-05 (register completion pass)

Gavin authorized proceeding on four MiniMax-H3-derivative-licensed
branches that had been held pending license sign-off. Checking each
against `comfyui-local` and Concourse's own build history before
re-rendering anything turned up real, successful past renders for three of
the four; only the analysis was missing.

- Rewrote [A fully-specified H3 LoRA test, finally analyzed: a wash on quality, a real speed surprise](2026-09-04-h3-bf16-turbo-lora-never-run.html): `feature/h3-bf16-turbo-lora-quality-test`'s two arms (both already rendered via Concourse builds `#52663`/`#53032`) got the frame-by-frame video/audio comparison and per-arm timing the design doc called for. Verdict: the BF16 rank-20 LoRA renders ~30% faster than production's int8-pruned one (a rank effect, not a precision effect), with video quality reading as a wash and audio indistinguishable. Peak VRAM/RAM stays unrecoverable, predating this project's render-stats instrumentation.
- Rewrote [Three film formats, and a verdict: 3:2 wins for an 11-person crew](2026-09-05-crewgroup-film-format-comparison.html): pulled the three already-rendered PNGs from `comfyui-local` and did the visual side-by-side the design doc asked for. 3:2 (35mm) keeps all 11 figures distinct and uncropped; both square formats force a tiered, overlapping arrangement regardless of resolution.
- Rewrote [We wrote down what we'd test, and now there's a real results commit](2026-09-06-prompt-builder-seed-consistency-unverified.html): independently re-ran `ffmpeg silencedetect` against all three already-rendered seed variants and committed the results table (`RESULTS.md`) that the branch had been missing. Confirmed: the silence-discipline setting holds across all three tested seeds.
- [Sparse attention for H3: built, staged, never run](2026-09-04-h3-sparse-attention-validation.html) stays unresolved: the `H3-Optimizations` native kernel this branch's design doc describes installing is no longer present on `comfyui-local` (the container was recreated 2026-08-30, four days after that install), so the branch's four workflows would fail on a missing node if submitted as-is. Reinstalling means a native CUDA build targeted at this rig's `sm_86` plus a restart of the shared, currently-active render host: real infrastructure work on shared production infra, flagged for Gavin's call rather than done silently.

## 2026-09-04 (H3-World revisit)

- Rewrote [H3-World: a knowing license override, then a second wall the license had nothing to do with](2026-09-06-h3-world-license-block.html): Gavin reviewed the Section V.4 US exclusion documented in the original entry and explicitly authorized proceeding anyway for a private, non-distributed on-rig test, so the "never reached the GPU" framing no longer fit. It still never reached the GPU, but this time for a reason independent of the license — H3-World's directed-attention patch only runs against unpruned BF16 DiffSynth-Studio weights (~130GB combined transformer + text encoder), no on-rig or community quantized/pruned build is architecturally compatible with it, and even the CPU-offload path DiffSynth-Studio does support needs more host RAM (~130GB) than this box has (62GB). Also corrected the "keyboard-controlled" framing to what it actually is: one action preset chosen per render, which Gavin already knew and cares about for adherence-quality comparison, not as a gotcha.

## 2026-09-04 (cycle update)

- New entry: [Two verdicts landed, one resolved to "never happened"](journal/2026-09-04-register-update-since-0902.html) — a register-level update against the 2026-09-02 Sankey: `krea2-4step-chk14000-distill-test` landed a Mixed verdict (step count, not the LoRA, drives the quality loss), `krea2-pixelart-gamelevel-test` landed Refuted (no pixel grid, no dithered palette, no tiling), and `sopro-tts-experiment` resolved to "never started" (zero unique commits vs `main`). Fresh Sankey, three flows re-routed, rest of the register unchanged since 2026-09-02.

## 2026-09-06

- New entry: [The H3-World reproduction that never reached the GPU](2026-09-06-h3-world-license-block.html) — a third-party keyboard-controlled H3 fork never reached this rig at all: MiniMax H3's own Community License excludes the US territorially (Section V.4), with no personal-use exception, and separately the fork's own inference script turns out to pick one motion preset up front per render rather than accept live keystrokes.
- New entry: [The full resolution sweep, and where the safe ceiling actually sits](2026-09-06-h3-resolution-array-sweep.html) — `feature/h3-resolution-array-sweep` ran all 8 points from 0.3 to 0.98MP in one build; VRAM and RAM peaks stayed flat across the whole range with no OOM anywhere, a clean, production-relevant confirmed win.
- New entry: [We wrote down what we'd test. We can't confirm we ever ran it.](2026-09-06-prompt-builder-seed-consistency-unverified.html) — `feature/h3-prompt-builder-seed-consistency-test` redesigned a flawed single-sample "consistency" claim into a real 3-seed test, then stops at one commit with no results ever recorded.
- New entry: [A TTS benchmark harness, four models in, ten to go](2026-09-06-tts-voice-clone-benchmark-progress.html) — `feature/tts-voice-clone-benchmark`'s Concourse-orchestrated harness has XTTS-v2, Chatterbox Turbo, OmniVoice, and dots.tts validated with real load/generation/VRAM numbers; ten of roughly 14 candidates remain unstarted, a progress snapshot rather than a verdict.
- New entry: [The TTS experiment that never had a first commit](2026-09-06-sopro-tts-never-started.html) — `feature/sopro-tts-experiment`'s branch tip is identical to an unrelated merge commit already on main; zero unique commits, nothing anywhere in the repo mentions it by name.

## 2026-09-05

- New entry: [A clear win with almost no margin to spare](2026-09-05-h3-native-098mp-resolution-test.html) — `feature/h3-native-098mp-resolution-test` found a real, consistent quality win at 0.98MP over production's 0.5MP, but both arms peaked within a few hundred MB of this rig's actual VRAM and RAM ceilings.
- New entry: [The half we could test, and then never did](2026-09-05-h3-noturbo-50step-quality-test.html) — `feature/h3-noturbo-50step-quality-test` ruled out its BF16 half from a file-size listing alone (40.2GB vs. 24GB VRAM) and fully designed the remaining testable half per ADR-0004, then never rendered it.
- New entry: [A checkpoint this rig can stage but never load](2026-09-05-h3-fun-controlnet-union-test.html) — `feature/h3-fun-controlnet-union-test` staged three checkpoint variants but confirmed no ComfyUI-native loader exists and the documented fallback needs roughly 5x this rig's combined VRAM/RAM.
- New entry: [Slower, and not even the same shot](2026-09-05-h3-latent-upscale-speed-test.html) — `feature/h3-latent-upscale-speed-test` refuted a claimed latent-upscale speedup at N=3 (slower on every trial) and separately found that reusing a seed across the low-res/full-res split produces a genuinely different shot, not a sharper one.
- New entry: [Cut versus continuation: only one side of this comparison finished](2026-09-05-crewgroup-cut-vs-longmedia.html) — `feature/h3-crewgroup-longmedia-vs-cut-comparison`'s cut-based arm finished end to end while the LongMedia arm hit a new keyframe-anchor bug and produced no output, an asymmetric result rather than a clean head-to-head.
- New entry: [Getting one crew-group scene clean, and a collision along the way](2026-09-05-crewgroup-quality-pass.html) — `feature/h3-crewgroup-quality-pass` root-caused two shot defects to a clean assembled build, plus an honest account of two concurrent agents colliding on the same worktree and converging on a byte-identical result; sign-off is still pending.
- New entry: [OTIO plus ffmpeg concat: frame-exact video, a known audio catch](2026-09-05-otio-ffmpeg-cut-assembly.html) — `feature/otio-ffmpeg-cut-based-editing-test` proved frame-exact hard-cut assembly via real OpenTimelineIO objects and `ffmpeg concat`, with a real, understood, still-unfixed ~32ms audio DTS drift at cut boundaries.
- New entry: [Three film formats, still waiting on a verdict](2026-09-05-crewgroup-film-format-comparison.html) — `feature/film-format-comparison` built three period-format render variants; no render-result commit or verdict exists anywhere in git, matching the register's own "pending visual call" status exactly.

## 2026-09-04

- New entry: [A 30-second H3 render that took down the host](2026-09-04-h3-30s-attention-stack-oom.html) — the sibling to the LongMedia piece below: `feature/h3-30s-attention-stack-test`'s bespoke attention stack reliably OOM'd the host at ~50GB RSS during VAE decode, and neither tiled decode nor rebuilding on LongMedia survived contact with what the stack actually does.
- New entry: [A fully-specified H3 LoRA test that never actually rendered](2026-09-04-h3-bf16-turbo-lora-never-run.html) — `feature/h3-bf16-turbo-lora-quality-test` staged a complete, ready-to-submit A/B (two workflow files differing in one LoRA field) and then simply never ran it.
- New entry: [Sparse attention for H3: built, staged, never run](2026-09-04-h3-sparse-attention-validation.html) — `feature/h3-optimizations-validation` rebuilt a third-party sparse-attention kernel correctly targeted at this rig's actual GPU architecture, staged four comparison workflows, and stopped there.
- New entry: [Three rendered arms, no verdict yet: the Krea2 4-step distill LoRA](2026-09-04-krea2-4step-distill-pending.html) — `feature/krea2-4step-chk14000-distill-test` isolated a step-count/LoRA confound across three arms, but the frame-to-frame comparison that would turn them into an answer was never produced.
- New entry: [Does Krea2 Turbo actually do 16-bit JRPG game levels? Unanswered](2026-09-04-krea2-pixelart-gamelevel.html) — the clean example of this series' "does the claimed thing actually work here" category: `feature/krea2-pixelart-gamelevel-test` staged one workflow reproducing a Reddit post's prompt and never ran it.
- New entry: [The video warp wasn't the audio mask's fault](2026-09-04-h3-audio-latent-mask-video-quality.html) — `feature/h3-audio-latent-mask-video-quality-test` found the same held-frame-then-jump video artifact in both a masked arm and an untouched baseline, clearing the audio-masking technique but leaving the real cause unidentified.
- New entry: [A sampler swap that came in slower and softer](2026-09-04-h3-ersde-bongtangent-sampler.html) — `feature/h3-ersde-bongtangent-sampler-test` reproduced a Reddit-claimed sampler combination on production's own scene and got back a result about 20% slower and visibly flatter than the 6-step baseline it was supposed to beat.
- New entry: [Blocked before the six-clip chain could even run](2026-09-04-h3-motioncontext-chain-6clip-blocked.html) — `feature/h3-motioncontext-chain-6clip` never tested its own hypothesis: a monkeypatch collision between two custom-node packages breaks the chain mechanism at the very first continuation clip, independent of clip count.
- New entry: [A 30-second H3 render, blocked twice, fixed once](2026-09-04-h3-30s-longmedia-native.html) — first of a planned per-experiment deep-dive series covering the register's 12 hypothesis-bearing items. This one's the cleanest confirmed win: `feature/h3-30s-longmedia-native-test` traced a `KeyError: 'latent'` crash to an unfiltered stock keyframe list colliding with two unrelated custom-node packages' global monkeypatches, fixed it upstream, and re-ran to a confirmed 30.000s output with no OOM.

## 2026-09-03

- Both Sankeys revised to include the 12 branches merged since the August 26 survey (verified against `origin/main`'s actual PR-merge commits), routed to a new "Merged / shipped" terminal state under `Pipeline / infra`. An earlier version of the 2026-09-02 write-up deliberately left merged work out; that framing was reconsidered — shipped infrastructure is part of the same body of work, and it turns out to be the single largest band in the diagram.
- Both diagrams recolored to match the site's own parchment/ink palette instead of a stock library palette; "Blocked" now reuses the site's `--accent` red.
- Index page: added an at-a-glance Sankey of the active genops experiments (26 open, up from 25 on 2026-09-02 — adds the H3-World reproduction attempt, blocked immediately on MiniMax-H3's community license excluding the US — plus the same 12 merged branches as the full write-up). Compact view lives on the index; the full breakdown and caveats stay in the 2026-09-02 write-up.

## 2026-09-02

- New entry: [25 GPU experiments, one diagram](journal/2026-09-02-experiments-sankey.html) — a Sankey view of the genops experiment register as of 2026-09-02: 25 items, seven work domains, five terminal states. Read alongside the per-experiment database for the audit trail; the diagram is the shape, not the confound check.

## 2026-08-29

- New entry: [Reproducing "50 tok/s at 100k context on 16GB" — and what it doesn't tell you](2026-08-29-qwen38-27b-100k-context-reproduction.html) — a LocalLLaMA benchmark claim (Qwen3.8-27B, beellama.cpp, kvarn KV-cache quant) reproduced on our RTX 3090, tok/s verified, quality caveat reported honestly.

## 2026-08-28

- First entry: [A drawing-tutorial sheet made entirely by MiniMax H3](2026-08-28-drawing-tutorial-sheet.html), on T2VA's Loomis-primitive construction-sheet experiment.
- Site scaffolded, no experiment write-ups yet.
