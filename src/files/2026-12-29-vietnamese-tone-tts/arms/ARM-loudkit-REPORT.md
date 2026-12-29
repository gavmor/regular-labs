# loudkit/LoudR (loudreader/loudr-1) — CPU negative comparison

**Status: complete, not dropped.** The arm passed the combined 3 GB gate and ran all 36 samples (12 stimuli × 3 seeds) on CPU in Concourse build `vietnamese-tone-tts/loudkit/3` (build id 7420094, [link](https://tower-1.tail4e3622.ts.net:8443/teams/main/pipelines/vietnamese-tone-tts/jobs/loudkit/builds/3)), 12m42s, no gpu-lock. loudr-1 covers ten European languages and no Vietnamese, so this is a **negative comparison for tone**: it records that the arm runs and what it costs, nothing about tone accuracy. Tags: [D] = documented in a committed manifest, protocol or upstream metadata; [S] = hypothesis or convention.

## What ran

- Arm: `loudkit/LoudR`, model `loudreader/loudr-1` pinned at commit `7b12fa77eb68e42a207239cf9750aa3be4fb1862` [D: manifest `model.commit`; HF API `sha` agrees, retrieved in this card]. Toolkit `loudreader/loudkit` 0.2.0 at commit `d4be8acdaf3d19c4b207945088dad0328129c52b` [D].
- Backend: CPU Torch `2.14.1+cpu`, 8 torch threads, Python 3.12.16, non-enrollment voice `joe`, cold cache, 24 kHz output [D: manifest `environment`, `model`, results rows].
- Licence: **Apache-2.0** for loudkit code and loudr-1 weights [D: `protocol.yml` roster; `loudkit/preflight.json` `license`; HF model card `license: apache-2.0`]. Recorded, not a blocker. The raw manifest has no licence field.
- Model files: 69 hashed in `loudkit-raw-manifest.json` `file_hashes`. 68 match the model's own `SHA256SUMS`; `SHA256SUMS` is the 69th and has no self-entry (`sha256sums_match: null`). Key hashes:

| File | Bytes | SHA-256 |
|---|---:|---|
| `loudr-1.safetensors` | 746,632,228 | `9ec32aa1664e64b538d73324f70e2475fb67f4bcc0955ec3116e0b8b7c9a74de` |
| `tokenizer.json` | 69,989 | `69632f47220a788a52ce2661d096453c5655e9bf25289d89a8d832c46ee07dbf` |
| `release.json` | 17,822 | `ad879624053121f98bbb85a26999ad1c12f3b02da4377890f724fae84e41fa5a` |
| `manifest.json` | 6,985 | `a07d0074370b484ebb95a4d7990640f5815ae9cf6a36e1d7327e21bde01a7c02` |
| `SHA256SUMS` | 11,197 | `353bef7e85ca5215ed6f0155d804c8c91bfefe6902d7934afe6dd0f4558ac947` |
| `voices/joe.safetensors` (voice used) | 165,536 | in manifest `file_hashes` |

  The remaining 63 `voices/*.safetensors` hashes are in the manifest.
- Setup: model download 45.75 s, load 4.10 s (excluded from RTF).
- Protocol prompt hash `sha256:b7328c66203b680e2ab7e820558667893603bcc76d437958e8712840bc1def57` [D: manifest `prompt_hash`]. Stimuli: `ma, má, mà, mả, mã, mạ, ba, bá, bà, bả, bã, bạ`; seeds 11, 23, 47.
- Concourse builds (pipeline `vietnamese-tone-tts`, job `loudkit`): #1 = 7418578 failed, #2 = 7419598 failed, **#3 = 7420094 succeeded (published)**. Commits: `964c3e0` wire loudkit job and combined gate; `309846c` fix S3 regexp; `81e37c6` publish manifest and clips.
- Scoring: `"Not performed by this runner."` (manifest `scoring`).

## Size preflight

Gate **PASS**: **2,081,907,553 bytes across 202 files**, below the exclusive 3,000,000,000-byte limit [D: build 3 preflight task, `loudkit_budget.py gate`; handoff t_3dc929a1].

| Component | Files | Bytes |
|---|---:|---:|
| Model snapshot (`loudreader/loudr-1`, HEAD-checked `Content-Length`; `loudkit/preflight.json`, manifest `preflight.bytes`) | 69 | 756,876,421 |
| Runtime: 47 hash-pinned wheels incl. `torch 2.14.1+cpu` (345,575,526) + loudkit source at pinned commit (8,087,669) | not split out | 353,663,195 |
| Scoring inventory (Whisper-small, counted here, **not** downloaded by this job) | not split out | 971,367,937 |
| **Total** | **202** | **2,081,907,553** |

The model-component bytes and file count are checked against the committed `loudkit-raw-manifest.json` (`preflight.bytes` = 756,876,421, 69 sizes). The runtime and scoring rows, and the 202-file total, come from the build log and handoff; the per-component file counts for runtime and scoring were not given and are not re-derived here. The standalone model-only preflight (commit `c047835`, `loudkit/preflight.json`) is also PASS.

## Per-sample results

36/36 `status: ok`, `hit_token_cap: false` on every row, language `pt` on every row. Generated from `loudkit-raw-manifest.json` `results[]` by a throwaway script (not committed). Summary:

- RTF (synthesis seconds ÷ output audio seconds; model load, warm-up and WAV writing excluded; `perf_counter` around `engine.synthesize()`): min **9.542**, median **15.921**, mean 15.557, max **18.266**. Per-seed medians: seed 11 = 15.251, 23 = 16.131, 47 = 16.304. (The handoff's quoted median 15.948 differs slightly; 15.921 is recomputed from the manifest rows and is the figure to use.)
- Peak RAM (Linux `VmHWM`, reset via `clear_refs` before each sample, single process, model resident): min 1,719,734,272 B, max 1,781,735,424 B. Only five distinct values occur; the max is one sample (02 mà seed 23). Most of this is the resident model, so the figure is a floor for hosting the arm, not a per-sample cost.
- Total: 542.6 s synthesis for 35.44 s of audio; 1,741,368 WAV bytes.
- Observation: synthesis time is 14.5–16.0 s per call regardless of output length (0.80–1.60 s). RTF therefore mostly reflects a near-fixed per-call cost, and the spread in RTF is largely the spread in output duration [S: inferred from the table, not profiled].

| # | Stimulus | Seed | RTF | Synth s | Audio s | Peak RAM bytes | WAV bytes | WAV SHA-256 |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 00 | ma | 11 | 14.405 | 14.98 | 1.04 | 1719734272 | 51038 | `738e1837d94991c74c2059951a9c4570076bffa567ea878786df4bbfcb0d3ad5` |
| 00 | ma | 23 | 17.569 | 14.76 | 0.84 | 1721077760 | 41438 | `3ebd488f596e6b64315b7dfecb5b9efe1129a65962e98f8862668a2d9677c094` |
| 00 | ma | 47 | 16.523 | 15.20 | 0.92 | 1721077760 | 45278 | `d473938007d1c2aec70dc112ec7d8d5c2c7cd34662ae25402ac5cf668355e5ab` |
| 01 | má | 11 | 11.783 | 15.55 | 1.32 | 1721143296 | 64478 | `100dc5e5033493cfef52940abad93cc692c7149282b307074ae44938aabf84bd` |
| 01 | má | 23 | 16.128 | 15.48 | 0.96 | 1721143296 | 47198 | `12f159f74025b7833401cdf89c9ce9085090b00e7d2850673f3a73c0ed6c5801` |
| 01 | má | 47 | 16.434 | 15.12 | 0.92 | 1721143296 | 45278 | `ffbc8a18ace664daa74f4a0fe69c4c4cf6f82186e8cdfd6c565b60207536e56d` |
| 02 | mà | 11 | 14.595 | 15.76 | 1.08 | 1721143296 | 52958 | `8ec963224b2bb114ff865be867e27135ed6c8ad8268023914dba77435b986b31` |
| 02 | mà | 23 | 16.610 | 15.95 | 0.96 | 1781735424 | 47198 | `4598f21ad4c6e9f09df0d97241a4df8c16d9b61ecd6d73b0a2dc52191357146c` |
| 02 | mà | 47 | 16.771 | 15.43 | 0.92 | 1721143296 | 45278 | `57088611f593208521ddfb0611d0966bc2ea22537941e1a713d61f806c438ccd` |
| 03 | mả | 11 | 15.256 | 15.26 | 1.00 | 1721143296 | 49118 | `d433c08ea7a9ec795b411b645a2edbb604325ffe42d533085154f1b784ebfcb1` |
| 03 | mả | 23 | 16.286 | 14.98 | 0.92 | 1721143296 | 45278 | `248b9b62f3b14cd7ad0d3e2d727c0ffdec7a4c373b86be8f6aa81fb7031df709` |
| 03 | mả | 47 | 14.039 | 15.16 | 1.08 | 1721143296 | 52958 | `cf228d5656a30eac5f5218ea3989b48914929e5743a4b71d4116a4bc926dcf98` |
| 04 | mã | 11 | 14.049 | 15.17 | 1.08 | 1721147392 | 52958 | `02dbe9e3c9d3c7c571e6da1c6571b54e4646189a0e2acff968e24106b8f8828f` |
| 04 | mã | 23 | 15.676 | 15.05 | 0.96 | 1721147392 | 47198 | `d2a70b239c8b3c3f002326eef5071d09c4847c7818787aca1da4e2528af4aab2` |
| 04 | mã | 47 | 17.036 | 14.99 | 0.88 | 1721147392 | 43358 | `5f47f92041031a05d912532144e022e2cad9bb4263ec6e842e84c2a94625190b` |
| 05 | mạ | 11 | 14.097 | 15.22 | 1.08 | 1721147392 | 52958 | `44e0b11455a1d2e81791104a9f588dc79e34e01685e4519946798ade0adcdefb` |
| 05 | mạ | 23 | 18.060 | 15.17 | 0.84 | 1721147392 | 41438 | `91e5e2884764e6b42e5dbce7ce3c1be7bc5a76998c932617519a9f3524c6fc2a` |
| 05 | mạ | 47 | 14.085 | 15.21 | 1.08 | 1721147392 | 52958 | `e38d7383fabb0d06c8115d11634fa806debe48062cb4b6c1522429366a72e2e5` |
| 06 | ba | 11 | 17.130 | 15.76 | 0.92 | 1721147392 | 45278 | `00603c8f0164c040a344a3430980a487c1a96e45d97246a057737ea1ddd9dd0d` |
| 06 | ba | 23 | 16.086 | 14.80 | 0.92 | 1721147392 | 45278 | `65cc867fe3bfe4748d4721ac2396d830537c537773ce5c6798acced16dacc0b8` |
| 06 | ba | 47 | 17.167 | 15.11 | 0.88 | 1721147392 | 43358 | `1e27e71021b2c4ff5e5ddc94ba9da8c6ebfaefb102c902fd508092dba0473081` |
| 07 | bá | 11 | 15.652 | 15.03 | 0.96 | 1721147392 | 47198 | `37dda49d095b08cf3e06d244907e04ac1c8d8312885d47a54d44535823a63348` |
| 07 | bá | 23 | 16.135 | 14.84 | 0.92 | 1721147392 | 45278 | `ad988ff50e0b4c689c9b9c3985054b0853358e044c81a2374ffea6fc4e708f6c` |
| 07 | bá | 47 | 15.948 | 14.67 | 0.92 | 1721147392 | 45278 | `404831d4ddbc9457cf9e74b3a1fdfb17f73b47c151f2a34d215b2c15ed40dc88` |
| 08 | bà | 11 | 15.411 | 14.79 | 0.96 | 1721147392 | 47198 | `d51a1361cf66fb95862fec4e34839e6e6e8b332a42d6d65f13818f386422989c` |
| 08 | bà | 23 | 15.791 | 14.53 | 0.92 | 1721147392 | 45278 | `9e427a20336aa395ce85e89282515718555113bd8aaf2b61d145dbc67138572c` |
| 08 | bà | 47 | 16.106 | 14.82 | 0.92 | 1721147392 | 45278 | `e3ac0081b488a9134c67ce95007ddf7b273ff7e684ed265c4681c8aea68e6b87` |
| 09 | bả | 11 | 15.576 | 14.95 | 0.96 | 1721147392 | 47198 | `409765d62c0069abdc6970c1606593ad7ffbbc7b6c0517d15f41737032bf0394` |
| 09 | bả | 23 | 12.083 | 14.98 | 1.24 | 1721147392 | 60638 | `493a3fec81075d7846f39f8a70a604065f733cd27125734f172ed8124746331e` |
| 09 | bả | 47 | 16.173 | 14.88 | 0.92 | 1721147392 | 45278 | `ba8d5da8e94bd142aaeea67da9759add22ba015316a53ac975c2fee599b47ef7` |
| 10 | bã | 11 | 15.466 | 14.85 | 0.96 | 1721147392 | 47198 | `9d37aa983aa4c094fdd4bab6111b12863fb7f550ba45dd08b4ffbc2fd6219786` |
| 10 | bã | 23 | 18.266 | 14.61 | 0.80 | 1721147392 | 39518 | `7a19bbc690d66b1d25eea7eef5479acb6be91ca3d116a5ecd75dcd3a48cb7ea3` |
| 10 | bã | 47 | 16.992 | 14.95 | 0.88 | 1721147392 | 43358 | `c5b335e3bfa97c13e7a8d2d912045698077b3af2b2e95e31f339920d74d9ec14` |
| 11 | bạ | 11 | 15.245 | 14.64 | 0.96 | 1721147392 | 47198 | `e08f99711f31d296d61da22415a391d6bec8d50ebaec5e8c1cb90e4e47aba894` |
| 11 | bạ | 23 | 9.542 | 15.27 | 1.60 | 1721147392 | 77918 | `e4e565f76b683a8db324d04ea83d911fcb6d61b48b42f313a28b2e61998f5eb0` |
| 11 | bạ | 47 | 15.893 | 14.62 | 0.92 | 1721147392 | 45278 | `59c2f1a4dcf67d83b716be6eed368850af8542b1a585984a7b820364c796a34e` |

## Egress and read-back

- Raw archive (36 WAVs + manifest): `s3://blades68-3d/vietnamese-tone-tts/loudkit-b3-7420094.tar.gz`, SHA-256 `9da9f5250dbb2718f672277f7760f815e0d16780128fb67b64e30b7d071911f1`.
- Clips archive: `s3://blades68-3d/vietnamese-tone-tts/loudkit-clips-b3-7420094.tar.gz`.
- Read-back: the pipeline's `verify-readback` task checked the archive SHA-256 and all 36 WAV SHA-256 values against the manifest, and the run agent re-downloaded the archive and re-verified locally [D: handoff t_3dc929a1]. In this card I did **not** repeat the S3 download; I checked the committed files only (below).
- Committed: `loudkit-raw-manifest.json` (manifest only; no raw WAVs in git) and `loudkit-report-manifest.json` (12 clips, seed 11 only, 604,776 B, shared total 1,950,536 B at build time; 2,223,448 B in git now with other arms, under the 25 MB budget). The 12 clip SHA-256 values in `loudkit-report-manifest.json` equal the on-disk `report-clips/loudkit/*.wav` hashes (checked in this card, all 12; total 604,776 B) and the seed-11 rows in the table above.
- Clips: `report-clips/loudkit/00-11.wav` … `11-11.wav`.

| Stimulus | Clip |
|---|---|
| ma | <audio controls src="report-clips/loudkit/00-11.wav"></audio> |
| má | <audio controls src="report-clips/loudkit/01-11.wav"></audio> |
| mà | <audio controls src="report-clips/loudkit/02-11.wav"></audio> |
| mả | <audio controls src="report-clips/loudkit/03-11.wav"></audio> |
| mã | <audio controls src="report-clips/loudkit/04-11.wav"></audio> |
| mạ | <audio controls src="report-clips/loudkit/05-11.wav"></audio> |
| ba | <audio controls src="report-clips/loudkit/06-11.wav"></audio> |
| bá | <audio controls src="report-clips/loudkit/07-11.wav"></audio> |
| bà | <audio controls src="report-clips/loudkit/08-11.wav"></audio> |
| bả | <audio controls src="report-clips/loudkit/09-11.wav"></audio> |
| bã | <audio controls src="report-clips/loudkit/10-11.wav"></audio> |
| bạ | <audio controls src="report-clips/loudkit/11-11.wav"></audio> |

- Spectrograms / Immich: **none produced for this arm**, so there are no Immich links. No audio was sent to Immich.

## Vietnamese text handling

loudr-1 covers `en es de pt fr it pl nl sv da`; there is no Vietnamese language id [D: HF model card, manifest `covered_languages`]. Decision (pre-registered in `loudkit_runner.py`, recorded in manifest `language_decision`):

- Text is fed as raw Unicode **NFC** Vietnamese orthography with tone diacritics intact; nothing is transliterated, stripped or respelled, since that would remove the property under test.
- The only free knob is the `language` id, which selects loudkit's text funnel. One fallback id, `pt`, is applied uniformly to all 36 samples; it was not tuned per stimulus. Stated rationale in the runner: Portuguese shares the most Vietnamese-looking vowel+diacritic forms (a, á, à, ã) in a Latin-script reading [S: a convention, not a claim that Portuguese rules model Vietnamese tones; ả and ạ have no counterpart in any covered language].
- Any tone-like variation in the output is therefore incidental. The runner raised no OOV or tokenizer failure on any stimulus.

## What failed and how it was handled

- **Build #1 (7418578) failed.** The job invoked `loudkit_runner` without a subcommand (the runner contract is `run` / `egress` / `clips`) and no runtime was installed in the task; the model-only preflight had passed but the combined runtime + scoring gate was not implemented in the job. Fix (`964c3e0`): wired the combined gate (`loudkit_budget.py gate`) and `run` into the job, with hash-pinned CPU wheels.
- **Pipeline left with unresolved credential placeholders**, so build #1 sat pending until the pipeline was redeployed with the local vars. During that work `fly set-pipeline --check-creds` printed the S3 secret into tool output. Gavin's decision on the card: rotation dropped (MinIO listens only on the local Docker bridge); continue with existing credentials; do not rerun that command unredacted. No secret appears in this report.
- **Build #2 (7419598) failed at `put loudkit-archive`.** The runner itself completed, but the S3 resource regexp expected `b<N>` while the build stamp is `b<name>-<id>`. Fix (`309846c`): regexp changed to `loudkit-(b[0-9]+-[0-9]+)\.tar\.gz` (and the same for the clips key). Build #2 outputs are superseded and not used.
- **Build #3 (7420094)** succeeded; no sample failed.
- Hotspot noted on the parent card: `concourse/vietnamese-tone-tts-pipeline.yml` is shared and redeployed by every arm.

## Honest limits

- **Negative comparison only.** loudr-1 does not cover Vietnamese. This arm shows what a model without Vietnamese support does and costs on tonal input; it is not a candidate result.
- **No tone scoring here.** No classifier, ASR round-trip or listening judgment was made. Scoring is in a separate card. Output duration differences across tones (0.80–1.60 s) are not evidence of tone rendering.
- **CPU only**, 8 torch threads, no GPU. RTF is about 10–18× real time for these short syllables, i.e. slow; it excludes load (4.1 s) and download (45.75 s).
- **Small sample.** 12 single-syllable stimuli × 3 seeds; not connected speech. Seeds are deterministic per build/device and are not assumed to be independent samples (manifest `seed_policy`).
- **Peak RAM** is a per-sample `VmHWM` reading dominated by the resident model, so it hardly varies; the one 1.78 GB reading is a single sample and unexplained [S: allocator or activation variation, not investigated].
- The `pt` fallback is a convention. A different fallback id (for example `es` or `fr`) could change output and was not run.
- Output sample rate is 24 kHz; the MMS arm writes 16 kHz, so cross-arm duration comparisons need that caveat.
- The runtime and scoring rows of the gate come from the build log and handoff, not re-derived here. S3 read-back was not repeated in this card.
