# KV-reuse matched repeated measurement — run report

Protocol: `experiments/kv-reuse/PROTOCOL.md`. This report covers the bounded repeated measurement after the passing pilot gate; it does **not** combine the 8k and 16k cases and does not claim statistical precision/significance (N=3 pairs descriptive dispersion only). Detailed per-case reports: `measure-8k-report.md`, `measure-16k-report.md`.

## Gates and provenance
- **8k gate: PASS** via CPU-only reanalysis build 7417675 of raw GPU arm artifacts from build 7417648 (commit `77d0514`); all 9 GPU arms succeeded and each raw bundle was put/read-back verified. Build 7417648 failed only its final gate-check because the analysis formula counted the 512 warmup decode tokens as steady-state timed tokens; fixed and reanalyzed CPU-only with no GPU rerun and no gpu-lock.
- **16k gate: PASS** on build 7417686 (commit `3ff0ca7`), 18m19s, all 9 GPU arms + per-arm raw put/read-back + aggregate gate + summary put/read-back succeeded on first build.
- Build 7417656 (first CPU reanalysis attempt) reached gate PASS but failed summary S3 put due a truncated `disable_ssl` scalar in the regenerated pipeline header; fixed in commit `3ff0ca7`.
- Per-arm lock acquire/release step timestamps and task durations are in `measure-build-provenance.json` (9 lock cycles per case: acquire -> one bounded arm task -> release first in sequential ensure -> package -> S3 put -> read-back verify; CPU prep/stage/tokenizer gate/analysis outside lock).
- Raw artifacts are retained per arm in S3 under `s3://blades68-crew-groups/kvdel-reuse/measure/raw/`; authoritative per-arm object names+SHA-256 are pinned in `raw-egress-8k-build7417648.json` and `raw-egress-16k-build7417686.json`.
- Authoritative summary bundles:
  - 8k: `s3://blades68-crew-groups/kvdel-reuse/measure/summary/kvdel-reuse-measure-summary-8k-20261219T192649Z-3ff0ca72.tar.gz` SHA-256 `9bc274a5254aff717d3b3e499fb7686be5256eca73a095a6157be798a3d8c797` (build 7417675)
  - 16k: `s3://blades68-crew-groups/kvdel-reuse/measure/summary/kvdel-reuse-measure-summary-16k-20261219T194543Z-3ff0ca72.tar.gz` SHA-256 `5de6e950a6d13d96fbb496b087cd188a7a88fe81b13d3660d03c453d126e3449` (build 7417686)

## Pins and settings (identical across all 18 arms)
- Model Qwen3-Coder-30B-A3B-Instruct GGUF SHA-256 `a1576fedd41618e838b197824cef6cdfe994f88833387f9f4bb10b73a9be9452`, 17,665,334,432 bytes; tokenizer SHA-256 `19564a48c4f71a2a1b937cce34c737a1e662b171c5f5d7edf641a15cd896f07d`; runtime image `sha256:1599924676c64b7a5a9e19367614a954f90a19576988422b577f050f3df1a371` (llama_cpp_python 0.3.38, vendored llama.cpp 56354d9).
- Effective per arm: F16 K/V, 49/49 layers offloaded, flash_attn disabled, native RoPE (freq_scale=1), n_batch=n_ubatch=512, seed 42, greedy continuation; model SHA-256 re-verified byte-for-byte before each arm load (one-time, excluded from steady state).

## 8k case (n_ctx=8192; fixture `7fcc927e3bc35d6b8c29f49ab8089a484a488e0ae41afd11a9c9e2006d18b27d`)

3 independent fresh-process repetitions per arm, balanced order ABC/BCA/CAB, 3 rounds each; one arm per bounded GPU task/lock hold. Primary outcome is post-ingestion transition + Q/F decode wall time (B recomputes survivors; C removes+shifts and recomputes 0 tokens). A is an unmatched growth reference.

| rep | order | B total s | C total s | B−C s | B/C | B incl ingest s | C incl ingest s | B−C incl ingest s | B/C incl ingest |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | A/B/C | 1.8574 | 1.6307 | 0.2268 | 1.1391 | 3.6160 | 3.5031 | 0.1129 | 1.0322 |
| 2 | B/C/A | 1.9626 | 1.6736 | 0.2890 | 1.1727 | 3.8193 | 3.5961 | 0.2232 | 1.0621 |
| 3 | C/A/B | 1.9636 | 1.6906 | 0.2730 | 1.1615 | 3.8166 | 3.7015 | 0.1151 | 1.0311 |

| metric (N=3, sample SD n−1) | raw values | median | min | max | sample SD |
|---|---|---:|---:|---:|---:|
| B total s | [1.857448, 1.962594, 1.963607] | 1.9626 | 1.8574 | 1.9636 | 0.0610 |
| C total s | [1.630664, 1.673596, 1.690576] | 1.6736 | 1.6307 | 1.6906 | 0.0309 |
| B−C total s | [0.226784, 0.288998, 0.273031] | 0.2730 | 0.2268 | 0.2890 | 0.0323 |
| B/C total ratio | [1.1391, 1.1727, 1.1615] | 1.1615 | 1.1391 | 1.1727 | 0.0171 |
| B incl ingest s | [3.616008, 3.819282, 3.816584] | 3.8166 | 3.6160 | 3.8193 | 0.1166 |
| C incl ingest s | [3.503113, 3.596097, 3.701458] | 3.5961 | 3.5031 | 3.7015 | 0.0992 |
| B−C incl ingest s | [0.112895, 0.223185, 0.115126] | 0.1151 | 0.1129 | 0.2232 | 0.0630 |
| B/C incl ingest ratio | [1.0322, 1.0621, 1.0311] | 1.0322 | 1.0311 | 1.0621 | 0.0176 |
| B tokens recomputed | [1851.0, 1851.0, 1851.0] | 1851.0000 | 1851.0000 | 1851.0000 | 0.0000 |

Per-round dispersion (median [sample SD] s; B/C ratio median):
- Round 1: B 0.6439 [0.0256], C 0.5844 [0.0132], B−C 0.0488 [0.0200], B/C 1.0825 [0.0340]
- Round 2: B 0.6374 [0.0176], C 0.5355 [0.0157], B−C 0.0779 [0.0147], B/C 1.1410 [0.0291]
- Round 3: B 0.6584 [0.0234], C 0.5343 [0.0129], B−C 0.1048 [0.0240], B/C 1.1980 [0.0466]

A growth reference (unmatched): logical tokens [6923.0, 6923.0, 6923.0]; total timed s median 1.8991 (SD 0.0743); one-time load s median 4.1131.

VRAM baseline/peak (direct NVML, 100 ms target; peaks are lower bounds; device includes other processes/driver):

| arm key | baseline free MiB | window min free MiB | window max used MiB | steady-state max used MiB | peak snapshot free MiB | samples | interval median ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| arm-8k-r1-a | 22819.6 | 4248.1 | 20327.9 | 20323.9 | 4258.2 | 870 | 100.00 |
| arm-8k-r1-b | 22835.5 | 4376.2 | 20199.8 | 20199.8 | 4376.2 | 111 | 100.00 |
| arm-8k-r1-c | 22835.5 | 4374.2 | 20201.8 | 20201.8 | 4374.2 | 153 | 100.00 |
| arm-8k-r2-b | 22889.4 | 4370.4 | 20205.6 | 20205.6 | 4382.4 | 109 | 100.00 |
| arm-8k-r2-c | 22871.9 | 4400.6 | 20175.4 | 20167.4 | 4408.6 | 159 | 100.00 |
| arm-8k-r2-a | 22894.2 | 4241.2 | 20334.8 | 20334.8 | 4241.2 | 175 | 100.00 |
| arm-8k-r3-c | 22838.9 | 4407.6 | 20168.4 | 20168.4 | 4407.6 | 157 | 100.00 |
| arm-8k-r3-a | 22795.0 | 4207.6 | 20368.4 | 20368.3 | 4207.7 | 171 | 100.00 |
| arm-8k-r3-b | 22739.2 | 4279.9 | 20296.1 | 20296.1 | 4287.9 | 108 | 100.00 |

Backend KV capacity is directly observed from the runtime startup log (cells/allocation/type); live/reusable cell counters, interior cell occupancy, backend token identity and K/V contents are **unavailable**, physical cell reuse is **unverified**, and no weights/KV VRAM split is inferred. Per-process VRAM is available but host PID attribution is lifecycle-inferred (`namespace_exact=false`).

## 16k case (n_ctx=16384; fixture `50874a8bad7522832b28f050278183a5ff4d58348399649b248c64d0e591f3f5`)

3 independent fresh-process repetitions per arm, balanced order ABC/BCA/CAB, 3 rounds each; one arm per bounded GPU task/lock hold. Primary outcome is post-ingestion transition + Q/F decode wall time (B recomputes survivors; C removes+shifts and recomputes 0 tokens). A is an unmatched growth reference.

| rep | order | B total s | C total s | B−C s | B/C | B incl ingest s | C incl ingest s | B−C incl ingest s | B/C incl ingest |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | A/B/C | 13.1195 | 2.6299 | 10.4896 | 4.9885 | 17.5214 | 7.3587 | 10.1626 | 2.3810 |
| 2 | B/C/A | 14.0247 | 2.4771 | 11.5477 | 5.6618 | 18.7680 | 6.9118 | 11.8562 | 2.7154 |
| 3 | C/A/B | 12.9297 | 2.4840 | 10.4457 | 5.2051 | 17.2138 | 6.9150 | 10.2988 | 2.4893 |

| metric (N=3, sample SD n−1) | raw values | median | min | max | sample SD |
|---|---|---:|---:|---:|---:|
| B total s | [13.119498, 14.024739, 12.92974] | 13.1195 | 12.9297 | 14.0247 | 0.5852 |
| C total s | [2.629924, 2.47707, 2.484037] | 2.4840 | 2.4771 | 2.6299 | 0.0863 |
| B−C total s | [10.489574, 11.547669, 10.445703] | 10.4896 | 10.4457 | 11.5477 | 0.6239 |
| B/C total ratio | [4.9885, 5.6618, 5.2051] | 5.2051 | 4.9885 | 5.6618 | 0.3437 |
| B incl ingest s | [17.52137, 18.768, 17.213787] | 17.5214 | 17.2138 | 18.7680 | 0.8230 |
| C incl ingest s | [7.35875, 6.911815, 6.914995] | 6.9150 | 6.9118 | 7.3587 | 0.2571 |
| B−C incl ingest s | [10.16262, 11.856185, 10.298792] | 10.2988 | 10.1626 | 11.8562 | 0.9409 |
| B/C incl ingest ratio | [2.381, 2.7154, 2.4893] | 2.4893 | 2.3810 | 2.7154 | 0.1706 |
| B tokens recomputed | [26427.0, 26427.0, 26427.0] | 26427.0000 | 26427.0000 | 26427.0000 | 0.0000 |

Per-round dispersion (median [sample SD] s; B/C ratio median):
- Round 1: B 4.3917 [0.1955], C 0.8516 [0.0341], B−C 3.4824 [0.2067], B/C 5.0175 [0.3364]
- Round 2: B 4.3627 [0.1668], C 0.8190 [0.0246], B−C 3.5030 [0.1785], B/C 5.2617 [0.3025]
- Round 3: B 4.3651 [0.2267], C 0.8134 [0.0276], B−C 3.5340 [0.2412], B/C 5.3445 [0.3923]

A growth reference (unmatched): logical tokens [15115.0, 15115.0, 15115.0]; total timed s median 2.7024 (SD 0.0515); one-time load s median 3.9862.

VRAM baseline/peak (direct NVML, 100 ms target; peaks are lower bounds; device includes other processes/driver):

| arm key | baseline free MiB | window min free MiB | window max used MiB | steady-state max used MiB | peak snapshot free MiB | samples | interval median ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| arm-16k-r1-a | 22664.3 | 2524.6 | 22051.4 | 22050.9 | 2525.1 | 759 | 100.00 |
| arm-16k-r1-b | 22632.4 | 2639.1 | 21936.9 | 21907.8 | 2668.8 | 389 | 100.00 |
| arm-16k-r1-c | 22702.3 | 2683.1 | 21892.9 | 21887.0 | 2689.0 | 413 | 100.00 |
| arm-16k-r2-b | 22776.7 | 2697.2 | 21878.8 | 21876.6 | 2755.4 | 418 | 100.00 |
| arm-16k-r2-c | 22767.6 | 2754.2 | 21821.8 | 21821.8 | 2754.2 | 394 | 100.00 |
| arm-16k-r2-a | 22732.8 | 2569.4 | 22006.6 | 22000.0 | 2580.0 | 417 | 100.00 |
| arm-16k-r3-c | 22745.6 | 2732.2 | 21843.8 | 21843.8 | 2732.2 | 389 | 100.00 |
| arm-16k-r3-a | 22767.6 | 2628.2 | 21947.8 | 21947.8 | 2628.2 | 405 | 100.00 |
| arm-16k-r3-b | 22767.6 | 2756.2 | 21819.8 | 21819.8 | 2756.2 | 386 | 100.00 |

Backend KV capacity is directly observed from the runtime startup log (cells/allocation/type); live/reusable cell counters, interior cell occupancy, backend token identity and K/V contents are **unavailable**, physical cell reuse is **unverified**, and no weights/KV VRAM split is inferred. Per-process VRAM is available but host PID attribution is lifecycle-inferred (`namespace_exact=false`).

## Deviations and anomalies (explicit)
- Analysis-code discrepancy: first 8k build 7417648 failed only final gate because `summarize_ops` counts 512 warmup decode tokens in timed tokens; fixed accounting and reanalyzed CPU-only from exact sha256-verified raw bundles in build 7417675 (no GPU rerun). First reanalysis build 7417656 had a truncated `disable_ssl` pipeline scalar; fixed in `3ff0ca7`.
- One arm per fresh GPU task/lock hold (9 per case); each arm re-hashes the full 17.67 GB model before load. One-time cold load was 72.59 s for `arm-8k-r1-a` and 37.50 s for `arm-16k-r1-a` vs ~3.5-4.5 s for other arms; steady-state timed phases were unaffected and cold load is reported separately (raw data retained; cause not inferred).
- VRAM headroom: baseline free VRAM was 22,632–22,894 MiB across arms (above the 20480 MiB floor); minimum sampler-observed free in any arm window was 2524.6 MiB at 16k (above the 2048 MiB requirement). NVML device usage includes driver/other-process overhead; peaks are lower bounds at 100 ms cadence.
- 16k fixture adds the frozen 8192-ID P8K prefix ahead of P for all arms, varying context capacity and retained prefix together; compare B/C only within each case, never across sizes.
- C's retained survivors attended to deleted D and K-shift can alter numerical state; B recomputed without D; diagnostics are quality outputs only, not an equivalence or task-quality gate.
- N=3 gives descriptive dispersion only; no precision or significance claim. A is a growth reference, not a matched baseline.
- BUILD_* env vars are not exposed to task shells on this target; authoritative build IDs and lock acquire/release step timestamps were captured from the Concourse builds/events API in `measure-build-provenance.json`.

## Artifacts in this repo
- `measure-8k-report.md`, `measure-8k-gate.json`, `measure-8k-results.json.gz`, `measure-8k-vram/`, `measure-8k-provenance.json`
- `measure-16k-report.md`, `measure-16k-gate.json`, `measure-16k-results.json.gz`, `measure-16k-vram/`, `measure-16k-provenance.json`
- `raw-egress-8k-build7417648.json`, `raw-egress-16k-build7417686.json` (per-arm raw S3 object names + SHA-256)
- `measure-build-provenance.json` (build IDs, timings, 9 lock cycles per case, artifacts)
- `measure-plan.json` (predeclared schedule, bounds, stop conditions, pilot-derived estimates)

