# Sixteen GRPO steps move three held-out answers, because a 0.5B model already knows addition

*Status: smoke-tested, N=1. The pipeline completes end to end and every artifact verifies; held-out exact correctness reads 56/64 after training against 53/64 before, with three gains, no losses, and most training steps carrying no learning signal at all.*

## The question

Can a pinned instruction model be taken through verifiable-reward training on the GenOps pipeline — hash-gated splits, arithmetic verifier, GPU lock, egress — and produce a measured before-and-after on data the trainer never sees? And once it can, what does one bounded run actually show?

The protocol is fixed in advance at `docs/rlvr-smoke-protocol.md` (commit `c4dd72df`): a single-arm feasibility smoke, not a comparison. The question this report answers is the narrow one the protocol permits — whether the pipeline runs and what the numbers look like — with the model's own pre-training state standing in as the null.

## Method

The model is `Qwen/Qwen2.5-0.5B-Instruct` at revision `7ae55760…`, loaded in BF16 at full weight precision, no LoRA and no quantization, `trust_remote_code=False`.

The task is two-integer addition. Each prompt renders as one user message, `Compute {a} + {b}. Reply with only the integer.` The verifier accepts exactly one ASCII integer in canonical form and compares it to the trusted sum: 1.0 for a correct answer, 0.0 for wrong, extra text, a leading zero, a sign, non-ASCII digits, an empty answer, or a completion that hit the 16-token cap without emitting EOS. Truncation is derived from token ids against the tokenizer's EOS set, never inferred from text length, and an uncertain termination aborts the run rather than scoring.

Splits are generated once from seed `rlvr-add-v1` and frozen: 256 training pairs (SHA-256 `505edcd0…`) and 64 held-out pairs (`f6ba39b1…`), with zero canonical pair overlap. The training reward guard rejects every held-out pair. Nothing selects on the held-out set.

One arm is trained. The **null** is the same weights before any update, evaluated on the same 64 pairs with the same evaluator, the same greedy decoding (no sampling, one beam, 16 new tokens) and the same prompt template; both evaluations record the same config digest, `760f669d…`, so they cannot be reported as one run if they were not one configuration.

Training is `GRPOTrainer` from TRL 0.22.1, 16 steps, per-device batch 1, gradient accumulation 4, 4 sampled completions per prompt, prompt capped at 128 tokens and completion at 16, learning rate 1e-6, beta 0, no reference model, no vLLM, gradient checkpointing on. All model execution happens inside one Concourse task under a single GPU lock on an RTX 3090.

The decision rule, fixed before the run: the pipeline counts as working if the job completes and the egress bundle verifies by checksum; any correctness difference is descriptive only; and a training step whose four completions all earn the same reward carries no learning signal, because GRPO's advantage is computed within the group.

## Results

| | Baseline | Post-training |
|---|---|---|
| Held-out exact correctness | **53 / 64 (82.81%)** | **56 / 64 (87.50%)** |
| Truncated completions | 0 | 0 |
| Malformed completions | 0 | 0 |
| Verifier cross-check | 0 false accepts, 0 false rejects, 0 parse failures | 0 / 0 / 0 |

- Paired on the same 64 pairs: **3 wrong → right, 0 right → wrong**, 53 correct in both, 8 wrong in both. The gains are (25, 83), (17, 48) and (22, 46).
- Training: 16 of 16 steps, mean step reward **0.84375**, variance of step rewards **0.0729**, train loss **0.0**, epoch 0.06, 1 of 64 sampled completions truncated (1.56%) and scored zero as designed.
- The weights changed and the saved checkpoint reloaded to the trained values — both checked inside the training stage, not inferred from the loss.
- Egress: 750.07 MiB bundle at `s3://bench-results/rlvr/rlvr-add-20261206/bundle/bundle-b12-7417550.tar.gz`, SHA-256 `908f341f…`, re-downloaded and byte-compared after upload.

<figure>
  <img src="images/2026-12-06-rlvr-addition-smoke/outcomes.svg" alt="Left: bar chart of paired held-out outcomes on 64 pairs — 53 correct before and after, 3 wrong before and correct after, 0 correct before and wrong after, 8 wrong in both. Right: mean reward per GRPO step over 16 steps, mostly 1.0 with dips to 0.75, 0.5 and one step at 0.0; circled points mark steps where all four completions scored identically" width="960">
  <figcaption>Left: the same 64 held-out pairs before and after the update. Right: mean reward per step, with rings on the steps whose four sampled completions all scored the same — those steps contribute no gradient. Twelve of the sixteen steps are in that state.</figcaption>
</figure>

## Why the loss reads exactly zero

GRPO does not compare a completion against a stored answer; it compares each completion against the other completions sampled for the same prompt. When all four sampled completions for a prompt are correct — which is the common case here, since the model already answers 82.8% of the held-out set before any training — every advantage in that group is zero, the policy gradient for that step is zero, and the reported loss is zero. Twelve of the sixteen steps have zero reward variance across the sampled group, and eleven of those score a mean of exactly 1.0; one scores 0.0 because all four completions were wrong.

This is not a broken loss and not evidence that the update was skipped. The weights do move: the stage compares parameter fingerprints before and after, and fails the run if nothing changed. The three gained answers come from steps where the sampled group did contain a wrong completion, so a non-zero advantage existed. The honest reading is that a task this easy leaves almost no gradient to learn from, and sixteen steps at a learning rate of 1e-6 is a short walk even where gradient exists.

The +3 result is 4.69 percentage points on one seed with no replication. Each held-out pair is worth 1.56 points. A three-answer swing is within what a single 16-step update on one seed can produce in either direction; the absence of losses is the more informative half of the pairing.

## What this does not settle

Nothing here shows that verifiable-reward training improves this model, and the run is not designed to. There is no replication, no second seed, no independent re-run of the same weights, and no separate control arm that is trained on shuffled rewards; the null is the pre-training state, which is the right null for a feasibility smoke but not for an effect claim.

The task is too easy for the model to demonstrate learning. A harder task — multi-digit arithmetic with carries, or a format the model does not already emit — would give the sampler wrong completions to learn from and produce a non-degenerate advantage. Until then the reward statistics say more about the task's difficulty than about the algorithm.

The held-out set is 64 pairs, so the resolution of the primary metric is one answer, 1.56 points; a difference smaller than about three answers is not distinguishable from a different seed. The evaluation is greedy and deterministic, but no repeatability floor is measured for it here — that floor belongs in any follow-up that reports a difference rather than a count.

Reward hacking is bounded only by the verifier's construction: exact-integer matching with truncation counted wrong. The run does not probe for degenerate strategies such as emitting the single most likely integer, nor does it measure whether the three gains are stable under paraphrase of the prompt template.

Retention is 30 days from the run date, so the bundle is a temporary artifact, not an archive.

## Cost

**Calendar time from the ask: about four hours** — from the first question about the state of the pipeline at 10:09 to a completed, verified run at 14:14 on 2026-12-06. Roughly three and a half hours of that is active build time; the rest is queueing, image pulls and waiting on GPU-locked steps.

**Compute:** the whole GPU job — baseline evaluation, 16 training steps, post-training evaluation, bundling and verification — takes **4 minutes 17 seconds**. Training itself takes **12.4 s** (TRL reports 11.95 s), about 1.3 steps per second for 16 steps over 256 pairs. Each evaluation is 64 greedy completions and takes about a minute including model load.

**Peak memory: 4.66 GiB of a 24 GB card (19%)** — a 0.5B model in BF16 with 4-way generation and gradient checkpointing. The card is not the constraint at this size; the constraint is engineering time.

Failed builds, with causes, because they are the real cost of this result: the image had no `jsonschema` for the schema-validated run record (full rebuild, then a re-run); the preflight image had no `tar`, so the egress bundle step exited 127 after training had already succeeded; the pipeline's repository resource pointed at the wrong GitHub repo and used a deploy key scoped to another one; the registry was addressed as `127.0.0.1` from a worker that cannot reach it; the image resource asked for a `latest` tag that does not exist; and a GPU lock was left claimed by a failed build. Each of those is a two-to-five-minute feedback loop once the failure is legible, and an hour of confusion when it is not.

## Files

- [`baseline.json`](files/2026-12-06-rlvr-addition-smoke/baseline.json) — every held-out completion before training, with per-example verdicts, token counts and termination flags
- [`post.json`](files/2026-12-06-rlvr-addition-smoke/post.json) — the same for the trained checkpoint, same config digest
- [`baseline.record.json`](files/2026-12-06-rlvr-addition-smoke/baseline.record.json) and [`post.record.json`](files/2026-12-06-rlvr-addition-smoke/post.record.json) — the schema-validated run records written beside each evaluation
- [`train.json`](files/2026-12-06-rlvr-addition-smoke/train.json) — the training record: steps, reward mean and variance, truncation tally
- [`egress-record.json`](files/2026-12-06-rlvr-addition-smoke/egress-record.json) — the bundle key and SHA-256 recorded by the verify step

The bundle itself (750.07 MiB, including the trained `model.safetensors`) is at `s3://bench-results/rlvr/rlvr-add-20261206/bundle/bundle-b12-7417550.tar.gz` for 30 days. The trainer, CLI and pipeline live in `gavmor/genops-pipeline` on `feat/rlvr-run`; the run's own write-up is `docs/rlvr-smoke-results.md` there.
