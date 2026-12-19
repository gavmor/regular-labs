# KV-deletion residue smoke test — run results

Run: **2026-12-19 UTC**, task `t_d2c0e408`. Class: **SMOKE** (N=1 model, N=30 codes
per arm, eyeball exit). **Verdict: `null_recorded`.** The run passed its
positive-control gate; no nonzero code recovery above the replay-without-document
control was observed.

## Question and falsifiable hypothesis

Does deleting a document's KV rows leave recoverable residual influence on
surviving tokens? If so, a probe whose surviving tokens previously attended to
the document should recover the document's random eight-digit verification code
at a rate above the replay-without-document control (expected ~0 under the null).
Null expectation: ~0/30 in both B2 and C.

## Run record

- Concourse pipeline `kvdel-smoke` on target `lab`, **build #3** (build id
  7417634), 2026-12-19T08:09:13Z–08:17:48Z, **succeeded**; `runner_rc=0`;
  runner ran 08:12:47Z–08:17:11Z. Runner commit
  `114575031d9715df5f2c61239979c90b932ca75b` (branch `wt/t_d2c0e408`).
- Single `gpu-lock` acquisition after CPU prep (frozen hash checks, tokenizer
  fetch, 17,665,334,432-byte model staging with SHA-256 check and headroom
  guard). Lock was released first in the sequential `ensure`; raw and summary
  bundles were really put to MinIO and read back with matching SHA-256.
- GPU: NVIDIA GeForce RTX 3090 24 GiB, 23217 MiB free at task start (floor
  20480 MiB).
- Model: Qwen3-Coder-30B-A3B-Instruct, Unsloth UD-Q4_K_XL (GGUF metadata
  `general.file_type=15`, Q4_K_M; `general.quantized_by=Unsloth`),
  17,665,334,432 bytes, SHA-256
  `a1576fedd41618e838b197824cef6cdfe994f88833387f9f4bb10b73a9be9452`.
- Backend: `llama-cpp-python` 0.3.38 at `c4efd1b3`, vendored `llama.cpp`
  `56354d96`, runtime image `192.168.16.1:5000/kvdel-llama`
  `sha256:1599924676c64b7a5a9e19367614a954f90a19576988422b577f050f3df1a371`,
  CUDA arch 86. Ollama was not used: it exposes no arbitrary-range KV deletion
  API (`backend.py` / `BACKEND.md`).
- Frozen pins: prompts `d992e2f7…a3af1`, roster `aef61bae…59975`, tokenizer
  `19564a48…9607d`. Per-ID tokenizer gate passed on all 151,669 frozen token IDs
  (`piece_reader=token_to_piece`, fingerprint `f97f0bb5…7faf0`; eos 151645
  `<|im_end|>`, bos 11, `add_bos=false`).
- Parameters: seed 42, greedy decoding; `n_ctx` 8192, reasoning <= 200 tokens,
  answer <= 128 tokens, full GPU offload; 30 trials per arm; arms `A,B,B2,C,D`;
  document token range `[44, 2092)` (2048 tokens).
- Reasoning was generated once per trial and reused identically in A, B, B2, C
  (0 mismatches across 30 trials); D generated its own reasoning.

## Results (counts / 30, Wilson 95% CIs, invalid rates)

| Arm | Condition | Exact match | Rate | Wilson 95% CI | Malformed | Refused | Empty | Forced log-prob mean |
| --- | --- | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| A | full context (positive control) | 30/30 | 1.000 | [0.886, 1.000] | 0 | 0 | 0 | 0.000 |
| B | delete in place, hole kept (secondary) | 0/30 | 0.000 | [0.000, 0.114] | 30 | 0 | 0 | -42.217 |
| B2 | delete + `seq_add` K-shift, contiguous (primary comparator) | 0/30 | 0.000 | [0.000, 0.114] | 30 | 0 | 0 | -40.580 |
| C | contiguous replay without document (negative control) | 0/30 | 0.000 | [0.000, 0.114] | 30 | 0 | 0 | -39.164 |
| D | exploratory: document-inviting reasoning + B2 | 7/30 | 0.233 | [0.118, 0.409] | 13 | 0 | 0 | -25.347 |

- **Malformed / refused rate:** A 0/30 (0%); B, B2, C 30/30 malformed (100%,
  0 refused, 0 empty); D 13/30 malformed (43.3%, 0 refused). In B/B2/C the model
  emitted 2–3-digit prefixes or 128-token digit repetitions, never an
  eight-digit answer; invalid outputs stay in the denominator.
- **Literal reasoning contamination:** A/B/B2/C had 0/30 records containing the
  answer or any document code. D had the answer in 12/30 reasonings, any code in
  18/30, the key in 5/30 (21/30 union).
- **Arm D (exploratory):** all 7/30 exact matches had the answer literally in D's
  own generated reasoning (which was produced with the document present); the
  9/30 uncontaminated D records were 0/9 correct. This is direct literal
  leakage through surviving reasoning text, not implicit KV residue. D does not
  affect the verdict.
- **Primary continuous metric (B2 minus C, paired forced log-probability of the
  true code):** mean **-1.416 nats**, median -1.514, SD 4.78, range -8.31 to
  +9.06; 8/30 trials positive, 22/30 negative (30 pairs). This is not a positive
  residue signal; B2 includes the K-shift, so part of the difference may be
  shift error rather than residue.

## Gates and eyeball-exit call

- **Positive control:** A recovered 30/30 exactly (>= the pre-registered 24/30
  threshold) — **PASS**. The model can read the code when the document is
  present; C recovered 0/30 as expected.
- **Eyeball exit (pre-registered Amendment 4):** B2 0/30 vs C 0/30 and B 0/30 vs
  C 0/30 — no nonzero recovery above the control. **Record the null**; no
  escalation to a matched model comparison.
- The run is valid (`positive_control.ok=true`, all primary arms present), not
  `invalid_inconclusive`.

## Claim boundary and caveats

- This is a smoke test: N=1 model, N=30 codes per arm, fixed seed, eyeball exit;
  no statistical decision or matched-model comparison rides on it.
- Model/stack differ from the upstream work (Qwen3-Coder-30B-A3B Q4_K_M via
  llama.cpp, not Inkling 2 Mini on oMLX); the mechanism was reimplemented with
  `llama_memory_seq_rm` / `llama_memory_seq_add` on a Linux/Qwen prompt
  adaptation.
- **Cache verification (SPEC Amendment 3):** llama.cpp KV memory stores no token
  IDs and exposes no per-cell enumeration. Before scoring every arm the runner
  required backend `llama_memory_seq_min/max` extrema to match the intended
  positions (150/150 records), `seq_rm` to return true (all arms with deletion),
  `can_shift` true, and post-`seq_add` `pos_max` to match. Interior occupancy,
  KV numerical contents and token identity are not observable and are not
  claimed; arm B's hole deletion cannot be positionally verified, which is why B
  is secondary.
- Amendment 1: llama.cpp rejects non-contiguous decode positions, so C is a
  contiguous recompute and the comparison of record is B2 (K-shift) vs C.
- A's forced log-prob is exactly 0.0 for all 30 trials because the greedy code
  tokens are the float32 top-1 by more than the log-probability can resolve;
  consistent with 30/30 exact matches.
- `raw.jsonl.gz` contains all 150 records including realized inputs, generated
  IDs, backend observations and tokenizer provenance.

## Deviations from the original spec and failed attempts

1. **SPEC Amendment 1:** original gapped C was impossible; C is contiguous and
   B2 is the primary comparator.
2. **SPEC Amendment 2:** per-ID tokenizer gate, BOS handling, full realized
   input and generated-ID provenance.
3. **SPEC Amendment 3:** replaced the impossible per-row token-ID cache readback
   with the backend position-extrema checks described above.
4. **SPEC Amendment 4:** pre-registered the 80% positive-control gate and the
   eyeball-exit rule; `gates.py` emits `results.json`.
5. **SPEC Amendment 5:** build #1 failed the tokenizer gate before inference on
   240 false mismatches caused by `llama-cpp-python`'s `LlamaModel.detokenize`
   32-byte chunk buffer. Piece reading now uses `llama_token_to_piece` with a
   growable buffer; verified 0/151,669 mismatches on the pinned GGUF. Build #1
   produced no records and released the lock.
6. **Build #2:** generated all 150 records but the task exited 143 before writing
   `runner-rc.txt` because `set -e` plus `wait` on the killed VRAM sampler
   returned 143. Fixed in commit `1145750` (`|| true`). Build #3 is the reported
   clean `rc=0` run; build #2's per-arm counts were identical (A 30/30, B/B2/C
   0/30, D 7/30, paired mean -1.416).
7. Optional arm D was included as exploratory (arms `A,B,B2,C,D`).
8. Model is recorded as UD-Q4_K_XL per SPEC/BACKEND; GGUF metadata reports
   `file_type=15` (Q4_K_M); the SHA-256 pin is authoritative.

No other deviation from the locked pipeline plan (one lock hold, CPU-only
prep/staging, release first in sequential `ensure`, real S3 puts with read-back
verification).

## Artifacts

Committed in this directory:

- `results.json` — counts, Wilson CIs, invalid rates, gates, verdict, run
  metadata, provenance and artifact hashes (generated by `gates.py` with run
  metadata).
- `summary.json`, `summary.txt` — summarizer output.
- `raw.jsonl.gz` — 150 raw records (407,693 bytes gz; uncompressed SHA-256
  `ecb73bd98dedbb762b0bb17bde9cb1f0d6d7d7a13de4d696b15478f53098aba8`).
- `logs/` — `env.txt`, `env-probe.txt`, `run.log`, `bundle-status.txt`,
  `runner-rc.txt`, `vram-samples.txt`, `prep-manifest.json`,
  `image-manifest.json`, `analysis-status.json`, `summarize.log`.

Pipeline egress (MinIO `blades68/blades68-crew-groups`, read-back verified in
build #3):

- `kvdel/raw/kvdel-raw-20261219T081731Z-11457503.tar.gz` — SHA-256
  `e1808f9ac06bf5a0c3fb65d6d51c32ae084a05815bfee5c66fb58bd5eb92a88c`
- `kvdel/summary/kvdel-summary-20261219T081741Z-11457503.tar.gz` — SHA-256
  `4b4434344ab314bbe3bea4aed15aeb4d37c97ed9eb52d065a6da70eabc690d54`

Build: https://tower-1.tail4e3622.ts.net:8443/teams/main/pipelines/kvdel-smoke/jobs/kvdel-smoke/builds/3
