# KV-reuse repeated measurement — 16k case (n_ctx=16384)

**Gate: PASS** — PASS: all measurement gate items satisfied

## Scope and repeat design
- Case `16k`, `n_ctx=16384`, 3 rounds per arm, 3 independent fresh-process repetitions per arm. Balanced arm order across repetitions: ABC, BCA, CAB (plan).
- One arm per bounded GPU task and one `gpu-lock` hold; every arm is a fresh model process with a full pin check and model SHA-256 before load.
- Cases 8k and 16k are separate measurements and are never combined. A is a growth reference, not a matched B/C baseline.
- N=3 pairs gives descriptive dispersion only (raw values, median, min/max, sample SD); no precision or significance claim.

## Pins and settings
- Model `a1576fedd41618e838b197824cef6cdfe994f88833387f9f4bb10b73a9be9452` bytes `17665334432`; tokenizer `19564a48c4f71a2a1b937cce34c737a1e662b171c5f5d7edf641a15cd896f07d`; image `sha256:1599924676c64b7a5a9e19367614a954f90a19576988422b577f050f3df1a371`.
- Fixture `50874a8bad7522832b28f050278183a5ff4d58348399649b248c64d0e591f3f5`; manifest `5977f9255a6c3797efa0cc11bbf4152ecc68a8ed2a0df45bcf2a7b5324a1631e`; pilot gate `2987900c1e5f9deed38e45b029394d44c18b750453fa54764443c7d2030a6a1e` (pass=True, 16k preflight pass=True).
- Effective: n_ctx=16384 n_ctx_seq=16384 n_batch=512 n_ubatch=512 n_ctx_train=262144 model_desc=qwen3moe 30B.A3B Q4_K - Medium
- KV cache: type_k=f16 type_v=f16 cells=16384 allocation=1536.0 MiB (layers=48); offload=load_tensors: offloaded 49/49 layers to GPU; flash_attn=disabled; freq_scale=1.0; seed=42.

## Repeat schedule and raw arm outcomes
| rep | order | arm | task ok | status | worker rc | load s | warmup s | timed QF/trans+cont s | diag gen s | unload s |
|---:|---|---|:--:|---|---:|---:|---:|---:|---:|---:|
| 1 | A/B/C | A | true | arm_complete | 0 | 37.5022 | 0.6340 | 2.7768 | 2.5854 | 0.3219 |
| 1 | A/B/C | B | true | arm_complete | 0 | 3.4030 | 0.3381 | 13.1195 | 2.2796 | 0.0722 |
| 1 | A/B/C | C | true | arm_complete | 0 | 3.4875 | 0.3495 | 2.6299 | 2.5212 | 0.0784 |
| 2 | B/C/A | B | true | arm_complete | 0 | 4.0932 | 0.3606 | 14.0247 | 2.3331 | 0.0753 |
| 2 | B/C/A | C | true | arm_complete | 0 | 3.9547 | 0.3242 | 2.4771 | 2.3859 | 0.0775 |
| 2 | B/C/A | A | true | arm_complete | 0 | 3.9862 | 0.3398 | 2.7024 | 2.6411 | 0.0787 |
| 3 | C/A/B | C | true | arm_complete | 0 | 3.9110 | 0.3258 | 2.4840 | 2.3660 | 0.0738 |
| 3 | C/A/B | A | true | arm_complete | 0 | 3.8833 | 0.3265 | 2.6779 | 2.5802 | 0.0793 |
| 3 | C/A/B | B | true | arm_complete | 0 | 3.9571 | 0.3309 | 12.9297 | 2.1746 | 0.0742 |

## Primary matched outcome: B vs C post-ingestion transition + Q/F decode wall time
Primary per-round/per-pair values are raw; B includes clear + full survivor recomputation, C includes seq_rm/can_shift/seq_add and no survivor decode at surgery.

### Per round
| rep | round | B s | C s | B−C s | B/C | B recomputed tokens | C recomputed tokens |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 4.3917 | 0.9093 | 3.4824 | 4.8296 | 8720 | 0 |
| 1 | 2 | 4.3627 | 0.8597 | 3.5030 | 5.0745 | 8809 | 0 |
| 1 | 3 | 4.3651 | 0.8609 | 3.5042 | 5.0706 | 8898 | 0 |
| 2 | 1 | 4.6549 | 0.8490 | 3.8060 | 5.4830 | 8720 | 0 |
| 2 | 2 | 4.6212 | 0.8156 | 3.8056 | 5.6663 | 8809 | 0 |
| 2 | 3 | 4.7486 | 0.8125 | 3.9361 | 5.8442 | 8898 | 0 |
| 3 | 1 | 4.2730 | 0.8516 | 3.4214 | 5.0175 | 8720 | 0 |
| 3 | 2 | 4.3094 | 0.8190 | 3.4904 | 5.2617 | 8809 | 0 |
| 3 | 3 | 4.3474 | 0.8134 | 3.5340 | 5.3445 | 8898 | 0 |

### Total per pair over all rounds
| rep | order | B total s | C total s | B−C s | B/C | B incl ingest s | C incl ingest s | B−C incl ingest s | B/C incl ingest |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | A/B/C | 13.1195 | 2.6299 | 10.4896 | 4.9885 | 17.5214 | 7.3587 | 10.1626 | 2.3810 |
| 2 | B/C/A | 14.0247 | 2.4771 | 11.5477 | 5.6618 | 18.7680 | 6.9118 | 11.8562 | 2.7154 |
| 3 | C/A/B | 12.9297 | 2.4840 | 10.4457 | 5.2051 | 17.2138 | 6.9150 | 10.2988 | 2.4893 |

### Dispersion across three pairs (N=3 descriptive only; sample SD, n-1)
| metric | raw values | median | min | max | sample SD |
|---|---|---:|---:|---:|---:|
| B total s | [13.119498, 14.024739, 12.92974] | 13.1195 | 12.9297 | 14.0247 | 0.5852 |
| C total s | [2.629924, 2.47707, 2.484037] | 2.4840 | 2.4771 | 2.6299 | 0.0863 |
| B−C total s | [10.489574, 11.547669, 10.445703] | 10.4896 | 10.4457 | 11.5477 | 0.6239 |
| B/C total ratio | [4.9885, 5.6618, 5.2051] | 5.2051 | 4.9885 | 5.6618 | 0.3437 |
| B incl ingest s | [17.52137, 18.768, 17.213787] | 17.5214 | 17.2138 | 18.7680 | 0.8230 |
| C incl ingest s | [7.35875, 6.911815, 6.914995] | 6.9150 | 6.9118 | 7.3587 | 0.2571 |
| B−C incl ingest s | [10.16262, 11.856185, 10.298792] | 10.2988 | 10.1626 | 11.8562 | 0.9409 |
| B/C incl ingest | [2.381, 2.7154, 2.4893] | 2.4893 | 2.3810 | 2.7154 | 0.1706 |
| B tokens recomputed | [26427.0, 26427.0, 26427.0] | 26427.0000 | 26427.0000 | 26427.0000 | 0.0000 |

Per-round dispersion:
- Round 1: B median 4.3917 s (SD 0.1955), C median 0.8516 s (SD 0.0341), B−C median 3.4824 s, B/C median 5.0175
- Round 2: B median 4.3627 s (SD 0.1668), C median 0.8190 s (SD 0.0246), B−C median 3.5030 s, B/C median 5.2617
- Round 3: B median 4.3651 s (SD 0.2267), C median 0.8134 s (SD 0.0276), B−C median 3.5340 s, B/C median 5.3445

## Tokens, throughput, latency and cold-load separation
| arm key | recomputed tokens | timed decode tokens | D prefill tok/s | continuation tok/s | recompute tok/s | forced-F median latency ms | diag median latency ms | model hash s | load s | warmup s | diag phase s | unload s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| arm-16k-r1-a | 0 | 15115 | 6.0703 | 21.6072 | n/a | 11.74 | 11.62 | 14.3690 | 37.5022 | 0.6340 | 25.0450 | 0.3219 |
| arm-16k-r1-b | 26427 | 41542 | 6.9549 | 26.5498 | 2433.5168 | 9.60 | 9.97 | 10.6770 | 3.4030 | 0.3381 | 13.3941 | 0.0722 |
| arm-16k-r1-c | 0 | 15115 | 6.4710 | 22.8786 | n/a | 11.32 | 11.32 | 10.6900 | 3.4875 | 0.3495 | 25.6742 | 0.0784 |
| arm-16k-r2-b | 26427 | 41542 | 6.4489 | 24.5314 | 2282.3421 | 10.31 | 10.35 | 11.1660 | 4.0932 | 0.3606 | 14.0171 | 0.0753 |
| arm-16k-r2-c | 0 | 15115 | 6.9012 | 24.2921 | n/a | 10.69 | 10.67 | 10.8430 | 3.9547 | 0.3242 | 23.9740 | 0.0775 |
| arm-16k-r2-a | 0 | 15115 | 5.9529 | 22.2026 | n/a | 11.80 | 12.15 | 10.8560 | 3.9862 | 0.3398 | 25.1715 | 0.0787 |
| arm-16k-r3-c | 0 | 15115 | 6.9071 | 24.2227 | n/a | 10.67 | 10.64 | 10.7800 | 3.9110 | 0.3258 | 23.5846 | 0.0738 |
| arm-16k-r3-a | 0 | 15115 | 6.1704 | 22.4057 | n/a | 11.76 | 11.67 | 10.7380 | 3.8833 | 0.3265 | 24.5050 | 0.0793 |
| arm-16k-r3-b | 26427 | 41542 | 7.1495 | 26.6350 | 2475.1175 | 9.57 | 9.46 | 10.8030 | 3.9571 | 0.3309 | 12.8960 | 0.0742 |

Cold load/model-hash/warmup/unload are one-time per fresh process and reported separately from steady-state timed phases. Diagnostic replay/generation is excluded from primary timings.

## A growth reference (unmatched)
A retains every D_r and grows; it is not semantically or positionally matched to B/C.
| rep | total logical tokens | max position | total cont/timed s | load s | warmup s |
|---:|---:|---:|---:|---:|---:|
| 1 | 15115 | 15114 | 2.7768 | 37.5022 | 0.6340 |
| 2 | 15115 | 15114 | 2.7024 | 3.9862 | 0.3398 |
| 3 | 15115 | 15114 | 2.6779 | 3.8833 | 0.3265 |

- A dispersion: total tokens [15115.0, 15115.0, 15115.0], total timed s median 2.7024 (SD 0.0515).

## GPU VRAM baseline, peak and sampling
Device total/used/free are direct NVML measurements; 100 ms peaks are lower bounds and device usage includes other processes/driver.
| arm key | baseline free MiB | window min free MiB | window max used MiB | steady-state max used MiB | peak snapshot free MiB | sampler samples | interval med/min/max ms | per-process available |
|---|---:|---:|---:|---:|---:|---:|---|---|
| arm-16k-r1-a | 22664.3 | 2524.6 | 22051.4 | 22050.9 | 2525.1 | 759 | 100.0000/99.7620/100.2210 | true |
| arm-16k-r1-b | 22632.4 | 2639.1 | 21936.9 | 21907.8 | 2668.8 | 389 | 100.0000/99.9500/100.0490 | true |
| arm-16k-r1-c | 22702.3 | 2683.1 | 21892.9 | 21887.0 | 2689.0 | 413 | 100.0000/99.4960/100.5210 | true |
| arm-16k-r2-b | 22776.7 | 2697.2 | 21878.8 | 21876.6 | 2755.4 | 418 | 100.0000/99.6910/100.2200 | true |
| arm-16k-r2-c | 22767.6 | 2754.2 | 21821.8 | 21821.8 | 2754.2 | 394 | 100.0000/99.9040/100.0930 | true |
| arm-16k-r2-a | 22732.8 | 2569.4 | 22006.6 | 22000.0 | 2580.0 | 417 | 100.0000/99.9580/100.0450 | true |
| arm-16k-r3-c | 22745.6 | 2732.2 | 21843.8 | 21843.8 | 2732.2 | 389 | 100.0000/99.9560/100.0490 | true |
| arm-16k-r3-a | 22767.6 | 2628.2 | 21947.8 | 21947.8 | 2628.2 | 405 | 100.0000/99.9450/100.0470 | true |
| arm-16k-r3-b | 22767.6 | 2756.2 | 21819.8 | 21819.8 | 2756.2 | 386 | 100.0000/99.9290/100.0700 | true |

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
| 1 | 1 | false | 0 | n/a | 82.5083 | 76.7890 |
| 1 | 2 | true | n/a | 0.0014 | 86.4576 | 75.0580 |
| 1 | 3 | true | n/a | 0.0000 | 83.8093 | 76.6380 |
| 2 | 1 | false | 0 | n/a | 82.7649 | 81.4578 |
| 2 | 2 | true | n/a | 0.0014 | 82.7820 | 80.9303 |
| 2 | 3 | true | n/a | 0.0000 | 81.3504 | 79.0717 |
| 3 | 1 | false | 0 | n/a | 89.0626 | 80.9510 |
| 3 | 2 | true | n/a | 0.0014 | 88.4855 | 80.8137 |
| 3 | 3 | true | n/a | 0.0000 | 87.3417 | 81.6898 |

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
- `arm-16k-r1-a`: raw bundle `kvdel-reuse-measure-raw-16k-r1-A-20261219T193303Z-3ff0ca72.tar.gz` sha256 `fe649505c4b33291da34415bc828d43dda5079f96d76d435fa901e7216de9a25` read-back verified=True; failures: none
- `arm-16k-r1-b`: raw bundle `kvdel-reuse-measure-raw-16k-r1-B-20261219T193432Z-3ff0ca72.tar.gz` sha256 `bc52b2d779a59c05f08f028e1d375a87690177e786eafd49f42df9e68a4fcb47` read-back verified=True; failures: none
- `arm-16k-r1-c`: raw bundle `kvdel-reuse-measure-raw-16k-r1-C-20261219T193604Z-3ff0ca72.tar.gz` sha256 `612113a193c8ab81bbfc6a8b47814228b24b24ab3b21f0ea0d0bf7b54d8005ef` read-back verified=True; failures: none
- `arm-16k-r2-b`: raw bundle `kvdel-reuse-measure-raw-16k-r2-B-20261219T193736Z-3ff0ca72.tar.gz` sha256 `d2fcf48517075d5d7d2cebd6135ca8395296c1db11c73d038f429d1b4de30c9a` read-back verified=True; failures: none
- `arm-16k-r2-c`: raw bundle `kvdel-reuse-measure-raw-16k-r2-C-20261219T193909Z-3ff0ca72.tar.gz` sha256 `45f89337a586bc125c706246af9e4733e5ad7562b32fb3aedf870eebbbf92b70` read-back verified=True; failures: none
- `arm-16k-r2-a`: raw bundle `kvdel-reuse-measure-raw-16k-r2-A-20261219T194042Z-3ff0ca72.tar.gz` sha256 `cf005471ee878362b409bee31d3064ae89c3b5fcfd1b74e38e5a7804dee4bdac` read-back verified=True; failures: none
- `arm-16k-r3-c`: raw bundle `kvdel-reuse-measure-raw-16k-r3-C-20261219T194216Z-3ff0ca72.tar.gz` sha256 `66867c1c6266cdf57addc672d48d77b4ff8bb12d412df531392933befc99611c` read-back verified=True; failures: none
- `arm-16k-r3-a`: raw bundle `kvdel-reuse-measure-raw-16k-r3-A-20261219T194350Z-3ff0ca72.tar.gz` sha256 `cf99cd6e9a844f6a6d99e2221d7f7745691a039c3160dd154f9bfef449d9d314` read-back verified=True; failures: none
- `arm-16k-r3-b`: raw bundle `kvdel-reuse-measure-raw-16k-r3-B-20261219T194520Z-3ff0ca72.tar.gz` sha256 `fe4b83ea4dd14a985644fa7714ab078f13b7791df0da0dcf43a3b06c6c298576` read-back verified=True; failures: none
- Summary bundle produced by this build contains measurement_results.json, measurement_report.md, measure_gate.json, per-arm plots/reconciliation, prep/gate/pilot-gate copies and raw egress verification records.

