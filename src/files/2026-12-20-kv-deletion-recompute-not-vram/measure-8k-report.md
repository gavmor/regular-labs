# KV-reuse repeated measurement — 8k case (n_ctx=8192)

**Gate: PASS** — PASS: all measurement gate items satisfied

## Scope and repeat design
- Case `8k`, `n_ctx=8192`, 3 rounds per arm, 3 independent fresh-process repetitions per arm. Balanced arm order across repetitions: ABC, BCA, CAB (plan).
- One arm per bounded GPU task and one `gpu-lock` hold; every arm is a fresh model process with a full pin check and model SHA-256 before load.
- Cases 8k and 16k are separate measurements and are never combined. A is a growth reference, not a matched B/C baseline.
- N=3 pairs gives descriptive dispersion only (raw values, median, min/max, sample SD); no precision or significance claim.

## Pins and settings
- Model `a1576fedd41618e838b197824cef6cdfe994f88833387f9f4bb10b73a9be9452` bytes `17665334432`; tokenizer `19564a48c4f71a2a1b937cce34c737a1e662b171c5f5d7edf641a15cd896f07d`; image `sha256:1599924676c64b7a5a9e19367614a954f90a19576988422b577f050f3df1a371`.
- Fixture `7fcc927e3bc35d6b8c29f49ab8089a484a488e0ae41afd11a9c9e2006d18b27d`; manifest `fbbb74ad32aeb2b5f490635d283bccabefb7e330a6a9d261cd0dbe4ee00b5df3`; pilot gate `2987900c1e5f9deed38e45b029394d44c18b750453fa54764443c7d2030a6a1e` (pass=True, 16k preflight pass=True).
- Effective: n_ctx=8192 n_ctx_seq=8192 n_batch=512 n_ubatch=512 n_ctx_train=262144 model_desc=qwen3moe 30B.A3B Q4_K - Medium
- KV cache: type_k=f16 type_v=f16 cells=8192 allocation=768.0 MiB (layers=48); offload=load_tensors: offloaded 49/49 layers to GPU; flash_attn=disabled; freq_scale=1.0; seed=42.

## Repeat schedule and raw arm outcomes
| rep | order | arm | task ok | status | worker rc | load s | warmup s | timed QF/trans+cont s | diag gen s | unload s |
|---:|---|---|:--:|---|---:|---:|---:|---:|---:|---:|
| 1 | A/B/C | A | true | arm_complete | 0 | 72.5904 | 0.6354 | 1.9936 | 1.8557 | 0.3044 |
| 1 | A/B/C | B | true | arm_complete | 0 | 4.5079 | 0.3271 | 1.8574 | 1.3761 | 0.0585 |
| 1 | A/B/C | C | true | arm_complete | 0 | 3.9964 | 0.3290 | 1.6307 | 1.5634 | 0.0577 |
| 2 | B/C/A | B | true | arm_complete | 0 | 4.0578 | 0.3443 | 1.9626 | 1.4047 | 0.0595 |
| 2 | B/C/A | C | true | arm_complete | 0 | 4.1091 | 0.3256 | 1.6736 | 1.6215 | 0.0671 |
| 2 | B/C/A | A | true | arm_complete | 0 | 4.1131 | 0.3419 | 1.8991 | 1.8135 | 0.0632 |
| 3 | C/A/B | C | true | arm_complete | 0 | 4.0470 | 0.3366 | 1.6906 | 1.5709 | 0.0556 |
| 3 | C/A/B | A | true | arm_complete | 0 | 4.0045 | 0.3252 | 1.8471 | 1.7901 | 0.0602 |
| 3 | C/A/B | B | true | arm_complete | 0 | 4.0132 | 0.3354 | 1.9636 | 1.4256 | 0.0562 |

## Primary matched outcome: B vs C post-ingestion transition + Q/F decode wall time
Primary per-round/per-pair values are raw; B includes clear + full survivor recomputation, C includes seq_rm/can_shift/seq_add and no survivor decode at surgery.

### Per round
| rep | round | B s | C s | B−C s | B/C | B recomputed tokens | C recomputed tokens |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 0.6158 | 0.5688 | 0.0469 | 1.0825 | 528 | 0 |
| 1 | 2 | 0.6079 | 0.5327 | 0.0751 | 1.1410 | 617 | 0 |
| 1 | 3 | 0.6338 | 0.5291 | 0.1048 | 1.1980 | 706 | 0 |
| 2 | 1 | 0.6668 | 0.5844 | 0.0824 | 1.1411 | 528 | 0 |
| 2 | 2 | 0.6374 | 0.5355 | 0.1019 | 1.1902 | 617 | 0 |
| 2 | 3 | 0.6584 | 0.5537 | 0.1047 | 1.1891 | 706 | 0 |
| 3 | 1 | 0.6439 | 0.5951 | 0.0488 | 1.0820 | 528 | 0 |
| 3 | 2 | 0.6391 | 0.5612 | 0.0779 | 1.1388 | 617 | 0 |
| 3 | 3 | 0.6806 | 0.5343 | 0.1463 | 1.2739 | 706 | 0 |

### Total per pair over all rounds
| rep | order | B total s | C total s | B−C s | B/C | B incl ingest s | C incl ingest s | B−C incl ingest s | B/C incl ingest |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | A/B/C | 1.8574 | 1.6307 | 0.2268 | 1.1391 | 3.6160 | 3.5031 | 0.1129 | 1.0322 |
| 2 | B/C/A | 1.9626 | 1.6736 | 0.2890 | 1.1727 | 3.8193 | 3.5961 | 0.2232 | 1.0621 |
| 3 | C/A/B | 1.9636 | 1.6906 | 0.2730 | 1.1615 | 3.8166 | 3.7015 | 0.1151 | 1.0311 |

### Dispersion across three pairs (N=3 descriptive only; sample SD, n-1)
| metric | raw values | median | min | max | sample SD |
|---|---|---:|---:|---:|---:|
| B total s | [1.857448, 1.962594, 1.963607] | 1.9626 | 1.8574 | 1.9636 | 0.0610 |
| C total s | [1.630664, 1.673596, 1.690576] | 1.6736 | 1.6307 | 1.6906 | 0.0309 |
| B−C total s | [0.226784, 0.288998, 0.273031] | 0.2730 | 0.2268 | 0.2890 | 0.0323 |
| B/C total ratio | [1.1391, 1.1727, 1.1615] | 1.1615 | 1.1391 | 1.1727 | 0.0171 |
| B incl ingest s | [3.616008, 3.819282, 3.816584] | 3.8166 | 3.6160 | 3.8193 | 0.1166 |
| C incl ingest s | [3.503113, 3.596097, 3.701458] | 3.5961 | 3.5031 | 3.7015 | 0.0992 |
| B−C incl ingest s | [0.112895, 0.223185, 0.115126] | 0.1151 | 0.1129 | 0.2232 | 0.0630 |
| B/C incl ingest | [1.0322, 1.0621, 1.0311] | 1.0322 | 1.0311 | 1.0621 | 0.0176 |
| B tokens recomputed | [1851.0, 1851.0, 1851.0] | 1851.0000 | 1851.0000 | 1851.0000 | 0.0000 |

Per-round dispersion:
- Round 1: B median 0.6439 s (SD 0.0256), C median 0.5844 s (SD 0.0132), B−C median 0.0488 s, B/C median 1.0825
- Round 2: B median 0.6374 s (SD 0.0176), C median 0.5355 s (SD 0.0157), B−C median 0.0779 s, B/C median 1.1410
- Round 3: B median 0.6584 s (SD 0.0234), C median 0.5343 s (SD 0.0129), B−C median 0.1048 s, B/C median 1.1980

## Tokens, throughput, latency and cold-load separation
| arm key | recomputed tokens | timed decode tokens | D prefill tok/s | continuation tok/s | recompute tok/s | forced-F median latency ms | diag median latency ms | model hash s | load s | warmup s | diag phase s | unload s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| arm-8k-r1-a | 0 | 6923 | 12.5373 | 30.0968 | n/a | 7.58 | 8.02 | 14.3310 | 72.5904 | 0.6354 | 7.8854 | 0.3044 |
| arm-8k-r1-b | 1851 | 8774 | 17.7066 | 41.9773 | 4323.7258 | 5.21 | 5.32 | 11.9690 | 4.5079 | 0.3271 | 1.8456 | 0.0585 |
| arm-8k-r1-c | 0 | 6923 | 16.5982 | 36.8440 | n/a | 6.20 | 6.22 | 10.8090 | 3.9964 | 0.3290 | 6.7491 | 0.0577 |
| arm-8k-r2-b | 1851 | 8774 | 16.7705 | 39.7244 | 4093.4211 | 5.71 | 5.41 | 10.9270 | 4.0578 | 0.3443 | 1.8931 | 0.0595 |
| arm-8k-r2-c | 0 | 6923 | 16.1654 | 35.8987 | n/a | 6.29 | 6.53 | 10.9650 | 4.1091 | 0.3256 | 7.0833 | 0.0671 |
| arm-8k-r2-a | 0 | 6923 | 12.2785 | 31.5942 | n/a | 7.70 | 7.62 | 10.9250 | 4.1131 | 0.3419 | 7.8911 | 0.0632 |
| arm-8k-r3-c | 0 | 6923 | 15.4438 | 35.5368 | n/a | 6.58 | 6.24 | 10.8730 | 4.0470 | 0.3366 | 6.8551 | 0.0556 |
| arm-8k-r3-a | 0 | 6923 | 12.6454 | 32.4833 | n/a | 7.35 | 7.31 | 10.9970 | 4.0045 | 0.3252 | 7.7467 | 0.0602 |
| arm-8k-r3-b | 1851 | 8774 | 16.7974 | 39.6422 | 4112.7119 | 5.36 | 5.37 | 10.8400 | 4.0132 | 0.3354 | 1.9203 | 0.0562 |

Cold load/model-hash/warmup/unload are one-time per fresh process and reported separately from steady-state timed phases. Diagnostic replay/generation is excluded from primary timings.

## A growth reference (unmatched)
A retains every D_r and grows; it is not semantically or positionally matched to B/C.
| rep | total logical tokens | max position | total cont/timed s | load s | warmup s |
|---:|---:|---:|---:|---:|---:|
| 1 | 6923 | 6922 | 1.9936 | 72.5904 | 0.6354 |
| 2 | 6923 | 6922 | 1.8991 | 4.1131 | 0.3419 |
| 3 | 6923 | 6922 | 1.8471 | 4.0045 | 0.3252 |

- A dispersion: total tokens [6923.0, 6923.0, 6923.0], total timed s median 1.8991 (SD 0.0743).

## GPU VRAM baseline, peak and sampling
Device total/used/free are direct NVML measurements; 100 ms peaks are lower bounds and device usage includes other processes/driver.
| arm key | baseline free MiB | window min free MiB | window max used MiB | steady-state max used MiB | peak snapshot free MiB | sampler samples | interval med/min/max ms | per-process available |
|---|---:|---:|---:|---:|---:|---:|---|---|
| arm-8k-r1-a | 22819.6 | 4248.1 | 20327.9 | 20323.9 | 4258.2 | 870 | 100.0000/99.1590/100.8500 | true |
| arm-8k-r1-b | 22835.5 | 4376.2 | 20199.8 | 20199.8 | 4376.2 | 111 | 100.0000/99.9660/100.0300 | true |
| arm-8k-r1-c | 22835.5 | 4374.2 | 20201.8 | 20201.8 | 4374.2 | 153 | 100.0000/99.8930/100.1030 | true |
| arm-8k-r2-b | 22889.4 | 4370.4 | 20205.6 | 20205.6 | 4382.4 | 109 | 100.0000/99.7500/100.2160 | true |
| arm-8k-r2-c | 22871.9 | 4400.6 | 20175.4 | 20167.4 | 4408.6 | 159 | 100.0000/99.9470/100.0560 | true |
| arm-8k-r2-a | 22894.2 | 4241.2 | 20334.8 | 20334.8 | 4241.2 | 175 | 100.0000/99.9630/100.0490 | true |
| arm-8k-r3-c | 22838.9 | 4407.6 | 20168.4 | 20168.4 | 4407.6 | 157 | 100.0000/99.8210/100.1780 | true |
| arm-8k-r3-a | 22795.0 | 4207.6 | 20368.4 | 20368.3 | 4207.7 | 171 | 100.0000/99.9560/100.0440 | true |
| arm-8k-r3-b | 22739.2 | 4279.9 | 20296.1 | 20296.1 | 4287.9 | 108 | 100.0000/99.8960/100.0610 | true |

Per-process NVML attribution is lifecycle-inferred because the container PID namespace hides the worker host PID (`namespace_exact=false`); see per-arm `vram_plots/<arm>/vram_reconciliation.json`. No synthetic weights/KV VRAM split is presented.

## Backend KV capacity vs occupancy and verification limits
- Directly observable backend capacity: runtime startup log reports KV cells, layers and allocation for the effective `n_ctx`; type_k/type_v are runtime-reported (F16 pinned). Active tokens are the logical sequence length from journals; maximum usable tokens is the runtime-reported `n_ctx`/cell capacity.
- **Unavailable**: live/reusable KV cell counters; interior cell occupancy; backend token identity; K/V contents. Python shadow ledger is bookkeeping only and is never reported as hardware occupancy.
- **Unverified**: physical cell reuse. Successful append into reclaimed logical positions and extrema changes do not prove per-cell reuse. `seq_rm` returns bool; `seq_add` has no boolean return; verification is limited to extrema/can_shift.
- Allocated KV VRAM is reserved at context creation; logical deletion/reuse is not expected to reduce allocated VRAM. A flat VRAM curve is not evidence of failure.

## Quality diagnostics (separate from primary timings; not an equivalence gate)
B vs C include K-shift numerical effects and C's retained survivors attended to deleted D; equal survivor IDs/positions do not imply identical KV tensors, logits or task quality.
| rep | round | B/C exact | first divergence | matching prefix mean logprob Δ (B−C) | B tok/s | C tok/s |
|---:|---:|:--:|---:|---:|---:|---:|
| 1 | 1 | false | 0 | n/a | 140.4359 | 121.3431 |
| 1 | 2 | true | n/a | 0.0026 | 141.0894 | 122.9996 |
| 1 | 3 | true | n/a | 0.0005 | 137.1263 | 124.1113 |
| 2 | 1 | false | 0 | n/a | 134.4015 | 117.1164 |
| 2 | 2 | true | n/a | 0.0026 | 140.2838 | 120.8169 |
| 2 | 3 | true | n/a | 0.0005 | 135.5151 | 117.3730 |
| 3 | 1 | false | 0 | n/a | 135.6959 | 121.3440 |
| 3 | 2 | true | n/a | 0.0026 | 134.9018 | 122.2709 |
| 3 | 3 | true | n/a | 0.0005 | 133.4746 | 123.0606 |

Generated diagnostic texts and per-token logprobs are preserved in `measurement_results.json` (and fully in raw arm artifacts).

## Deviations, blind spots and stop conditions
- One arm per fresh GPU task and gpu-lock hold (9 tasks per case); each arm re-hashes the full 17.67 GB model before load and that one-time hash is excluded from steady-state timings.
- Per-process NVML host PID attribution is lifecycle-inferred (namespace_exact=false) because the task container PID namespace hides host PIDs; device total/used/free are direct NVML.
- Live/reusable KV cell counters, interior cell occupancy, backend token identity and K/V contents are unavailable; Python shadow ledger is bookkeeping only and never reported as hardware occupancy.
- Physical cell reuse is unverified: successful appends into reclaimed logical positions and extrema checks are logical/not per-cell proof; seq_rm returns bool, seq_add has no boolean return.
- KV VRAM allocation is reserved at context creation; logical deletion is not expected to lower allocated VRAM; no synthetic weights/KV split is inferred.
- NVML sampling target is 100 ms; transient peaks shorter than the cadence are lower bounds; device usage includes other processes and driver overhead.
- The 16k case adds an 8192-ID P8K prefix ahead of P for all arms, varying capacity and retained prefix length together; B/C are compared only within each case and never combined across sizes.
- C's retained survivors attended to deleted D and K-shift can alter numerical state; B recomputed without D; equal survivor IDs/positions do not imply identical KV tensors, logits or task quality.
- Diagnostics (isolated fresh-replay 64-token greedy generations with EOS/stop masked) are quality outputs only and excluded from primary timings; they are not a semantic equivalence gate.
- Cold load, model hash, warmup, diagnostics and unload are reported separately from steady-state timed phases; N=3 gives descriptive dispersion only, no significance claim.
- BUILD_* env vars are not exposed to task shells on this deployment; authoritative build IDs and gpu-lock acquire/release step timestamps are recorded in the repo results build-provenance JSON from the Concourse API after build completion. Per-arm ensure ordering (release first, then package/put/verify) is structural.

## Raw artifacts and reproducibility
- `arm-8k-r1-a`: raw bundle `kvdel-reuse-measure-raw-8k-r1-A-20261219T191203Z-77d0514b.tar.gz` sha256 `9969e396af4d6113a5d44a9ba8f41909b84a9b6c3583d0e081528a0e44d9760e` read-back verified=True; failures: none
- `arm-8k-r1-b`: raw bundle `kvdel-reuse-measure-raw-8k-r1-B-20261219T191302Z-77d0514b.tar.gz` sha256 `af9abdaf5c7c3f34277d78046edf250eb0beff03a7c2882cac4f641efa62df26` read-back verified=True; failures: none
- `arm-8k-r1-c`: raw bundle `kvdel-reuse-measure-raw-8k-r1-C-20261219T191406Z-77d0514b.tar.gz` sha256 `6be76e52721aa5b381c9d313aabf8f0fcc7c54873a1ea20c4aeef003fd77d6aa` read-back verified=True; failures: none
- `arm-8k-r2-b`: raw bundle `kvdel-reuse-measure-raw-8k-r2-B-20261219T191507Z-77d0514b.tar.gz` sha256 `537c1d4601ce83d42cd068a9f9ec9471d0a7a254ee07ecc57ae4439b9582f5ac` read-back verified=True; failures: none
- `arm-8k-r2-c`: raw bundle `kvdel-reuse-measure-raw-8k-r2-C-20261219T191619Z-77d0514b.tar.gz` sha256 `3bbb5762886a4f6b298101b2a2dc03c60c61f058751ea217bb6d89bff6333a28` read-back verified=True; failures: none
- `arm-8k-r2-a`: raw bundle `kvdel-reuse-measure-raw-8k-r2-A-20261219T191726Z-77d0514b.tar.gz` sha256 `44d819ef405f72376ff531befd01f1920ec99bae683ecf49f1e1c0f90ef10972` read-back verified=True; failures: none
- `arm-8k-r3-c`: raw bundle `kvdel-reuse-measure-raw-8k-r3-C-20261219T191830Z-77d0514b.tar.gz` sha256 `08f5bf34c63aa906d1919bad37e216b340164dfe74350090d54dd5032bb7c051` read-back verified=True; failures: none
- `arm-8k-r3-a`: raw bundle `kvdel-reuse-measure-raw-8k-r3-A-20261219T191937Z-77d0514b.tar.gz` sha256 `dec12e120966244d12751936a65abaad32c1907319cbdf1d08177c5364137523` read-back verified=True; failures: none
- `arm-8k-r3-b`: raw bundle `kvdel-reuse-measure-raw-8k-r3-B-20261219T192036Z-77d0514b.tar.gz` sha256 `f741d642fb1328cb52f70c51a67a16b1629101e19fc62456b07ad1888d299d6c` read-back verified=True; failures: none
- Summary bundle produced by this build contains measurement_results.json, measurement_report.md, measure_gate.json, per-arm plots/reconciliation, prep/gate/pilot-gate copies and raw egress verification records.

