# SanoTTS vi-nano (ampixa/sanoTTS) — CPU smoke test

**Status: complete.** Concourse build `vietnamese-tone-tts/sano/4` ([build link](https://tower-1.tail4e3622.ts.net:8443/teams/main/pipelines/vietnamese-tone-tts/jobs/sano/builds/4), build id 7419463) completed on cpu-worker-2 on 2026-12-29 at workflow-repo commit `c2585dca8578047aa64bef2e6ca54ab904a63505`. This is a smoke test, not a tone-accuracy result.

## What ran

- Arm: `SanoTTS vi-nano (ampixa/sanoTTS)`, CPU only (no gpu-lock, no GPU tags).
- Stimuli: the same 12 stimuli as Kanti (`ma`, `má`, `mà`, `mả`, `mã`, `mạ`, `ba`, `bá`, `bà`, `bả`, `bã`, `bạ`), seeds 11, 23 and 47 — 36 samples. Every seed was supported and rendered; each sample is `PiperFront.sentences(text)` followed by `Synthesizer.synthesize_ids(ids, seed=seed)`.
- 24 kHz 16-bit mono WAVs.
- Pinned code: [Ampixa/sanoTTS](https://github.com/Ampixa/sanoTTS) commit `fda16d2e12deff2bafa9214db26bcff4329b3d5a`. Project licence GPL-3.0-or-later; core Python runtime MIT; Piper espeak-ng front end GPL-3.0-or-later.
- Pinned voice: `ampixa/sanoTTS` `vi-vais1000-nano` at Hugging Face revision `7b73aa7ac2ee72b5a135697591edea924559286b`, five files with SHA-256 pinned and verified by the runner (pins file SHA-256 `c0833f6ae51063d895b6e7cbf6bff4b8ee000b34f436b3c7dd7d80efe4a1a7b5`). Pins and sha256: `arms/sano-vi-nano.pins.yml`, recorded in `sano-raw-manifest.json`.
- Runtime: 47 hash-pinned files (URL + sha256 in the gate requirements) installed by the pipeline; the runner does not independently verify the installed runtime revision.
- Environment: Linux 6.17.0-42-generic x86_64, Python 3.12.16, `CUDA_VISIBLE_DEVICES` set empty in the task (and forced empty by the runner), worker `cpu-worker-2`.
- The build ran the protocol hash verifier and 15 non-synthesizing tests (`test_sano*.py`, all OK) before the gate and synthesis.
- No tone scoring, no Whisper ASR and no IPA-path probe were run here.

## Voice lineage and licence

- Repository licence GPL-3.0-or-later; core Python runtime MIT; front end Piper espeak-ng (GPL-3.0-or-later).
- Voice package `vi-vais1000-nano`; the voice card states no explicit weights licence and directs commercial inquiries to Ampixa. Do not infer a weights licence from the code or dataset licences.
- Lineage: the named Piper `vi_VN-vais1000-medium` model card identifies the VAIS-1000 corpus (CC-BY-4.0) and says it was fine-tuned from US English lessac medium. The nano card does not establish the nano training recipe or its relationship to that model; the name alone does not prove lineage. Recorded, not blocking.

## Size preflight

Gate PASS: **1,063,607,695 bytes across 63 files**, below the exclusive 3,000,000,000-byte limit; every HEAD returned 200 with Content-Length.

| Category | Files | Bytes |
|---|---:|---:|
| Voice (`vi-vais1000-nano`, HF revision `7b73aa7a…`) | 5 | 214,736 |
| sanotts source (`fda16d2e…`) + runtime wheels | 47 | 92,025,022 |
| Scoring Whisper small (`openai/whisper-small`, revision `973afd24965f72e36ca33b3055d56a652f456b4d`) | 11 | 971,367,937 |

The voice-only preflight (`arms/sano-vi-nano.pins.yml`) is 214,736 bytes; the full gate adds source, runtime and scoring per the protocol scoring amendment. Whisper small is counted but was not downloaded or run in this build. Gate build log: `SanoTTS gate PASS: 1063607695 bytes across 63 files` (build id `b4-7419463`). Every row below is one `budget_approval.files` entry in `sano-raw-manifest.json` (HEAD 200 with that Content-Length):

| # | Category | File | Content-Length (bytes) |
|---:|---|---|---:|
| 1 | voice | `vi-vais1000-nano/dsp_decoder.npz` | 104164 |
| 2 | voice | `vi-vais1000-nano/front_q8.bin` | 99216 |
| 3 | voice | `vi-vais1000-nano/meta.json` | 1072 |
| 4 | voice | `vi-vais1000-nano/nano_q8_meta.h` | 6375 |
| 5 | voice | `vi-vais1000-nano/piper-phoneme-config.json` | 3909 |
| 6 | runtime | `pypkg/pyproject.toml` | 3328 |
| 7 | runtime | `pypkg/sanotts/__init__.py` | 944 |
| 8 | runtime | `pypkg/sanotts/cli.py` | 4677 |
| 9 | runtime | `pypkg/sanotts/engine.py` | 24658 |
| 10 | runtime | `pypkg/sanotts/frontend.py` | 20162 |
| 11 | runtime | `pypkg/sanotts/g2p_data/LICENSE.misaki.txt` | 11357 |
| 12 | runtime | `pypkg/sanotts/g2p_data/NOTICE.md` | 18787 |
| 13 | runtime | `pypkg/sanotts/g2p_data/indo_g2p/MANIFEST.json` | 1350 |
| 14 | runtime | `pypkg/sanotts/g2p_data/indo_g2p/collocations.xz` | 248 |
| 15 | runtime | `pypkg/sanotts/g2p_data/indo_g2p/lexicon.xz` | 53560 |
| 16 | runtime | `pypkg/sanotts/g2p_data/indo_g2p/schwa_dict.xz` | 50240 |
| 17 | runtime | `pypkg/sanotts/g2p_data/indo_g2p/schwa_overrides.xz` | 140 |
| 18 | runtime | `pypkg/sanotts/g2p_data/indo_g2p/syllabifier_state.xz` | 84824 |
| 19 | runtime | `pypkg/sanotts/g2p_data/oov_bart_en_us.npz` | 2806853 |
| 20 | runtime | `pypkg/sanotts/g2p_data/oov_small_en_us.npz` | 211658 |
| 21 | runtime | `pypkg/sanotts/g2p_data/oov_table_en_us.npz.xz` | 2217928 |
| 22 | runtime | `pypkg/sanotts/g2p_data/us_gold.json` | 3000491 |
| 23 | runtime | `pypkg/sanotts/g2p_data/us_silver.json` | 3099517 |
| 24 | runtime | `pypkg/sanotts/g2p_data/zh_pinyin/MANIFEST.json` | 704 |
| 25 | runtime | `pypkg/sanotts/g2p_data/zh_pinyin/chars.xz` | 134028 |
| 26 | runtime | `pypkg/sanotts/g2p_data/zh_pinyin/phrase_keys.xz` | 142268 |
| 27 | runtime | `pypkg/sanotts/g2p_data/zh_pinyin/phrases.xz` | 82212 |
| 28 | runtime | `pypkg/sanotts/id_g2p.py` | 17463 |
| 29 | runtime | `pypkg/sanotts/id_indo_bridge.py` | 11655 |
| 30 | runtime | `pypkg/sanotts/id_indo_g2p.py` | 30497 |
| 31 | runtime | `pypkg/sanotts/mexican_g2p.py` | 4527 |
| 32 | runtime | `pypkg/sanotts/models.py` | 23362 |
| 33 | runtime | `pypkg/sanotts/nano.py` | 59292 |
| 34 | runtime | `pypkg/sanotts/nano_dsp.py` | 30575 |
| 35 | runtime | `pypkg/sanotts/nano_frontend.py` | 8512 |
| 36 | runtime | `pypkg/sanotts/nano_g2p.py` | 72549 |
| 37 | runtime | `pypkg/sanotts/nano_g2p_oov.py` | 37712 |
| 38 | runtime | `pypkg/sanotts/nano_rng.py` | 10314 |
| 39 | runtime | `pypkg/sanotts/nano_tiny.py` | 8958 |
| 40 | runtime | `pypkg/sanotts/piper_front.py` | 17294 |
| 41 | runtime | `pypkg/sanotts/piper_g2p.py` | 20266 |
| 42 | runtime | `pypkg/sanotts/tables/voices.json` | 76976 |
| 43 | runtime | `pypkg/sanotts/vi_g2p.py` | 21960 |
| 44 | runtime | `pypkg/sanotts/voicepack.py` | 24421 |
| 45 | runtime | `pypkg/sanotts/zh_g2p.py` | 30554 |
| 46 | runtime | `numpy-2.6.0-cp312-cp312-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl` | 16399483 |
| 47 | runtime | `piper_tts-1.9.3-cp39-abi3-manylinux_2_17_x86_64.manylinux2014_x86_64.manylinux_2_28_x86_64.whl` | 34812500 |
| 48 | runtime | `onnxruntime-1.32.0-cp312-cp312-manylinux_2_28_x86_64.whl` | 27780211 |
| 49 | runtime | `pathvalidate-3.3.1-py3-none-any.whl` | 24305 |
| 50 | runtime | `protobuf-7.37.1-cp310-abi3-manylinux2014_x86_64.whl` | 360691 |
| 51 | runtime | `flatbuffers-26.12.11-py3-none-any.whl` | 30962 |
| 52 | runtime | `packaging-26.4-py3-none-any.whl` | 140049 |
| 53 | scoring | `model.safetensors` | 966995080 |
| 54 | scoring | `config.json` | 1967 |
| 55 | scoring | `generation_config.json` | 3868 |
| 56 | scoring | `preprocessor_config.json` | 184990 |
| 57 | scoring | `tokenizer.json` | 2480466 |
| 58 | scoring | `tokenizer_config.json` | 282683 |
| 59 | scoring | `vocab.json` | 835550 |
| 60 | scoring | `merges.txt` | 493869 |
| 61 | scoring | `added_tokens.json` | 34604 |
| 62 | scoring | `special_tokens_map.json` | 2194 |
| 63 | scoring | `normalizer.json` | 52666 |

## Performance

Summary: median RTF **0.0149** (mean of the two middle values 0.014897 and 0.014913; min 0.0130, max 0.0196); maximum per-sample process-tree peak RSS **111,898,624 bytes** (range 111,878,144–111,898,624). Load 0.073 s and per-seed cache/phonemizer warmup 0.469 s are setup, excluded from RTF. Runner RUSAGE_SELF high-water (includes loading) 186,363,904 bytes. The per-sample table below is transcribed from `sano-raw-manifest.json` (`results`).

Per sample:

| Stimulus | Seed | RTF | Synthesis s | Peak RSS bytes |
|---|---:|---:|---:|---:|
| 0 ma | 11 | 0.017693 | 0.003963 | 111878144 |
| 0 ma | 23 | 0.013534 | 0.003032 | 111890432 |
| 0 ma | 47 | 0.013022 | 0.002917 | 111890432 |
| 1 má | 11 | 0.013608 | 0.002903 | 111890432 |
| 1 má | 23 | 0.013669 | 0.002916 | 111894528 |
| 1 má | 47 | 0.014187 | 0.003027 | 111894528 |
| 2 mà | 11 | 0.014052 | 0.002848 | 111894528 |
| 2 mà | 23 | 0.014276 | 0.002893 | 111894528 |
| 2 mà | 47 | 0.014330 | 0.002904 | 111894528 |
| 3 mả | 11 | 0.014154 | 0.002869 | 111894528 |
| 3 mả | 23 | 0.014245 | 0.002887 | 111894528 |
| 3 mả | 47 | 0.014178 | 0.002873 | 111894528 |
| 4 mã | 11 | 0.013617 | 0.002905 | 111894528 |
| 4 mã | 23 | 0.013577 | 0.002896 | 111894528 |
| 4 mã | 47 | 0.013620 | 0.002906 | 111894528 |
| 5 mạ | 11 | 0.016306 | 0.003305 | 111894528 |
| 5 mạ | 23 | 0.014371 | 0.002913 | 111894528 |
| 5 mạ | 47 | 0.013726 | 0.002782 | 111894528 |
| 6 ba | 11 | 0.014897 | 0.002701 | 111894528 |
| 6 ba | 23 | 0.014913 | 0.002704 | 111894528 |
| 6 ba | 47 | 0.014816 | 0.002687 | 111894528 |
| 7 bá | 11 | 0.015084 | 0.002735 | 111894528 |
| 7 bá | 23 | 0.016649 | 0.003019 | 111894528 |
| 7 bá | 47 | 0.015693 | 0.002846 | 111894528 |
| 8 bà | 11 | 0.018765 | 0.002602 | 111894528 |
| 8 bà | 23 | 0.019379 | 0.002687 | 111894528 |
| 8 bà | 47 | 0.019563 | 0.002713 | 111898624 |
| 9 bả | 11 | 0.016637 | 0.002662 | 111898624 |
| 9 bả | 23 | 0.017144 | 0.002743 | 111898624 |
| 9 bả | 47 | 0.017767 | 0.002843 | 111898624 |
| 10 bã | 11 | 0.016435 | 0.002805 | 111898624 |
| 10 bã | 23 | 0.017009 | 0.002903 | 111898624 |
| 10 bã | 47 | 0.016685 | 0.002848 | 111898624 |
| 11 bạ | 11 | 0.017984 | 0.002877 | 111898624 |
| 11 bạ | 23 | 0.017104 | 0.002737 | 111898624 |
| 11 bạ | 47 | 0.016966 | 0.002715 | 111898624 |

All 36 WAVs are non-silent (peak 16,967–24,602 of 32,767; RMS 4,143–4,993; measured on the build 4 archive, 24 kHz 16-bit mono). The 36 WAV SHA-256 values and bytes are identical across builds 2, 3 and 4 (re-downloaded all three archives and hashed every WAV; the archive SHA-256 values differ because the manifests carry different timing fields).

## Egress and read-back

- Raw archive: `s3://blades68-3d/vietnamese-tone-tts/sano-b4-7419463.tar.gz`, 307,493 bytes, SHA-256 `76228fba1d00865c339cf112d82c30cbb96809163e6aa3c9f57e7d619a9d0625`.
- Clips archive: `s3://blades68-3d/vietnamese-tone-tts/sano-clips-b4-7419463.tar.gz`, 100,993 bytes, SHA-256 `632b9764eac8795b4fb02b4736da52609b52fff0a237a453b6979995f0a7d720`.
- The pipeline's `verify-readback` task verified the archive SHA-256 against the pre-upload digest and all 36 WAV SHA-256 values against the manifest (`verified 36 WAV hashes against manifest`). An independent re-download from S3 via `mc` matched the archive hash and all 36 WAV hashes, and the clips archive hash (`632b9764…`) matched its pre-upload digest.
- Manifests: `sano-raw-manifest.json` (paths, per-sample sha256, RTF, peak RAM, pins, gate), `sano-report-manifest.json` (build, S3 keys, read-back result, clips).
- Report clips: seed 11, 12 files under `experiments/vietnamese-tone-tts/report-clips/sano/` (`00-11.wav` … `11-11.wav`), 108,560 bytes in total; each file's SHA-256 and size are in `sano-report-manifest.json` and match both the committed files and the build 4 archive. Across arms with Kanti (294,672 bytes) the committed report clips total 403,232 bytes, under the 25,000,000-byte budget.
- No audio was uploaded to Immich. No spectrogram PNG was generated for this arm (optional; none uploaded to Immich).

## What failed

- Build 1 was blocked and aborted: the scoring model was unspecified in the protocol and the job required a committed scoring inventory, and two optional report-clip resources had zero versions. Resolved on 2026-12-29: protocol amended to Whisper small (`openai/whisper-small` at revision `973afd24…`), its inventory committed (`arms/sano-vi-nano.scoring-inventory.json`), the zero-version optional gets removed, and S3 regexps fixed to accept the stamp format.
- Builds 2 and 3 succeeded but their RTF timings included first-call warmup noise (first-sample RTF 1.87 in build 2 and 10.54 in build 3 while per-seed caches warmed lazily). The runner now warms the nano weights, Piper front end, per-seed noise prefixes and per-seed DSP caches as setup, and RTF covers `PiperFront.sentences` plus `synthesize_ids` to match Kanti's call boundary. Build 4 is the published run.
- No scoring failure: scoring was not attempted here.

## Seed 11 clips

**ma**
<audio controls src="report-clips/sano/00-11.wav"></audio>

**má**
<audio controls src="report-clips/sano/01-11.wav"></audio>

**mà**
<audio controls src="report-clips/sano/02-11.wav"></audio>

**mả**
<audio controls src="report-clips/sano/03-11.wav"></audio>

**mã**
<audio controls src="report-clips/sano/04-11.wav"></audio>

**mạ**
<audio controls src="report-clips/sano/05-11.wav"></audio>

**ba**
<audio controls src="report-clips/sano/06-11.wav"></audio>

**bá**
<audio controls src="report-clips/sano/07-11.wav"></audio>

**bà**
<audio controls src="report-clips/sano/08-11.wav"></audio>

**bả**
<audio controls src="report-clips/sano/09-11.wav"></audio>

**bã**
<audio controls src="report-clips/sano/10-11.wav"></audio>

**bạ**
<audio controls src="report-clips/sano/11-11.wav"></audio>

## Honest limits

- No tone scoring or ASR round-trip was run; no tone-quality claim is made. Scoring is a separate card.
- RTF excludes model loading, per-seed warmup and WAV writing.
- Peak RAM is Linux procfs process-tree RSS sampled every 10 ms during synthesis; short peaks and short-lived children can be missed.
- The pipeline attests the full dependency and scoring inventory; the runner cannot establish completeness itself.
- The voice weights licence is not explicitly stated in the voice card; the lineage of the nano weights is not established by its card.
- The installed runtime revision is not independently verified by the runner (dependencies are installed from hash-pinned URLs by the pipeline).
- Text normalization: the 12 stimuli are single-syllable strings with precomposed Unicode diacritics, passed unchanged to the voice's Piper espeak-ng Vietnamese front end (`PiperFront.sentences(text)`); no custom normalization, NFD/NFC conversion, or tone-mark rewriting was applied, and the phoneme mapping espeak-ng produced for each tone mark was not audited here. Whether each diacritic yields a distinct audible tone is the scoring card's question.
- No IPA-path probe (`ŋɔːj˨˩`) was attempted for SanoTTS in this card.
