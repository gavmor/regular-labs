# Vietnamese tone TTS — scoring report (CPU)

Card `t_8cc05fc8` (parent experiment card `t_a8198e14`). Protocol hash `sha256:b7328c66203b680e2ab7e820558667893603bcc76d437958e8712840bc1def57` (unchanged; see `../protocol.yml`).

**Execution note (CPU).** Synthesis was executed on the Concourse **CPU workers** by the per-arm cards (tasks tagged `cpu`, no gpu-lock, no GPU) and published to S3/MinIO; this card downloaded the committed raw archives, verified archive SHA-256 and every WAV SHA-256 against the committed manifests, and ran all scoring on the CPU host `tower` (no GPU used anywhere). The arms were not re-synthesised by this card. Builds scored: `vietnamese-tone-tts/kanti/2 (7418232)`, `vietnamese-tone-tts/kokoro/2 (7419609)`, `vietnamese-tone-tts/loudkit/3 (7420094)`, `vietnamese-tone-tts/mms/4 (7420091)`, `vietnamese-tone-tts/sano/4 (7419463)`.

## Roster

- **Ran (5):** Kanti Tiny, Kokoro-82M, loudkit/LoudR, JustinJoshi/mms-tts-vie, SanoTTS (vi-vais1000-nano) — 36 samples each (12 stimuli × seeds 11/23/47).
- **Dropped (1):** `Audio8-TTS-Preview-0.6B` — requires a consented Cantonese/Chinese voice profile that is unavailable; dropped before synthesis, no WAVs or scores (`../ARM-audio8-REPORT.md`, `../arms/audio8/result.json`). Recorded as a card comment.

## Instruments

- **Primary tone classifier:** committed `projects/vivos-tone` (commit `84840a449d8151d066c0d1c3c2c30d1594b6463b`), `score.py` over `model.json` — six-class logistic regression on pYIN log-F0 contour features, trained on speaker-disjoint VIVOS read speech. Reference held-out accuracy **66.05%** (539 voiced held-out syllables, utterance-context intervals), VIVOS licence CC BY-NC-SA 4.0 (academic-use statement).
- **Classifier limitation:** the reference figure uses utterance-context median F0; isolated TTS clips use their own median voiced F0, a documented distribution shift. The classifier is **not validated as a reliable primary metric for isolated TTS syllables**. Its predictions collapsed onto only 3–4 of 6 classes on every arm (see confusion matrices).
- **Secondary ASR round trip:** `openai/whisper-small` at HF revision `973afd24965f72e36ca33b3055d56a652f456b4d`, `transformers.WhisperForConditionalGeneration + WhisperProcessor` (transformers 5.27.1, torch 2.16.0+cpu), CPU, `language=vi`, `task=transcribe`, `num_beams=1`, `do_sample=False`; 16 kHz mono via librosa. ASR is supplementary, not ground truth.

## Results table (per engine)

| Engine | Samples | Tone acc (correct/denominator, failed) | Tone classes predicted | ASR strict NFC exact | ASR tone recovery (syllable incl. tone mark) | IPA path | RTF median (min–max) | Peak RAM max | Build |
|---|---:|---|---|---|---|---|---|---:|---|
| Kanti Tiny | 36 | 13.9% (5/36, 0 failed) | ngang, huyen | 0/36 (0.0%) | 2/36 (5.6%) | partial | 0.0610 (0.0601–0.0732) | 29,855,744 B | `vietnamese-tone-tts/kanti/2 (7418232)` |
| Kokoro-82M | 36 | 16.7% (6/36, 0 failed) | huyen | 0/36 (0.0%) | 3/36 (8.3%) | partial | 0.9914 (0.8894–1.3712) | 1,282,887,680 B | `vietnamese-tone-tts/kokoro/2 (7419609)` |
| loudkit/LoudR | 36 | 21.2% (7/33, 3 failed) | ngang, sac, huyen, hoi | 0/36 (0.0%) | 5/36 (13.9%) | no | 15.9207 (9.5416–18.2662) | 1,781,735,424 B | `vietnamese-tone-tts/loudkit/3 (7420094)` |
| JustinJoshi/mms-tts-vie | 36 | 18.8% (6/32, 4 failed) | ngang, huyen | 0/36 (0.0%) | 0/36 (0.0%) | no | 0.5115 (0.4849–0.5639) | 640,118,784 B | `vietnamese-tone-tts/mms/4 (7420091)` |
| SanoTTS (vi-vais1000-nano) | 36 | 41.7% (15/36, 0 failed) | ngang, sac, huyen | 0/36 (0.0%) | 0/36 (0.0%) | not_probed | 0.0149 (0.0130–0.0196) | 111,898,624 B | `vietnamese-tone-tts/sano/4 (7419463)` |

Peak RAM is the maximum per-sample reading recorded by each arm (methods differ slightly per arm and are in `../ARM-*-REPORT.md` and `arm-cost-and-ipa.json`): Kanti process `ru_maxrss` (29,855,744 B), Kokoro/MMS/Sano sampled process-tree RSS (max 1,282,887,680 / 640,118,784 / 111,898,624 B), loudkit `VmHWM` (1,781,735,424 B). MMS top-level lifetime `ru_maxrss` was 654,655,488 B; Sano top-level was 186,363,904 B.

## Confusion matrices (protocol tone order)

Rows = intended tone, columns = predicted tone. Order: `ngang, sac, huyen, hoi, nga, nang`.

### Kanti Tiny

| intended \ predicted | ngang | sac | huyen | hoi | nga | nang |
|---|---:|---:|---:|---:|---:|---:|
| ngang | 2 | 0 | 4 | 0 | 0 | 0 |
| sac | 3 | 0 | 3 | 0 | 0 | 0 |
| huyen | 3 | 0 | 3 | 0 | 0 | 0 |
| hoi | 3 | 0 | 3 | 0 | 0 | 0 |
| nga | 3 | 0 | 3 | 0 | 0 | 0 |
| nang | 3 | 0 | 3 | 0 | 0 | 0 |

### Kokoro-82M

| intended \ predicted | ngang | sac | huyen | hoi | nga | nang |
|---|---:|---:|---:|---:|---:|---:|
| ngang | 0 | 0 | 6 | 0 | 0 | 0 |
| sac | 0 | 0 | 6 | 0 | 0 | 0 |
| huyen | 0 | 0 | 6 | 0 | 0 | 0 |
| hoi | 0 | 0 | 6 | 0 | 0 | 0 |
| nga | 0 | 0 | 6 | 0 | 0 | 0 |
| nang | 0 | 0 | 6 | 0 | 0 | 0 |

### loudkit/LoudR

| intended \ predicted | ngang | sac | huyen | hoi | nga | nang |
|---|---:|---:|---:|---:|---:|---:|
| ngang | 1 | 0 | 3 | 1 | 0 | 0 |
| sac | 0 | 3 | 2 | 0 | 0 | 0 |
| huyen | 1 | 1 | 3 | 0 | 0 | 0 |
| hoi | 0 | 2 | 4 | 0 | 0 | 0 |
| nga | 0 | 1 | 5 | 0 | 0 | 0 |
| nang | 2 | 1 | 3 | 0 | 0 | 0 |

Classifier failures (excluded from denominator): `06-23.wav`: insufficient voiced context or invalid interval; `07-23.wav`: insufficient voiced context or invalid interval; `08-23.wav`: insufficient voiced context or invalid interval.

### JustinJoshi/mms-tts-vie

| intended \ predicted | ngang | sac | huyen | hoi | nga | nang |
|---|---:|---:|---:|---:|---:|---:|
| ngang | 2 | 0 | 3 | 0 | 0 | 0 |
| sac | 1 | 0 | 5 | 0 | 0 | 0 |
| huyen | 0 | 0 | 4 | 0 | 0 | 0 |
| hoi | 3 | 0 | 2 | 0 | 0 | 0 |
| nga | 2 | 0 | 4 | 0 | 0 | 0 |
| nang | 3 | 0 | 3 | 0 | 0 | 0 |

Classifier failures (excluded from denominator): `00-23.wav`: insufficient voiced context or invalid interval; `08-23.wav`: insufficient voiced context or invalid interval; `08-47.wav`: insufficient voiced context or invalid interval; `09-47.wav`: insufficient voiced context or invalid interval.

### SanoTTS (vi-vais1000-nano)

| intended \ predicted | ngang | sac | huyen | hoi | nga | nang |
|---|---:|---:|---:|---:|---:|---:|
| ngang | 6 | 0 | 0 | 0 | 0 | 0 |
| sac | 0 | 6 | 0 | 0 | 0 | 0 |
| huyen | 3 | 0 | 3 | 0 | 0 | 0 |
| hoi | 0 | 0 | 6 | 0 | 0 | 0 |
| nga | 0 | 6 | 0 | 0 | 0 | 0 |
| nang | 0 | 0 | 6 | 0 | 0 | 0 |

Predicted-class support shows the collapse: Kanti predicted only ngang/huyen; Kokoro only huyen; MMS only ngang/huyen; Loudkit ngang/sac/huyen/hoi; Sano ngang/sac/huyen. **No engine had predictions in 5 or more tone classes**; hoi, nga and nang were never predicted by the classifier for Kanti, Kokoro, MMS or Sano.

## Whisper small round trip (secondary)

180 renders (5 engines × 12 stimuli × 3 seeds) transcribed on CPU. Two normalizations are reported because Whisper emits capitalized, punctuated text:

- **Strict NFC full-string exact match** (protocol-literal: NFC-normalize, strip outer whitespace, preserve case and punctuation): **0/36 for every engine**.
- **Tone recovery** (NFC, strip outer whitespace/punctuation, case-fold, then compare the full expected syllable including tone mark): Kanti Tiny 2/36 (5.6%); Kokoro-82M 3/36 (8.3%); loudkit/LoudR 5/36 (13.9%); JustinJoshi/mms-tts-vie 0/36 (0.0%); SanoTTS (vi-vais1000-nano) 0/36 (0.0%).

Per-tone recovery counts and all 180 transcripts are in `whisper-roundtrip.json` / `whisper-roundtrip.csv`.

## IPA path (with call used)

- **Kanti Tiny — partial.** Partial phoneme-ID call returned audio (ipa-probe.wav, 12288 samples, sha256 97d39c91747906297db3e0f9cc5552f0e4877e64c84419834a48cef462f8ec4d). Full ŋɔːj˨˩ input not supported: tone letters lack mappings. Not evidence of tone realization. Call: `kt_ids([0, 31, 34, 50, 16, 0], 6, 11, sink, out); via kanti-harness ids 11 'ŋɔːj˨˩' out.wav`.
- **Kokoro-82M — partial.** Lookup [112, 76, 158, 52]; unsupported tone letters ˨ ˩ dropped; probe call returned audio (ipa-probe.wav). Vocabulary drops all IPA tone letters and four of five Vietnamese tone-mark combining chars; 36 stimuli used pre-registered pitch-arrow proxy through Mandarin voice zf_xiaobei. Call: `pipeline.generate_from_tokens(text, voice=voice, speed=1) (KPipeline, Kokoro-82M vocab); phoneme string / mapping recorded in manifest`.
- **loudkit/LoudR — no.** Text-only funnel (engine.synthesize(text=..., language="pt", voice=...)); no documented IPA/phoneme or phoneme-ID input API; no IPA probe run.
- **JustinJoshi/mms-tts-vie — no.** Manifest ipa_probe.status = not_supported: character-input VITS model; no documented IPA/phoneme-ID API exposed; no probe sample run.
- **SanoTTS (vi-vais1000-nano) — not_probed.** No IPA-path probe was attempted in the arm card; no documented IPA input API. Internal phoneme-ID method accepts PiperFront-produced IDs, not IPA text. IPA path unverified. Call: `internal synth.synthesize_ids(synth._piper_front.sentences(text)[...], seed=seed) used for text synthesis; no IPA interface probed`.

## Cost (RTF and RAM)

RTF = synthesis wall seconds ÷ output audio seconds, setup/loading/download excluded (per-arm methods differ; see `arm-cost-and-ipa.json`): Kanti Tiny median 0.0610 (mean 0.0615, range 0.0601–0.0732); Kokoro-82M median 0.9914 (mean 1.0082, range 0.8894–1.3712); loudkit/LoudR median 15.9207 (mean 15.5574, range 9.5416–18.2662); JustinJoshi/mms-tts-vie median 0.5115 (mean 0.5161, range 0.4849–0.5639); SanoTTS (vi-vais1000-nano) median 0.0149 (mean 0.0155, range 0.0130–0.0196).

Loaded setup times recorded: loudkit download 45.75 s + load 4.10 s; MMS load 2.74 s; Sano load 0.07 s + seed warm-up 0.47 s; Kanti init 0.011 s/sample; Kokoro setup 1.5–1.8 s/sample.

## Notable confounds and limits

- **Kokoro did not accept Vietnamese tone marks.** Its 36 stimuli were a pre-registered pitch-arrow proxy through a Mandarin voice (`zf_xiaobei`); tone scores describe that proxy only, not Vietnamese pronunciation (`../ARM-kokoro-REPORT.md`).
- **MMS is a research comparator under CC-BY-NC-4.0** (non-commercial). Sano voice licence lineage is not established by its card.
- **Classifier scope.** The 66.05% reference figure is utterance-context VIVOS; isolated-syllable scoring is distribution-shifted and the classifier output collapses to a subset of classes, so the primary metric cannot by itself establish that a tone is audible. Treat per-tone recall and the confusion matrices, not aggregate accuracy alone, as the evidence. Do not equate aggregate accuracy with five separable tones.
- **Small sample / seeds.** 12 single-syllable stimuli × seeds 11/23/47; Kanti/Kokoro treat seeds as supported without assuming seed independence; loudkit seeds deterministic on one build/device.

## Dropped arms

- **Audio8-TTS-Preview-0.6B** — dropped before synthesis: requires a consented Cantonese/Chinese voice profile that is unavailable. No build, no WAVs, no scores (`../ARM-audio8-REPORT.md`).

## Deviations and interpretations logged

- Arms were not re-executed by this card: the committed runners already ran in the per-arm Concourse CPU builds listed under synthesis_execution.builds (all 36-sample arms: kanti, kokoro, loudkit, mms, sano). This card downloaded the S3 raw archives, verified archive SHA-256 and per-WAV SHA-256 against the committed manifests, and scored them.
- Whisper scoring used transformers 5.27.1 WhisperForConditionalGeneration loaded from openai/whisper-small at the pinned revision 973afd24965f72e36ca33b3055d56a652f456b4d on CPU. Decoding: language=vi, task=transcribe, num_beams=1, do_sample=False.
- Protocol-literal NFC full-string exact match (case and punctuation preserved) is reported as 0/36 for every engine; the supplementary tone-recovery metric lowercases and strips outer punctuation/whitespace before comparing the full syllable including tone mark, because Whisper emits sentence-capitalized text and punctuation. Both counts are in whisper-roundtrip.json.
- IPA probe WAVs from kanti and kokoro (file ipa-probe.wav, not a protocol stimulus) were excluded from tone accuracy (180 scored samples = 5 engines x 36 stimuli).
- Kokoro 36 stimuli were the pre-registered pitch-arrow proxy through a Mandarin voice (ARM-kokoro-REPORT.md), not Vietnamese text input; tone scores for kokoro describe that proxy only.
- SanoTTS IPA path was not probed in the arm build and no IPA probe was run by this card (no documented IPA API); recorded as not_probed.
- Audio8 was dropped before synthesis by its arm card (missing consented Cantonese/Chinese voice profile); no WAVs or scores exist for it.

## Committed artifacts

- `results-table.csv` — one row per engine (tone accuracy, ASR counts/fractions, IPA path, RTF, peak RAM).
- `tone-scores.json` — per-engine tone accuracy, per-tone recall and 6×6 confusion matrices in protocol tone order; `tone-scores-raw-scorepy.json` is the unmodified `score.py` output.
- `confusion-matrices.csv` — tidy `engine,intended_tone,predicted_tone,count`.
- `tone-labels.csv` + `tone-labels-manifest.json` — labelling input and per-WAV SHA-256 / archive map.
- `whisper-roundtrip.json` / `whisper-roundtrip.csv` — model/revision/decoding settings, per-engine summary, all 180 transcripts and match flags.
- `arm-cost-and-ipa.json` — per-arm RTF/RAM statistics, methods, and IPA probe details.
- `scoring-config.json` — execution context, tool versions, limitations, deviations.
- `samples/<engine>/00-ngang.wav … 05-nang.wav` + `samples-manifest.json` — six-tone (ma) seed-11 sample WAVs from each engine that ran.

Scratch downloads and temporary archives/venvs were removed after publication (see card completion note).

