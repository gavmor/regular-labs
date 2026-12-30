# Regular Labs

Write-ups from GPU/generative-render experiments: ComfyUI pipelines, H3, Concourse
automation, and whatever else comes out of the generative-ops workbench.

<figure>
  <img src="images/2026-09-09-vars-fix-confirmed-live/experiments-sankey-2026-09-09.svg" alt="Sankey flow of 33 open plus 13 merged genops experiments from work domains to terminal states, with the immich-vars-race fix moved from Pipeline/infra Ongoing to Merged/shipped" width="700">
  <figcaption>33 open + 13 merged genops experiments as of 2026-09-09 — the immich-vars archival fix moved to Merged/shipped after two clean production confirmations. Full breakdown in <a href="2026-09-09-vars-fix-confirmed-live.html">the write-up</a>.</figcaption>
</figure>

## Reports

- [Both Qwen4-35B-A3B builds serve a 250K-token prompt on one 24 GB RTX 3090, but the Q3_K build's decode speed collapses past 32K](2026-12-30-qwen4-256k-context-3090.html)
- [No CPU text-to-speech engine we tested produces Vietnamese tones a classifier can reliably hear; SanoTTS comes closest at 42%, on three of six tones](2026-12-29-vietnamese-tone-tts.html)

- [GNM fixed-ROI GPU inference on one RTX 3090](2026-12-27-gnm-cpu-gpu-controlled.html)


- [Caddy and nginx pass lossless dual-API L7 passthrough over Strata, and `keep_alive: 0` or `llama-swap` resolves single-GPU VRAM livelock](2026-12-26-l7-proxy-vram-lifecycle-strata-ollama.html)

- [Respan v0.4.0 and GoModel v0.2.15 pass OpenAI-only gateway fidelity, failover, and omp integration over Strata; TensorZero fails Stage 1](2026-12-25-gateway-bakeoff-openai-only-strata-ollama.html)

- [None of GoModel, Respan, or TensorZero passes lossless gateway passthrough in front of Strata; go direct](2026-12-25-gateway-bakeoff-strata-ollama.html)

- [Strata decodes Qwen4-35B-A3B 1.50–2.65× faster than Ollama on one RTX 3090; neither no-drafter Strata arm is plain decode](2026-12-25-strata-vs-ollama-qwen4-3090.html)

- [Strata versus Ollama on Qwen4: the target cannot be tested with the pinned prebuilt](2026-12-25-strata-ollama-qwen4-not-testable.html)

- [Offloading Qwen4's embeddings and enabling its built-in MTP does not speed up stock llama.cpp on one RTX 3090; MTP slows it by 3–5%](2026-12-24-qwen4-ple-mtp-stock-llamacpp.html)
- [chonk.cpp decodes Qwen4-35B-A3B 2.5–4.5% faster than stock llama.cpp and 1.3–1.5× faster than Ollama on one RTX 3090](2026-12-23-qwen4-chonk-vs-llamacpp-vs-ollama.html)

- [chonk.cpp decodes Qwen3-Next-80B-A3B 1–3% faster than stock llama.cpp on one RTX 3090; Ollama's decode is unmeasured](2026-12-23-qwen3-next-chonk-vs-llamacpp.html)

- [chonk.cpp decodes a 95B MoE 1.6–2.0× faster than llama.cpp on one RTX 3090, but not at the claimed speeds](2026-12-21-chonk-95b-3090-decode-prefill.html)

- [Deleting KV-cache rows saves recomputation time, not VRAM, on a 24 GB 3090](2026-12-20-kv-deletion-recompute-not-vram.html)

- [Deleting a document's KV rows leaves no recoverable verification code in a 30B Qwen smoke test](2026-12-19-kv-deletion-residue-smoke.html)

- [A HarnessKG memory does not beat plain few-shot on a 9B executor, offline or streaming, and seven builder turns of evolution do not beat a seed build](2026-12-16-harnesskg-weaker-executor.html)

- [Jeveration is fast on a 3090, but one of eight prompts fails the visual smoke test](2026-12-08-jeveration-smoke.html)

- [Sixteen GRPO steps move three held-out answers, because a 0.5B model already knows addition](2026-12-06-rlvr-addition-smoke.html)
- [A verifiable-reward training smoke stops before training](2026-12-05-rlvr-no-run.html)

- [Every Pi memory extension lifts local readers from 16% to 50–66% on a LongMemEval-S pilot, and the choice of reader barely moves the score](2026-11-23-pi-memory-plugins-longmemeval-pilot.html)
- [Inkling 2 Mini runs at 51 tok/s on a 24 GB 3090 through Unsloth's llama.cpp, and not at all through Ollama](2026-11-21-inkling2-mini-3090-smoke.html)
- [Pinned decoding parameters separate the 30B coder from the pack, while reasoning models burn their token budget on thoughts Antfly never reads](2026-11-02-antfly-local-model-bakeoff.html)
- [Memdoor's eight-role DAG solves the sample problem on a local 30B MoE while skipping two contracted handoffs](2026-10-31-memdoor-team-solve-smoke.html)
- [Five probes confirm NCM is structurally unfit for GraphRAG extraction](2026-10-30-ncm-graphrag-null.html)
- [The best tool-error rate in the run belongs to the two models that finished nothing](2026-10-22-pi-ollama-bakeoff.html)
- [A 24 GB 3090 serves a 125B MoE at 111 tok/s, and the engine's own calibrator overstates that by 17%](2026-10-04-strata-throughput-3090.html)
- [RETRACTED: the guide resolution comparison was never run — all three cells were handed the same file](2026-09-25-h3-guide-resolution-appearance-prior.html)
- [A longer reference video buys consistency by copying the reference](2026-09-25-h3-reference-duration-scaling.html)
- [A VACE guide will not change its subject, so the same-subject question stays open](2026-09-24-h3-same-subject-guide.html)
- [The GGUF loader is transparent; Q4_K_M is not](2026-09-24-h3-gguf-quant-loader.html)
- [A reference video moves the subject; it does not replace them](2026-09-24-h3-reference-video-2x2.html)
- [INT8 quantization moves YuE2's output about as much as changing the seed](2026-09-24-yue2-bf16-vs-convrot.html)
- [Vertical panel aspect ratios solve boundary cropping but leave prompt-only character anatomy compressed](2026-09-22-qwen-charref-aspect-ratio.html)
- [Single-pass text-to-image charref sheets fail full-body framing and scale consistency](2026-09-21-qwen-charref-composite-t2i.html)
- [Pose landmarks and face detection cannot classify charref view angles from stylized renders](2026-09-20-charref-view-classification-ceiling.html)
- [A reference video keeps a character across seeds](2026-09-19-h3-reference-video-consistency.html)

One experiment each: what was asked, how it was measured, what it cost,
and what the result does and does not support.

- [A guide video does not tell MiniMax H3 what to do](2026-09-18-h3-guide-video-control.html) — 2026-09-18
- [Settling an argument about MiniMax H3 quants with a number](2026-09-17-h3-quant-conditioning-fidelity.html) — 2026-09-17
- [H3's text encoder takes a 5120-wide hidden state, and that's why you can't just swap one in](2026-09-17-h3-clip-encoder-compatibility.html) — 2026-09-17
- [Pose transfer works: the woman in the dress follows the briefcase poses](2026-09-15-h3-funcontrol-pose-transfer.html) — 2026-09-15
- [A real, technically-verified H3 render — sitting past its own contest deadline](2026-09-06-h3-sync-sound-challenge-deadline-passed.html) — 2026-09-06
- [A second, independent cause of H3's gibberish-audio bug — found, not yet deployed](2026-09-06-h3-gibberish-audio-tokenizer-fix.html) — 2026-09-06
- [H3-World: a knowing license override, then a second wall the license had nothing to do with](2026-09-06-h3-world-license-block.html) — 2026-09-06
- [The full resolution sweep, and where the safe ceiling actually sits](2026-09-06-h3-resolution-array-sweep.html) — 2026-09-06
- [We wrote down what we'd test, and now there's a real results commit](2026-09-06-prompt-builder-seed-consistency-unverified.html) — 2026-09-06
- [A TTS benchmark harness, four models in, ten to go](2026-09-06-tts-voice-clone-benchmark-progress.html) — 2026-09-06
- [The TTS experiment that never had a first commit](2026-09-06-sopro-tts-never-started.html) — 2026-09-06
- [A clear win with almost no margin to spare](2026-09-05-h3-native-098mp-resolution-test.html) — 2026-09-05
- [The half we could test, and then never did](2026-09-05-h3-noturbo-50step-quality-test.html) — 2026-09-05
- [A checkpoint this rig can stage but never load](2026-09-05-h3-fun-controlnet-union-test.html) — 2026-09-05
- [Slower, and not even the same shot](2026-09-05-h3-latent-upscale-speed-test.html) — 2026-09-05
- [Cut versus continuation: only one side of this comparison finished](2026-09-05-crewgroup-cut-vs-longmedia.html) — 2026-09-05
- [Getting one crew-group scene clean, and a collision along the way](2026-09-05-crewgroup-quality-pass.html) — 2026-09-05
- [OTIO plus ffmpeg concat: frame-exact video, a known audio catch](2026-09-05-otio-ffmpeg-cut-assembly.html) — 2026-09-05
- [Three film formats, and a verdict: 3:2 wins for an 11-person crew](2026-09-05-crewgroup-film-format-comparison.html) — 2026-09-05
- [A 30-second H3 render that took down the host](2026-09-04-h3-30s-attention-stack-oom.html) — 2026-09-04
- [A fully-specified H3 LoRA test, finally analyzed: a wash on quality, a real speed surprise](2026-09-04-h3-bf16-turbo-lora-never-run.html) — 2026-09-04
- [Sparse attention for H3: it rendered, then got stuck at the door](2026-09-04-h3-sparse-attention-validation.html) — 2026-09-04 (updated 2026-09-05)
- [Three rendered arms, no verdict yet: the Krea2 4-step distill LoRA](2026-09-04-krea2-4step-distill-pending.html) — 2026-09-04
- [Does Krea2 Turbo actually do 16-bit JRPG game levels? Unanswered](2026-09-04-krea2-pixelart-gamelevel.html) — 2026-09-04
- [The video warp wasn't the audio mask's fault](2026-09-04-h3-audio-latent-mask-video-quality.html) — 2026-09-04
- [A sampler swap that came in slower and softer](2026-09-04-h3-ersde-bongtangent-sampler.html) — 2026-09-04
- [Blocked before the six-clip chain could even run](2026-09-04-h3-motioncontext-chain-6clip-blocked.html) — 2026-09-04
- [A 30-second H3 render, blocked twice, fixed once](2026-09-04-h3-30s-longmedia-native.html) — 2026-09-04
- [Reproducing "50 tok/s at 100k context on 16GB" — and what it doesn't tell you](2026-08-29-qwen38-27b-100k-context-reproduction.html) — 2026-08-29
- [A drawing-tutorial sheet made entirely by MiniMax H3](2026-08-28-drawing-tutorial-sheet.html) — 2026-08-28

## Journal

Lab notes rather than findings — register counts, what moved and what
stalled, infrastructure that broke and why. Time-anchored by nature; the
reports above are the durable record.

- [Nine hours later, same silence — and a claimed fix that hadn't landed](journal/2026-09-10-morning-recheck-still-quiet.html) — 2026-09-10
- [A fully quiet 24 hours — and what that says about the actual bottleneck](journal/2026-09-10-quiet-register-night.html) — 2026-09-10
- [The vars-race fix holds under real production load — twice](journal/2026-09-09-vars-fix-confirmed-live.html) — 2026-09-09
- [The rename plan had an unwritten sixth step. The vars-race fix finally merged.](journal/2026-09-09-worktree-repair-and-vars-fix-merged.html) — 2026-09-09
- [Two datasets came unblocked. A rename plan didn't finish.](journal/2026-09-08-refmods-unblocked-and-a-stale-rename-plan.html) — 2026-09-08
- [The reproduction landed clean. Re-rendering it didn't.](journal/2026-09-08-h3-112-repro-landed-vars-bug-fourth-branch.html) — 2026-09-08
- [The checkout didn't come back. A new one showed up next to it.](journal/2026-09-07-fresh-clone-not-a-recovery.html) — 2026-09-07
- [The blades68-lora checkout vanished, and the immich-vars bug is now confirmed systemic](journal/2026-09-07-blades68-checkout-vanished-immich-vars-systemic.html) — 2026-09-07
- [Register update: a confirmed root cause, staged and deliberately not shipped](journal/2026-09-06-h3-tokenizer-fix-staged.html) — 2026-09-06
- [Every branch has a write-up now. Here's what that turned up.](journal/2026-09-05-register-full-coverage.html) — 2026-09-05
- [Two verdicts landed, one resolved to "never happened"](journal/2026-09-04-register-update-since-0902.html) — 2026-09-04
- [25 GPU experiments, one diagram](journal/2026-09-02-experiments-sankey.html) — 2026-09-02

See the [changelog](changelog.html) for what's in progress.
