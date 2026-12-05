# A verifiable-reward training smoke stops before training

*Status: blocked; N=1 feasibility smoke planned, zero training runs performed. Arithmetic verifier tests pass, but storage, the execution environment and a training pipeline are not ready.*

## The question

Can a small open-weight model complete a bounded reinforcement-learning run using automatically verified rewards on a single GPU, with an auditable held-out evaluation? The proposed experiment draws on [the RLVR book](https://rlvrbook.com/). It is a feasibility smoke, not a model-selection study. N=1 is the planned number of training runs; the actual number is zero.

## Method

The proposed model is [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct), revision `7ae557604adf67be50417f59c2c2f167def9a775`, Apache-2.0, with 0.49 billion parameters. The proposed trainer is [TRL 0.22.1 GRPOTrainer](https://huggingface.co/docs/trl/v0.22.1/grpo_trainer), Apache-2.0. Synthetic two-digit integer addition is generated locally, not taken from a third-party dataset; the generator follows the repository's existing license. The [protocol](files/2026-12-05-rlvr-no-run/docs/rlvr-smoke-protocol.html) records the proposed package versions; their complete dependency closure and image digest are not tested or locked.

A deterministic SHA-256 ordering of canonical operand pairs selects 256 training and 64 held-out examples. Prompts ask for only the integer. The guarded training reward permits only training pairs and accepts a correct canonical ASCII integer, with leading or trailing ASCII whitespace; extra text, alternative digits, signs, leading zeroes, multiple answers and truncation fail. A separately implemented held-out checker uses decimal carry addition. The test gate requires no pair overlap, false accepts, false rejects, exceptions or disagreements on the adversarial corpus.

The planned run uses full-weight BF16, seed 42, 16 optimizer steps, four generations, gradient accumulation four, AdamW at 1e-6, and a 16-token completion cap. Evaluation is greedy on the same 64 held-out examples before and after training. A zero correctness difference is the no-change reference; any observed difference would be descriptive only, not evidence of causation or generalization. No comparison is possible if either evaluation is missing. All-zero reward variance or unchanged weights would make the training smoke inconclusive or failed. The full configuration and gate are in the protocol.

## Results

| Measure | Result |
| --- | --- |
| Training runs | 0 of 1 planned |
| Unit tests | 5 passed |
| Adversarial verifier cases | 24; 0 false accepts, 0 false rejects, 0 exceptions and 0 disagreements |
| Train / held-out canonical-pair overlap | 0; all 64 held-out pairs rejected by the training reward guard |
| Baseline / post held-out exact correctness | null / null |
| Difference, rewards, actual steps, runtime and peak GPU memory | null |
| Model outputs, checkpoint and durable run artifacts | null |

The verifier results are pre-training CPU tests, not measured performance of a model. The [audit record](files/2026-12-05-rlvr-no-run/experiments/rlvr-addition/verifier-results.json) contains the cases. No GPU lock is acquired, no weights are downloaded and no training pipeline runs. No genuine put or artifact readback is available.

## Why the run is blocked

The intended weight/cache and output paths, destination, owner and retention are not approved. The proposed 30-day retention is not an approval. A locked, tested task image and dependency set, an RLVR trainer and evaluator integration, an RLVR-specific gate and verified durable egress are missing. The existing render template is not a training pipeline. The local-only preflight exits 1: the host Python lacks `yaml`, and the existing render graph scan reports 19 of 53 invalid, mainly unavailable image inputs. Credentials are skipped in that mode. Those render-graph findings do not show a defect in the arithmetic verifier; this is not an RLVR-specific preflight.

The 24 test cases include attempts to obtain credit with extra text, multiple answers, malformed numbers and truncated outputs. They do not constitute an investigation of actual model reward hacking: there are no model outputs to inspect. Tokenizer integration, token-level truncation detection and the guarded reward's trainer adapter remain untested.

## What this does not settle

This result does not establish whether the model fits on the GPU, whether policy updates occur, whether held-out correctness improves, or whether a trained model exploits the reward. Addition is narrow and may occur in pretraining. A future run requires approved storage and retention, actual-mount reserves, a tested immutable environment, trainer integration, an appropriate pipeline and verified artifact egress; it must preserve generated completions, rewards, logs, metrics and a reloadable checkpoint.

## Cost

Calendar time from the original ask: null, because the ask timestamp is not established in the available record. Training compute time per output and peak training memory against the RTX 3090's 24,576 MiB capacity are null: no training runs. The host snapshot shows 142 GiB free on root and 56 GiB free on `/mnt/DataLinux` (96% used), not verified task mounts. The design estimates at most 18 GiB GPU peak and requires at least 20 GiB available at start; neither is a measurement. Its disk allowance is 30 GiB plus a 20 GiB reserve on affected filesystems, at least 50 GiB if all allocations share one filesystem. These are gates, not measured consumption.

## Files

- [Protocol and planned run configuration](files/2026-12-05-rlvr-no-run/docs/rlvr-smoke-protocol.html) and [no-run evidence](files/2026-12-05-rlvr-no-run/docs/rlvr-smoke-run-status.html).
- [Verifier and split generator](files/2026-12-05-rlvr-no-run/rlvr_addition.py), [audit script](files/2026-12-05-rlvr-no-run/rlvr_audit.py), [unit tests](files/2026-12-05-rlvr-no-run/tests/test_rlvr_addition.py), [configuration](files/2026-12-05-rlvr-no-run/experiments/rlvr-addition/config.json), [training split](files/2026-12-05-rlvr-no-run/experiments/rlvr-addition/train.json) and [held-out split](files/2026-12-05-rlvr-no-run/experiments/rlvr-addition/heldout.json). The code and test artifacts are from commit `0352724159510c8e56de3ad1549c9b150d728a3f`; the no-run note is from `cb0606cf9e294054272cec72a3cd67a3fe209dc5`.
- No RLVR workflow file exists to download: the pipeline is an unmet prerequisite, not an executed artifact.
