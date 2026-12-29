# Kokoro-82M (hexgrad/Kokoro-82M) — CPU smoke test

**Status: complete — null for direct Vietnamese tone input.** Concourse build `vietnamese-tone-tts/kokoro/2` ([build link](https://tower-1.tail4e3622.ts.net:8443/teams/main/pipelines/vietnamese-tone-tts/jobs/kokoro/builds/2), build id 7419609) succeeded on 2026-12-29 (13:41:46–13:49:31 PST). The last workflow-repo commit before the build started was `fb4b4a2f2dc5b66ffcdd18228d2167738f7ea254` (committed 13:40:58 PST); the outputs were published on top of it in `c024da73a4339f0b23abb9617aa040d0f22b5a22`. This is a smoke test, not a tone-accuracy result.

**Plain null statement.** Kokoro-82M's vocabulary drops every IPA tone letter (U+02E5–U+02E9) and four of the five tested Vietnamese combining marks; only combining tilde survives (ID 17), which is not evidence of Vietnamese tone realization. Numbered pinyin is also not interpreted as pinyin by misaki's Mandarin G2P. There is therefore no front-end path in Kokoro-82M that accepts the Vietnamese tone marks directly. The 36 stimulus samples were generated from a **pre-registered pitch-arrow proxy** driven through a Mandarin voice (`zf_xiaobei`) — a documented hypothesis, not Vietnamese pronunciation. No tone claim is made.

## What ran

- Arm: `Kokoro-82M` (`hexgrad/Kokoro-82M`), CPU only (no gpu-lock, no GPU tags), voice `zf_xiaobei`, 24 kHz mono 16-bit WAV.
- Model revision: `f3ff3571791e39611d31c381e3a41a3af07b4987`.
- Model file SHA-256 (from `kokoro-raw-manifest.json` `model_sha256`, verified by the runner):

| File | SHA-256 |
|---|---|
| `config.json` | `5abb01e2403b072bf03d04fde160443e209d7a0dad49a423be15196b9b43c17f` |
| `kokoro-v1_0.pth` | `496dba118d1a58f5f3db2efc88dbdc216e0483fc89fe6e47ee1f2c53f18ad1e4` |
| `voices/zf_xiaobei.pt` | `9b76be63dab4f4f96962030acc0126a9aee9728608fbbe115e2b58a2bd504df6` |

- Licences: model Apache-2.0; `kokoro` code Apache-2.0; `misaki` code Apache-2.0 (sources recorded in `kokoro-size-preflight.json` and `kokoro-full-size-preflight.json`). The voice `zf_xiaobei` is a Mandarin Chinese voice from the same Apache-2.0 repository; it is not a Vietnamese voice.
- Dependencies: 97 locked Python distributions installed with `--require-hashes --no-deps` from `kokoro-requirements.lock` (lock SHA-256 `72b0d61c6bf403ce5780eb37ec1fa68ee9013e085171a10260ef91903b482ecc`); every pinned URL, version and SHA-256 is in `kokoro-raw-manifest.json` (`pinned_files`).
- Runtime environment (manifest `environment`): Linux 6.17.0-42-generic x86_64 glibc 2.36, Python 3.12.16 (GCC 12.2.0), pipeline `vietnamese-tone-tts`, build `b2-7419609`.
- Protocol prompt hash: `sha256:b7328c66203b680e2ab7e820558667893603bcc76d437958e8712840bc1def57` (matches the committed protocol). The job's preflight runs `verify_protocol.py` and checks the runner, lockfile, pins and phoneme-map files before the size gate; no unit tests are wired into the `kokoro` job.
- Scoring: `"Not performed; scoring dependencies are not downloaded by this runner."` (manifest `scoring`).

### Input modes actually fed

- All 36 stimulus samples used `mode: ipa`: `KPipeline.generate_from_tokens` with the exact phoneme string from the pre-registered `kokoro-phoneme-map.json` (committed before the run; rationale in `KOKORO-PHONEME-MAP.md`). The default text path (`KPipeline(lang_code='z')`) was not used for any stimulus.
- One additional IPA probe sample (`ŋɔːj˨˩`, seed 11, result 37) was fed through the same `ipa` path; the manifest records the lookup mapping (`ŋ` 112, `ɔ` 76, `ː` 158, `j` 52), resulting IDs `[112, 76, 158, 52]`, and unsupported symbols `˨`, `˩`. An accepted call is not evidence of faithful tone realization.
- The pre-registered map (manifest `phoneme_map`): `ma`→`ma→`, `má`→`ma↗`, `mà`→`ma↘`, `mả`→`ma↓↗`, `mã`→`ma↗↓`, `mạ`→`ma↓`, `ba`→`ba→`, `bá`→`ba↗`, `bà`→`ba↘`, `bả`→`ba↓↗`, `bã`→`ba↗↓`, `bạ`→`ba↓`. Every character used was observed kept by the probe vocabulary (`m` 55, `a` 43, `b` 44, `→` 171, `↗` 172, `↘` 173, `↓` 169).

### Stimuli and seeds

- The 12 protocol stimuli (`ma`, `má`, `mà`, `mả`, `mã`, `mạ`, `ba`, `bá`, `bà`, `bả`, `bã`, `bạ`) × seeds 11, 23, 47 = 36 samples, plus the IPA probe = 37 samples. All 37 have `status: ok`.
- Seed policy (manifest): `torch.manual_seed per sample; seed effect not assumed`. The three seeds produced three distinct WAV SHA-256 values for every stimulus.

## Size preflight

Two committed gate records, both **PASS**:

- Model-only gate (`kokoro-size-preflight.json`, timestamp 2026-12-29T20:28:05Z, discovery build 7418249): three named model files, **327,738,012 bytes**, limit exclusive 3,000,000,000; all HEADs 200 with Content-Length. Scope: model files and one selected Mandarin voice; scoring models and Python distributions excluded.
- Full gate (`kokoro-full-size-preflight.json`, timestamp 2026-12-29T21:16:59Z, lockfile `kokoro-requirements.lock`, lock SHA-256 `72b0d61c…`): **660,212,435 bytes across 100 files**, below the exclusive 3,000,000,000-byte limit; all HEADs succeeded. Scope: model files and one selected Mandarin voice plus every locked Python dependency distribution file for CPython 3.12 Linux x86_64; scoring models excluded here (counted in the scoring card). No DROPPED verdict: the arm passed the gate and ran.
- The run's own preflight (`kokoro-raw-manifest.json` `preflight`) re-recorded the same totals: 100 files, 660,212,435 bytes (model 327,738,012 / 3 files; dependencies 332,474,423 / 97 files), 8.454 s.

| Category | Files | Bytes |
|---|---:|---:|
| Model (`hexgrad/Kokoro-82M` revision `f3ff3571…`) | 3 | 327,738,012 |
| Locked Python dependencies (`kokoro-requirements.lock`) | 97 | 332,474,423 |
| **Total** | **100** | **660,212,435** |

Every row below is one `files` entry in `kokoro-full-size-preflight.json` (HEAD 200 with that Content-Length):

| # | Category | File | Content-Length (bytes) |
|---:|---|---|---:|
| 1 | model | `config.json` | 2351 |
| 2 | model | `kokoro-v1_0.pth` | 327212226 |
| 3 | model | `voices/zf_xiaobei.pt` | 523435 |
| 4 | dependency | `addict` | 3832 |
| 5 | dependency | `annotated-doc` | 5286 |
| 6 | dependency | `annotated-types` | 13501 |
| 7 | dependency | `anyio` | 134521 |
| 8 | dependency | `attrs` | 67548 |
| 9 | dependency | `babel` | 10983582 |
| 10 | dependency | `blis` | 14301329 |
| 11 | dependency | `catalogue` | 17325 |
| 12 | dependency | `certifi` | 127913 |
| 13 | dependency | `charset-normalizer` | 257134 |
| 14 | dependency | `click` | 126163 |
| 15 | dependency | `cloudpathlib` | 66408 |
| 16 | dependency | `cloudpickle` | 22399 |
| 17 | dependency | `cn2an` | 227468 |
| 18 | dependency | `confection` | 35961 |
| 19 | dependency | `csvw` | 69771 |
| 20 | dependency | `curated-tokenizers` | 6309412 |
| 21 | dependency | `curated-transformers` | 25972 |
| 22 | dependency | `cymem` | 274525 |
| 23 | dependency | `dlinfo` | 3654 |
| 24 | dependency | `docopt` | 25901 |
| 25 | dependency | `espeakng-loader` | 10078484 |
| 26 | dependency | `filelock` | 250968 |
| 27 | dependency | `fsspec` | 221738 |
| 28 | dependency | `h11` | 37515 |
| 29 | dependency | `hf-xet` | 4416444 |
| 30 | dependency | `httpcore2` | 88157 |
| 31 | dependency | `httpx2` | 100778 |
| 32 | dependency | `huggingface-hub` | 874943 |
| 33 | dependency | `idna` | 70668 |
| 34 | dependency | `isodate` | 22320 |
| 35 | dependency | `jieba` | 19214172 |
| 36 | dependency | `jinja2` | 134899 |
| 37 | dependency | `joblib` | 306115 |
| 38 | dependency | `jsonschema` | 90630 |
| 39 | dependency | `jsonschema-specifications` | 18437 |
| 40 | dependency | `kernels` | 2672287 |
| 41 | dependency | `kokoro` | 32592 |
| 42 | dependency | `language-tags` | 216680 |
| 43 | dependency | `loguru` | 69409 |
| 44 | dependency | `markdown-it-py` | 100181 |
| 45 | dependency | `markupsafe` | 22985 |
| 46 | dependency | `mdurl` | 9979 |
| 47 | dependency | `misaki` | 3617774 |
| 48 | dependency | `mpmath` | 536198 |
| 49 | dependency | `murmurhash` | 132928 |
| 50 | dependency | `networkx` | 2142205 |
| 51 | dependency | `num2words` | 163525 |
| 52 | dependency | `numpy` | 16399483 |
| 53 | dependency | `ordered-set` | 7634 |
| 54 | dependency | `packaging` | 140049 |
| 55 | dependency | `phonemizer-fork` | 82700 |
| 56 | dependency | `preshed` | 982620 |
| 57 | dependency | `proces` | 137718 |
| 58 | dependency | `pydantic` | 494865 |
| 59 | dependency | `pydantic-core` | 2264846 |
| 60 | dependency | `pygments` | 1256096 |
| 61 | dependency | `pyparsing` | 124815 |
| 62 | dependency | `pypinyin` | 855311 |
| 63 | dependency | `pypinyin-dict` | 9506709 |
| 64 | dependency | `python-dateutil` | 92853 |
| 65 | dependency | `pyyaml` | 848765 |
| 66 | dependency | `rdflib` | 615416 |
| 67 | dependency | `referencing` | 26766 |
| 68 | dependency | `regex` | 977969 |
| 69 | dependency | `requests` | 73075 |
| 70 | dependency | `rfc3986` | 31976 |
| 71 | dependency | `rich` | 310654 |
| 72 | dependency | `rpds-py` | 370768 |
| 73 | dependency | `safetensors` | 516040 |
| 74 | dependency | `segments` | 16321 |
| 75 | dependency | `setuptools` | 876263 |
| 76 | dependency | `shellingham` | 9755 |
| 77 | dependency | `smart-open` | 78217 |
| 78 | dependency | `spacy` | 7432914 |
| 79 | dependency | `spacy-curated-transformers` | 237943 |
| 80 | dependency | `spacy-legacy` | 29971 |
| 81 | dependency | `spacy-loggers` | 22343 |
| 82 | dependency | `srsly` | 1253184 |
| 83 | dependency | `sympy` | 6189177 |
| 84 | dependency | `termcolor` | 11620 |
| 85 | dependency | `thinc` | 4287107 |
| 86 | dependency | `tokenizers` | 3396193 |
| 87 | dependency | `tomlkit` | 55467 |
| 88 | dependency | `torch` | 178578006 |
| 89 | dependency | `tqdm` | 80326 |
| 90 | dependency | `transformers` | 14024846 |
| 91 | dependency | `truststore` | 19017 |
| 92 | dependency | `typer` | 124762 |
| 93 | dependency | `typing-extensions` | 45571 |
| 94 | dependency | `typing-inspection` | 14874 |
| 95 | dependency | `tzdata` | 348210 |
| 96 | dependency | `uritemplate` | 11488 |
| 97 | dependency | `urllib3` | 137362 |
| 98 | dependency | `wasabi` | 27880 |
| 99 | dependency | `weasel` | 55248 |
| 100 | dependency | `wrapt` | 250614 |

## Performance

Summary (36 stimulus samples): median RTF **0.991421** (mean of the two middle values 0.987873 and 0.994969), mean 1.008209, min 0.889431, max 1.371171. Per-sample process-tree peak RSS 1,277,698,048–1,282,887,680 bytes (maximum 1,282,887,680). RTF is monotonic wall time consuming the pipeline generator divided by output audio duration; model and voice loading are excluded (setup 1.332985–2.224196 s per sample, reported separately). Peak RSS is 10 ms Linux process-tree RSS sampling plus worker `ru_maxrss`; it includes loading and short-lived children may be missed. The per-sample table below is transcribed from `kokoro-raw-manifest.json` (`results` 0–35); every WAV was 24 kHz (`samples` 33,600–46,800, i.e. 1.40–1.95 s).

| Stimulus | Seed | Phoneme fed | RTF | Synthesis s | Samples | Peak RSS bytes |
|---|---:|---|---:|---:|---:|---:|
| ma | 11 | `ma→` | 1.094232 | 1.723416 | 37800 | 1282887680 |
| ma | 23 | `ma→` | 1.371171 | 2.159595 | 37800 | 1282371584 |
| ma | 47 | `ma→` | 0.982411 | 1.547297 | 37800 | 1282412544 |
| má | 11 | `ma↗` | 1.135256 | 1.901554 | 40200 | 1277698048 |
| má | 23 | `ma↗` | 0.963696 | 1.614191 | 40200 | 1281970176 |
| má | 47 | `ma↗` | 1.019408 | 1.707508 | 40200 | 1282437120 |
| mà | 11 | `ma↘` | 1.127598 | 1.578637 | 33600 | 1282605056 |
| mà | 23 | `ma↘` | 0.968015 | 1.355221 | 33600 | 1281974272 |
| mà | 47 | `ma↘` | 0.987873 | 1.383022 | 33600 | 1282465792 |
| mả | 11 | `ma↓↗` | 0.995676 | 1.941569 | 46800 | 1282465792 |
| mả | 23 | `ma↓↗` | 0.889431 | 1.734390 | 46800 | 1281982464 |
| mả | 47 | `ma↓↗` | 1.031605 | 2.011629 | 46800 | 1282199552 |
| mã | 11 | `ma↗↓` | 0.932499 | 1.701810 | 43800 | 1282101248 |
| mã | 23 | `ma↗↓` | 0.927442 | 1.692582 | 43800 | 1282383872 |
| mã | 47 | `ma↗↓` | 1.000338 | 1.825616 | 43800 | 1281904640 |
| mạ | 11 | `ma↓` | 1.021917 | 1.737260 | 40800 | 1282392064 |
| mạ | 23 | `ma↓` | 0.912760 | 1.551693 | 40800 | 1282199552 |
| mạ | 47 | `ma↓` | 0.926673 | 1.575344 | 40800 | 1282539520 |
| ba | 11 | `ba→` | 1.287140 | 1.962889 | 36600 | 1282215936 |
| ba | 23 | `ba→` | 0.921622 | 1.405474 | 36600 | 1282277376 |
| ba | 47 | `ba→` | 1.029156 | 1.569463 | 36600 | 1282457600 |
| bá | 11 | `ba↗` | 0.948244 | 1.493485 | 37800 | 1281933312 |
| bá | 23 | `ba↗` | 0.950651 | 1.497275 | 37800 | 1281990656 |
| bá | 47 | `ba↗` | 0.928181 | 1.461885 | 37800 | 1282662400 |
| bà | 11 | `ba↘` | 0.994969 | 1.542202 | 37200 | 1282215936 |
| bà | 23 | `ba↘` | 1.041570 | 1.614434 | 37200 | 1281835008 |
| bà | 47 | `ba↘` | 0.946303 | 1.466769 | 37200 | 1282347008 |
| bả | 11 | `ba↓↗` | 1.098821 | 1.867996 | 40800 | 1282531328 |
| bả | 23 | `ba↓↗` | 0.894007 | 1.519811 | 40800 | 1282387968 |
| bả | 47 | `ba↓↗` | 0.933987 | 1.587777 | 40800 | 1281822720 |
| bã | 11 | `ba↗↓` | 0.942328 | 1.649073 | 42000 | 1282035712 |
| bã | 23 | `ba↗↓` | 0.926750 | 1.621812 | 42000 | 1281892352 |
| bã | 47 | `ba↗↓` | 1.067716 | 1.868503 | 42000 | 1282310144 |
| bạ | 11 | `ba↓` | 1.046946 | 1.465725 | 33600 | 1281855488 |
| bạ | 23 | `ba↓` | 0.998149 | 1.397409 | 33600 | 1281826816 |
| bạ | 47 | `ba↓` | 1.050966 | 1.471352 | 33600 | 1282498560 |

IPA probe (result 37, `ŋɔːj˨˩`, seed 11): RTF 1.209413, synthesis 2.237413 s, setup 1.789306 s, 44,400 samples (1.85 s), peak RSS 1,281,662,976 bytes, WAV SHA-256 `e41203e35d529a33b16b56a3eea7c07395da06d211ad510dd7551e90ed1e22f5`, status ok.

## Front-end probe and what failed

The committed probe (`kokoro-frontend-probe.md` / `kokoro-frontend-probe.json`, frontend build 7418256, `kokoro==0.9.4`, `misaki==0.9.4`, vocabulary from revision `f3ff3571…`; no model synthesis in that build) tested direct tone symbols against the Kokoro vocabulary:

| Character | Code point | Result | Token ID |
|---|---|---|---|
| ˥ ˦ ˧ ˨ ˩ (IPA tone letters) | U+02E5–U+02E9 | dropped | none |
| ◌̀ combining grave | U+0300 | dropped | none |
| ◌́ combining acute | U+0301 | dropped | none |
| ◌̉ combining hook above | U+0309 | dropped | none |
| ◌̃ combining tilde | U+0303 | kept | 17 |
| ◌̣ combining dot below | U+0323 | dropped | none |
| ŋ ɔ ː j | U+014B U+0254 U+02D0 U+006A | kept | 112, 76, 158, 52 |

Kept by the vocabulary: `m` (55), `a` (43), `b` (44) and `ŋ ɔ ː j` (112, 76, 158, 52); dropped: digits `1`–`5` (U+0031–U+0035). Concrete examples from the probe: `ŋɔːj˨˩` → lookup `[112,76,158,52,null,null]` → `[112,76,158,52]`; `ma˥`, `ma˨˩` and `ma˧˥` all reduce to `[55,43]`. Model `KModel.forward` filters out `None` IDs and surrounds the rest with boundary zeros; no unknown-token replacement occurs. Mandarin G2P treats numbered pinyin as text to pronounce (`ma1` → `mai→` → `[55,43,51,171]`; `ma2` → `maɚ↘` → `[55,43,85,173]`; `ba1` → `bai→`; `ba2` → `baɚ↘`), and Chinese characters produce pitch arrows (`妈`→`ma→`, `麻`→`ma↗`, `马`→`ma↓`, `骂`→`ma↘`). A short Mandarin-voice acceptance probe (build 7418296, preflight build 7418252, voice `zf_xiaobei`) confirmed only that calls return audio for retained IDs; it is not a tone result.

Failures and non-fatal errors:

- Probe/frontend limitation is the arm's key null result: the tested tone letters and four of five combining marks are dropped, and numbered pinyin is not read as pinyin (details above).
- Two other triggers of the `kokoro` job were aborted (builds 1 and 3, ids 7419491 and 7419633; recorded as `aborted` with no duration by `fly -t lab builds -j vietnamese-tone-tts/kokoro`). Build 2 (7419609) is the published run.
- No synthesis failures: 37/37 results `status: ok`; no errors in the manifest.

## Egress and read-back

- Raw archive: `s3://blades68-3d/vietnamese-tone-tts/kokoro-b2-7419609.tar.gz`, 1,707,054 bytes, SHA-256 `1f37a4d55e4cd929cc760daff86a6844d04d4cee5773641ba76a776c0b491bf7`.
- Clips archive: `s3://blades68-3d/vietnamese-tone-tts/kokoro-clips-b2-7419609.tar.gz`, 271,221 bytes, SHA-256 `a5ff7cd1d4a424202abb4aa9679e3b6342a6a8e4d3d567c4a2849ef0673d0f84`.
- The pipeline's `verify-kokoro-readback` task checked the downloaded archive SHA-256 against the pre-upload digest, asserted the pinned revision, `status: complete` and 37 results, and verified all 37 WAV SHA-256 values and all 12 spectrogram SHA-256 values against the manifest. An independent re-download via `mc` matched both archive SHA-256 values; unpacking the raw archive re-verified all 37 WAV and 12 PNG hashes against the manifest, and the clips archive re-verified all 12 clip hashes.
- Manifests: `kokoro-raw-manifest.json` (pins, environment, phoneme map, per-sample RTF/RAM/sha256, spectrograms, preflight), `kokoro-report-manifest.json` (clip list, hashes, sizes, shared budget).
- Report clips: seed 11, 12 files committed under `experiments/vietnamese-tone-tts/report-clips/kokoro/` (`00-11.wav` … `11-11.wav`), 942,528 bytes added; across arms with the other committed report clips the total is 1,345,760 bytes, under the 25,000,000-byte budget. Each committed file's SHA-256 and size match `kokoro-report-manifest.json` and both S3 archives.
- Spectrograms: 12 PNGs for seed 11 committed under `experiments/vietnamese-tone-tts/kokoro-spectrograms/` (`00-11.png` … `11-11.png`), rendered from the WAVs with numpy STFT + stdlib PNG encoder (no matplotlib). They are visualization only and carry no tone claim.
- No audio was uploaded to Immich and Immich was not used.

## Seed 11 clips and spectrograms

| # | Stimulus | Phoneme fed | Seed 11 clip | Bytes | Spectrogram |
|---:|---|---|---|---:|---|
| 0 | ma | `ma→` | `report-clips/kokoro/00-11.wav` | 75644 | [`kokoro-spectrograms/00-11.png`](kokoro-spectrograms/00-11.png) |
| 1 | má | `ma↗` | `report-clips/kokoro/01-11.wav` | 80444 | [`kokoro-spectrograms/01-11.png`](kokoro-spectrograms/01-11.png) |
| 2 | mà | `ma↘` | `report-clips/kokoro/02-11.wav` | 67244 | [`kokoro-spectrograms/02-11.png`](kokoro-spectrograms/02-11.png) |
| 3 | mả | `ma↓↗` | `report-clips/kokoro/03-11.wav` | 93644 | [`kokoro-spectrograms/03-11.png`](kokoro-spectrograms/03-11.png) |
| 4 | mã | `ma↗↓` | `report-clips/kokoro/04-11.wav` | 87644 | [`kokoro-spectrograms/04-11.png`](kokoro-spectrograms/04-11.png) |
| 5 | mạ | `ma↓` | `report-clips/kokoro/05-11.wav` | 81644 | [`kokoro-spectrograms/05-11.png`](kokoro-spectrograms/05-11.png) |
| 6 | ba | `ba→` | `report-clips/kokoro/06-11.wav` | 73244 | [`kokoro-spectrograms/06-11.png`](kokoro-spectrograms/06-11.png) |
| 7 | bá | `ba↗` | `report-clips/kokoro/07-11.wav` | 75644 | [`kokoro-spectrograms/07-11.png`](kokoro-spectrograms/07-11.png) |
| 8 | bà | `ba↘` | `report-clips/kokoro/08-11.wav` | 74444 | [`kokoro-spectrograms/08-11.png`](kokoro-spectrograms/08-11.png) |
| 9 | bả | `ba↓↗` | `report-clips/kokoro/09-11.wav` | 81644 | [`kokoro-spectrograms/09-11.png`](kokoro-spectrograms/09-11.png) |
| 10 | bã | `ba↗↓` | `report-clips/kokoro/10-11.wav` | 84044 | [`kokoro-spectrograms/10-11.png`](kokoro-spectrograms/10-11.png) |
| 11 | bạ | `ba↓` | `report-clips/kokoro/11-11.wav` | 67244 | [`kokoro-spectrograms/11-11.png`](kokoro-spectrograms/11-11.png) |

**ma** — `ma→`  
<audio controls src="report-clips/kokoro/00-11.wav"></audio>

**má** — `ma↗`  
<audio controls src="report-clips/kokoro/01-11.wav"></audio>

**mà** — `ma↘`  
<audio controls src="report-clips/kokoro/02-11.wav"></audio>

**mả** — `ma↓↗`  
<audio controls src="report-clips/kokoro/03-11.wav"></audio>

**mã** — `ma↗↓`  
<audio controls src="report-clips/kokoro/04-11.wav"></audio>

**mạ** — `ma↓`  
<audio controls src="report-clips/kokoro/05-11.wav"></audio>

**ba** — `ba→`  
<audio controls src="report-clips/kokoro/06-11.wav"></audio>

**bá** — `ba↗`  
<audio controls src="report-clips/kokoro/07-11.wav"></audio>

**bà** — `ba↘`  
<audio controls src="report-clips/kokoro/08-11.wav"></audio>

**bả** — `ba↓↗`  
<audio controls src="report-clips/kokoro/09-11.wav"></audio>

**bã** — `ba↗↓`  
<audio controls src="report-clips/kokoro/10-11.wav"></audio>

**bạ** — `ba↓`  
<audio controls src="report-clips/kokoro/11-11.wav"></audio>

## Honest limits

- **Null result for direct Vietnamese tone input.** Kokoro-82M's vocabulary has no IDs for the IPA tone letters or for the grave/acute/hook/dot-below combining marks, and its Mandarin G2P does not read numbered pinyin. The 36 samples are a Mandarin-voice pitch-arrow proxy from a pre-registered hypothesis, not Vietnamese pronunciation. Do not describe these clips as Vietnamese speech.
- **No tone scoring in this card.** No ASR round-trip, tone classifier, listening judgment or tone-accuracy claim was made; the manifest `scoring` field says scoring was not performed and scoring dependencies were not downloaded. Scoring is done in the separate scoring card.
- **One seed per stimulus in the report clips.** The committed clips are seed 11 only; seeds 11, 23, 47 are all present in the S3 raw archive (36 samples) with three distinct WAV hashes per stimulus, and the seed effect is not assumed.
- **CPU only.** No GPU was used; RTF near 1.0 reflects CPU inference of a model whose per-sample process also loads weights (~1.28 GB peak RSS). RTF excludes model/voice loading (setup reported separately, 1.33–2.22 s per sample). Peak RSS is 10 ms sampled process-tree RSS plus `ru_maxrss`; short peaks may be missed.
- **Not comparable to the Kanti arm.** Kanti ran a text-input path with an English-only engine (negative comparison), while Kokoro ran `mode: ipa` on pre-registered pitch-arrow strings through a Mandarin voice; the input paths, voice language and front-end failure modes differ. Measured alone: Kokoro median RTF 0.991421 vs Kanti 0.0610 (about 16× slower), peak RSS ~1.28 GB vs 29,855,744 bytes, and Kokoro's output is much longer per syllable (e.g. `ma` 1.575 s / 37,800 samples vs Kanti `ma` 0.528 s / 12,672 samples, both 24 kHz). Kanti's IPA probe rejected the full `ŋɔːj˨˩` input because tone letters lacked mappings, while Kokoro accepted `[112,76,158,52]` after dropping the two tone bars; neither is evidence of tone realization.
- **Voice style-slice confound.** Kokoro selects its voice style slice by phoneme-string length, so the two-arrow tones (`mả`/`bả` `↓↗`, `mã`/`bã` `↗↓`) get a different style slice than the four single-arrow tones. This is inherited from Kokoro's design and is reported, not corrected.
- **Proxy map is not validated.** Four Mandarin contour tokens cannot directly encode six Vietnamese tones; two tones were represented by two arrows. This is a documented hypothesis only, and no claim is made that the six tokens are audibly distinct or correct.
- **No Unicode normalization was applied** to the stimuli in the probe; the probe table is the direct vocabulary lookup result. The combining tilde being kept (ID 17) is not evidence of Vietnamese tone realization.
- **Preflight scope.** The 3 GB gate counts model files and locked Python dependency distributions; scoring models are counted in the scoring card, not this arm's gate. The gate is a pre-run HEAD size check, not a network-byte meter.
