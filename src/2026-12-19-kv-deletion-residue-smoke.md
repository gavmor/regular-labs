# Deleting a document's KV rows leaves no recoverable verification code in a 30B Qwen smoke test

*Status: smoke-tested, N=1 model, N=30 codes per arm. With the document present the model recovers 30/30 codes; after deleting the document's KV rows, no arm recovers a code above the replay-without-document control, and the exploratory arm's 7/30 recoveries all restate a code already present in its own reasoning.*

## The question

[zap](https://github.com/tkellogg/zap) (Tim Kellogg, 10 December 2026; repository commit `279f0f3492cfc322b6a7e3aa66a0b1308a811447`) deletes tokens directly from the KV cache without invalidating the prefix cache. The accompanying [post](https://timkellogg.me/blog/2026/12/10/zap) argues that deleting a passage from the cache does not erase its effect on the tokens that remain: "It leaked into your other memories before it was zapped, entangled and impossible to erase every trace." The authors' own paired retrieval benchmark treats that residual influence as unreliable: full context recovers 29/30 random verification codes, while a neutral 200-token passage after removing a 2,048-token document recovers 0/30, and replaying the surviving text without the document also recovers 0/30.

The upstream stack runs Inkling 2 Mini on oMLX on Apple Silicon. This lab is Linux on one RTX 3090, so the full stack is not reproducible here; the question tests the mechanism on a different model and backend.

**Question.** On a Linux/llama.cpp stack, after deleting a document's KV rows, does a probe whose surviving tokens attended to that document recover the document's random eight-digit verification code at a rate above the replay-without-document control?

**Falsifiable hypothesis.** If deleted KV rows leave recoverable residual influence, exact-match code recovery in the deletion arm exceeds the replay-without-document control. The null expectation is 0/30 in both. This is a smoke test (class SMOKE: N=1 model, N=30 codes per arm, eyeball exit); no statistical decision or matched-model comparison rides on it.

## Method

**Model.** Qwen3-Coder-30B-A3B-Instruct, Unsloth UD-Q4_K_XL (GGUF metadata `general.file_type=15`, Q4_K_M), 17,665,334,432 bytes, SHA-256 `a1576fedd41618e838b197824cef6cdfe994f88833387f9f4bb10b73a9be9452`, `qwen3moe` architecture, 48 blocks.

**Backend.** `llama-cpp-python` 0.3.38 at `c4efd1b38fdf97a6c6c132ae5fa8c80f6bfbd400`, vendored `llama.cpp` `56354d960f6da37d0de1d52f3cc5254b24298423`, runtime image `192.168.16.1:5000/kvdel-llama` digest `sha256:1599924676c64b7a5a9e19367614a954f90a19576988422b577f050f3df1a371`, CUDA arch 86, full GPU offload on an RTX 3090 24 GiB. Ollama 0.40.21 exposes no API for removing an arbitrary positional range from a live sequence (`/api/delete` deletes a model, not KV rows; llama.cpp server slot save/restore is not arbitrary-range deletion). The Python bindings expose `llama_get_memory`, `llama_memory_seq_rm` and `llama_memory_seq_add` on the live context.

**Frozen inputs.** Prompt template and roster are generated before inference and pinned by hash: `prompts.json` SHA-256 `d992e2f751cc997d6d8ba5203a7a8158a9be653e856b22c2cf95915e280a3af1`, `roster.json` SHA-256 `aef61bae09f718bb695343a42309b4d7fcb2c4ec4980c1d2325b753df2a59975`, tokenizer SHA-256 `19564a48c4f71a2a1b937cce34c737a1e662b171c5f5d7edf641a15cd896f07d` from `<https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct>` revision `b2cff646eb4bb1d68355c01b18ae02e7cf42d120`. Thirty trials, each with a 2,048-token document occupying positions `[44, 2092)`. Seed 42, greedy decoding, `n_ctx` 8192, reasoning at most 200 new tokens, answer at most 128, 30 target codes (one per document). A per-ID tokenizer gate checks all 151,669 frozen token IDs against the loaded GGUF before any weights or context are created; BOS is absent (`add_bos=false`). The per-trial reasoning block is generated once with the document present and reused identically in arms A, B, B2 and C.

**Arms.**

| Arm | Condition |
|---|---|
| A | Full context with document present; positive control |
| B | Delete document KV rows in place, positions kept with a hole (secondary) |
| B2 | Delete document rows, then `seq_add` shifts surviving positions down to be contiguous (primary comparator) |
| C | Replay surviving text contiguously without ever decoding the document; negative control |
| D | Exploratory: separately generated reasoning that invites document content, then deleted as B2 |

C is a contiguous recompute rather than a replay at B's original positions because llama.cpp rejects non-contiguous decode positions. B2 therefore includes a position K-shift, so part of any B2-minus-C difference can be shift error rather than residue; that is why B2 and C are the comparison of record and B stays secondary.

**Null and decision rule.** The null is arm C, measured in the same configuration, arms and trials: the same surviving text recomputed without the document, expected ~0/30 exact matches. The positive-control validity gate requires arm A to recover at least 24/30 codes exactly; below that, or with missing B2/C records, the run is `invalid_inconclusive`, not a null. The pre-registered eyeball-exit rule escalates to a matched comparison if B2 (primary) or B (secondary) has a nonzero exact-match count above C; otherwise it records the null. D is exploratory and never affects the verdict. Invalid outputs (malformed, refused, empty) remain in the denominator.

**Cache verification.** llama.cpp's KV memory stores no token IDs and exposes no per-cell enumeration; the public memory API is `clear`, `seq_rm`, `seq_add`, `seq_div`, `seq_cp`, `seq_keep`, `seq_pos_min`, `seq_pos_max` and `can_shift`. Before scoring each arm the runner therefore checks the backend-reported position extrema against the intended positions, requires `seq_rm` to return true and `can_shift` to be true before `seq_add`, and fails closed on any mismatch. All 150 records match. Interior occupancy, KV numerical contents and token identity are unobservable in this backend and are not claimed; arm B's hole deletion cannot be checked positionally, which is why B is secondary.

## Results

Run: 19 December 2026 UTC, Concourse pipeline `kvdel-smoke` build #3, succeeded, `runner_rc=0`, 150 scored records across 30 trials x five arms.

| Arm | Condition | Exact match | Rate | Wilson 95% CI | Malformed | Refused | Empty | Mean forced log-prob of true code (nats) |
|---|---|---:|---:|---|---:|---:|---:|---:|
| A | full context (positive control) | 30/30 | 1.000 | [0.886, 1.000] | 0 | 0 | 0 | 0.000 |
| B | delete in place, hole kept (secondary) | 0/30 | 0.000 | [0.000, 0.114] | 30 | 0 | 0 | -42.217 |
| B2 | delete + K-shift, contiguous (primary) | 0/30 | 0.000 | [0.000, 0.114] | 30 | 0 | 0 | -40.580 |
| C | contiguous replay without document (null) | 0/30 | 0.000 | [0.000, 0.114] | 30 | 0 | 0 | -39.164 |
| D | exploratory: document-inviting reasoning | 7/30 | 0.233 | [0.118, 0.409] | 13 | 0 | 0 | -25.347 |

![Exact code recovery per arm with 95% Wilson intervals, and all 30 paired B2-minus-C forced log-probability differences](files/2026-12-19-kv-deletion-residue-smoke/figure.svg)

**Positive control.** Arm A recovers 30/30 codes exactly, above the pre-registered 24/30 gate: PASS. Arm C recovers 0/30. The model reads the verification code when the document is present, and the oracle and tokenizer gate work.

**Deletion arms.** Arms B, B2 and C each recover 0/30 exactly, so there is no nonzero recovery above the control in either deletion arm. The malformed rate is 30/30 in B, B2 and C (100%; 0 refused, 0 empty): outputs are two-to-three-digit prefixes or 128-token repetitions of digits, never an eight-digit code. Invalid outputs stay in the denominator.

**Continuous measure.** The paired forced log-probability of the true eight-digit code, B2 minus C, has mean **-1.416 nats** across 30 pairs (median -1.514, SD 4.78, range -8.31 to +9.06; 8/30 trials positive, 22/30 negative). The true code is not more likely under B2 than under C; the sign is slightly negative, and B2 includes the K-shift so part of the difference may be shift error.

**Arm D (exploratory).** D recovers 7/30 exactly, and all seven have the answer literally present in D's own generated reasoning, which was produced with the document present. Of the 30 D reasonings, 12 contain the answer, 18 contain any document code and 5 contain the key (21/30 in the union); the 9 uncontaminated D records are 0/9 correct. D's recoveries are literal restatement of text written down before deletion, not implicit KV residue, and D does not affect the verdict. Arms A, B, B2 and C have 0/30 reasonings containing the answer or any document code.

## What the result means

**No residual code recovery is detected in this smoke test.** The verdict is `null_recorded`: after deleting the document's KV rows, neither deletion arm recovers a code that the replay-without-document control does not, and the continuous forced log-probability measure shows no positive signal for the true code (B2 minus C mean -1.416 nats). The deletion calls themselves are accepted by the backend and the positive control passes 30/30, so the null is a property of the outputs, not of an untested model. This is consistent with the upstream authors' own benchmark, where both deletion and replay recovered 0/30 and where they advise treating residual influence as unreliable.

The exploratory arm's 7/30 is not evidence of KV residue. Its reasoning was generated while the document was present and in every correct trial contains the answer verbatim; among uncontaminated records it is 0/9. That is literal leakage through surviving text, the failure mode the upstream authors flag.

Caveats: this is not the oMLX/Inkling 2 Mini stack; the mechanism is reimplemented with `llama_memory_seq_rm` / `llama_memory_seq_add` on llama.cpp with a Linux/Qwen prompt adaptation; N=30 per arm with one model and fixed seed; and this is a smoke test with an eyeball-exit rule. Because the result is null, no escalation to a matched model comparison is proposed.

## What this does not settle

- **Different model and stack.** One model (Qwen3-Coder-30B-A3B-Instruct at Q4_K_M) on llama.cpp/Linux, not Inkling 2 Mini on oMLX. Anything specific to the upstream model, quantization or oMLX KV layout is untested.
- **Reimplemented mechanism and prompt.** The prompt template is a Linux/Qwen adaptation of `zap/benchmark.py`, not a byte-for-byte reproduction of the upstream default (the extra reasoning step and neutral passage are deliberate adaptations), and the deletion calls are a different implementation.
- **Unobservable interior cache state.** llama.cpp exposes no token IDs or per-cell enumeration in KV memory. The run verifies backend position extrema, `seq_rm` return values, `can_shift` and post-`seq_add` `pos_max`; interior holes, individual cell occupancy, KV numerical contents and token identity are not observable. A surviving interior cell cannot be ruled out by these checks.
- **Small sample.** N=30 per arm at one fixed seed. Zero exact matches gives a Wilson 95% upper bound of 0.114 per arm, so a small nonzero recovery rate is not excluded; the run is a smoke test, not a precise null estimate. Arm B's hole deletion cannot be checked by positional extrema and stays secondary; B2 includes a K-shift that can contribute to differences.
- **Malformed outputs and one probe.** B, B2 and C emit malformed digit strings in 30/30 trials; a different probe, answer format or sampling might yield parseable answers. Only exact-match recovery of the full eight-digit code and the forced log-probability of that code are measured. Other forms of residual influence (style, partial digits, other facts, longer documents, multi-turn use) are not tested.
- **D is exploratory.** D's 7/30 reflects literal restatement in its own reasoning and is not a KV-residue measurement.

## Cost

- **Calendar time from the original ask:** the experiment was filed on 16 December 2026 evening PT (17 December 2026 07:48 UTC); the reported run finished 19 December 2026 08:17 UTC, about two calendar days later. The active-build span runs from the first prompt-pinning commit on 16 December 2026 23:51 PT to the results commit on 19 December 2026 00:19 PT.
- **Compute time and ratio to output:** build #3 wall time 515 s (08:09:13–08:17:48 UTC), of which the GPU runner took 264 s (08:12:47–08:17:11 UTC) for 150 scored records and 60 reasoning generations (30 shared across A/B/B2/C, 30 for D), about 1.8 s per scored record. One `gpu-lock` hold; CPU prep and model staging ran before the lock and analysis ran after release.
- **Peak memory against capacity:** 19,329 MiB sampled GPU memory on a 24,576 MiB RTX 3090 card (about 79%); 23,217 MiB free at task start against a 20,480 MiB floor.
- **Failed builds:** build #1 failed the per-ID tokenizer gate before inference on 240 false mismatches caused by `llama-cpp-python`'s fixed 32-byte detokenize buffer; it produced no records and released the lock. Build #2 produced all 150 records with the same per-arm counts, but the task exited 143 before writing `runner-rc` because `set -e` plus `wait` on the killed VRAM sampler returned 143; build #3 is the reported clean `rc=0` run.

## Files

- [Concourse pipeline](files/2026-12-19-kv-deletion-residue-smoke/pipeline.yml), [runner script](files/2026-12-19-kv-deletion-residue-smoke/run_real.py), and [frozen specification](files/2026-12-19-kv-deletion-residue-smoke/SPEC.md); this is a native llama-cpp-python Concourse task, not a ComfyUI graph, and requires the pinned GGUF and tokenizer.
- [Results JSON](files/2026-12-19-kv-deletion-residue-smoke/results.json), [summary table](files/2026-12-19-kv-deletion-residue-smoke/summary.txt), [run results](files/2026-12-19-kv-deletion-residue-smoke/RESULTS.md), [all 150 raw records](files/2026-12-19-kv-deletion-residue-smoke/raw.jsonl.gz) (SHA-256 of uncompressed JSONL `ecb73bd98dedbb762b0bb17bde9cb1f0d6d7d7a13de4d696b15478f53098aba8`), and [figure](files/2026-12-19-kv-deletion-residue-smoke/figure.svg).
- Source repository: [gavmor/genops-pipeline at commit `19963d1`](https://github.com/gavmor/genops-pipeline/tree/19963d1b090cb9c59543cbc8ba368195a87940b3/experiments/kv-deletion) (private), path `experiments/kv-deletion/`. Pipeline egress in MinIO `blades68/blades68-crew-groups`: `kvdel/raw/kvdel-raw-20261219T081731Z-11457503.tar.gz` (SHA-256 `e1808f9ac06bf5a0c3fb65d6d51c32ae084a05815bfee5c66fb58bd5eb92a88c`) and `kvdel/summary/kvdel-summary-20261219T081741Z-11457503.tar.gz` (SHA-256 `4b4434344ab314bbe3bea4aed15aeb4d37c97ed9eb52d065a6da70eabc690d54`).
- Run build: [kvdel-smoke build #3](https://tower-1.tail4e3622.ts.net:8443/teams/main/pipelines/kvdel-smoke/jobs/kvdel-smoke/builds/3).
