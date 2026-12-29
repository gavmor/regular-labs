# No open-weight CPU TTS engine separates six Vietnamese tones; alt-viet approximates with Kanti

*Status: complete, hypothesis not supported. Five open-weight CPU TTS engines render 12 Vietnamese syllables at 3 seeds each (36 per engine); the best tone-classifier accuracy is SanoTTS at 41.7% (15/36) with predictions in only 3 of 6 tone classes, no engine reaches 5 distinguishable tones, no engine accepts IPA tone letters on a phoneme path, and Whisper-small recovers at most 5/36 tone-marked syllables (loudkit/LoudR, 13.9%). The result is the pre-registered null: approximate with Kanti and say so.*

## The question

The [storysatchel/alt-viet](https://github.com/storysatchel/alt-viet) rewrite (Proto-Viet-Muong codification, card `t_1059e422`) wants a "hear it" button per reconstructed word: audio with audible tone rather than an English-accented approximation.

**Hypothesis.** At least one open-weight TTS that runs on CPU produces Vietnamese tones an independent tone classifier separates (>= 5 of 6 tones distinguishable on a minimal set), and at least one such engine accepts a phoneme or IPA path rather than text only.

**Null.** If no engine passes, the result is "approximate with Kanti and say so" — a publishable null. This report is that null.

## Method

**Pre-registered protocol.** The roster, stimuli, metrics, execution rules and budget gate are fixed in `protocol.yml` before any engine runs. Its hash is `sha256:b7328c66203b680e2ab7e820558667893603bcc76d437958e8712840bc1def57`: SHA-256 over the UTF-8 NFC arm names in declared order followed by the stimulus strings in declared order, joined by LF (U+000A), with no final LF. `verify_protocol.py` recomputes and checks the hash; it prints the same digest and exits 0 at publication. The protocol is unchanged from pre-registration; every deviation is listed in `scoring-config.json`.

**Stimuli.** The six Vietnamese tones on one syllable, `ma`, `má`, `mà`, `mả`, `mã`, `mạ` (quốc ngữ), plus six minimal-pair syllables `ba`, `bá`, `bà`, `bả`, `bã`, `bạ`. Each is rendered at seeds 11, 23 and 47 where the engine supports them: 12 stimuli x 3 seeds = 36 renders per engine, 180 in total (5 engines). Where an engine treats seeds as deterministic or non-independent, the protocol records that and does not claim three independent samples.

**Execution: CPU only.** All synthesis runs in Concourse CPU tasks (tagged `cpu`, no `gpu-lock`) on the CPU workers, and all scoring runs on the CPU host `tower`. The GPU is unavailable on this host: `nvidia-smi` fails with "Driver/library version mismatch" (NVML 595.112), and the protocol forbids depending on it. Scored builds: `vietnamese-tone-tts/kanti/2 (7418232)`, `vietnamese-tone-tts/kokoro/2 (7419609)`, `vietnamese-tone-tts/loudkit/3 (7420094)`, `vietnamese-tone-tts/mms/4 (7420091)`, `vietnamese-tone-tts/sano/4 (7419463)`. Raw WAVs are stored in S3/MinIO and verified by archive and per-WAV SHA-256 against the committed manifests before scoring.

**Roster.** Six arms are in the fixed roster; five ran and one was dropped before synthesis.

| Arm | Link / license | Role | Outcome |
|---|---|---|---|
| Kanti Tiny | [kantiai/kanti-tts](https://github.com/kantiai/kanti-tts), Apache-2.0 | English-only negative comparison for tone; phoneme-ID path to probe | Ran, 36 samples |
| Kokoro-82M | [hexgrad/Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M), Apache-2.0 | Fixed roster; phoneme input to probe; Mandarin voices | Ran, 36 samples (pitch-arrow proxy, see below) |
| SanoTTS (vi-vais1000-nano) | [ampixa/sanoTTS](https://huggingface.co/ampixa/sanoTTS), GPL-3.0 repository, MIT core runtime, per-voice terms vary | Fixed roster; Vietnamese voice | Ran, 36 samples |
| loudkit/LoudR | [loudreader/loudkit](https://github.com/loudreader/loudkit), Apache-2.0 code and loudr-1 weights | Ten European languages; negative comparison for tone | Ran, 36 samples |
| JustinJoshi/mms-tts-vie | [HF](https://huggingface.co/JustinJoshi/mms-tts-vie/tree/9281d03e9a26a9b5eaef1b2c926dbf595815c9f9), CC-BY-NC-4.0 (non-commercial) | Added Vietnamese VITS research comparator | Ran, 36 samples |
| Audio8-TTS-Preview-0.6B | [Audio8/Audio8-TTS-Preview-0.6b](https://huggingface.co/Audio8/Audio8-TTS-Preview-0.6b), Apache-2.0 | Fixed roster | **Dropped before synthesis**: requires a consented Cantonese/Chinese voice profile (reference codes, metadata and transcript) that is unavailable. No build, no WAVs, no scores. |

**Instruments.** Three measurements, all committed and run on CPU:

- **Primary: six-class tone classifier.** `projects/vivos-tone` at commit `84840a449d8151d066c0d1c3c2c30d1594b6463b`, `score.py` over `model.json` — a logistic regression on pYIN log-F0 contour features, trained speaker-disjoint on VIVOS read speech (via the Nghe Go aligned corpus, CC BY-NC-SA 4.0, academic-use statement). Reference accuracy on its held-out split is **66.05%** over 539 voiced syllables, scored on utterance-context intervals. That reference uses utterance-context median F0; isolated TTS clips are scored with their own median voiced F0, a distribution shift in which predictions collapse toward a subset of classes. The classifier is therefore reported with its confusion matrices and per-tone recall, and its aggregate accuracy is not evidence that a tone is audible.
- **Secondary: Whisper-small round trip.** `openai/whisper-small` at HF revision `973afd24965f72e36ca33b3055d56a652f456b4d` (transformers 5.27.1, torch 2.16.0+cpu, CPU, `language=vi`, `task=transcribe`, `num_beams=1`, `do_sample=False`, 16 kHz mono). Two readouts: protocol-literal strict NFC full-string exact match (case and punctuation preserved), and tone recovery (NFC, outer punctuation and whitespace stripped, case-folded, full syllable including tone mark compared). ASR is supplementary, not ground truth.
- **IPA path.** Probe input `ŋɔːj˨˩` through any documented phoneme/IPA or phoneme-ID API; record the exact call, IDs or mapping, unsupported symbols and whether audio returns. An accepted call is not proof of faithful tone realization.

**Decision rule, stated before the results.** The hypothesis is supported only if an engine makes at least 5 of the 6 tones distinguishable on the classifier — judged by per-tone recall and predicted-class support, not aggregate accuracy alone — and at least one such engine accepts a phoneme or IPA path. Otherwise the hypothesis is not supported and the null applies: approximate with Kanti and say so.

## Results

**Per-engine results.** Peak RAM is the maximum per-sample reading recorded by each arm; method differs slightly per arm (`scoring/arm-cost-and-ipa.json`). RTF is synthesis wall seconds divided by output audio seconds, setup, loading and download excluded.

| Engine | Samples generated / scored | Tone accuracy (correct/denominator, failed) | Tones with recall > 0 | Classes predicted | ASR strict NFC | ASR tone recovery | IPA path | RTF median (min–max) | Peak RAM max |
|---|---:|---|---:|---:|---|---|---|---|---:|
| Kanti Tiny | 36 / 36 | 13.9% (5/36, 0 failed) | 2/6 | 2/6 | 0/36 | 2/36 (5.6%) | partial | 0.0610 (0.0601–0.0732) | 29,855,744 B |
| Kokoro-82M | 36 / 36 | 16.7% (6/36, 0 failed) | 1/6 | 1/6 | 0/36 | 3/36 (8.3%) | partial | 0.9914 (0.8894–1.3712) | 1,282,887,680 B |
| loudkit/LoudR | 36 / 36 | 21.2% (7/33, 3 failed) | 3/6 | 4/6 | 0/36 | 5/36 (13.9%) | no | 15.9207 (9.5416–18.2662) | 1,781,735,424 B |
| JustinJoshi/mms-tts-vie | 36 / 36 | 18.8% (6/32, 4 failed) | 2/6 | 2/6 | 0/36 | 0/36 | no | 0.5115 (0.4849–0.5639) | 640,118,784 B |
| SanoTTS (vi-vais1000-nano) | 36 / 36 | 41.7% (15/36, 0 failed) | 3/6 | 3/6 | 0/36 | 0/36 | not_probed | 0.0149 (0.0130–0.0196) | 111,898,624 B |

![Heatmap of per-tone recall for five CPU TTS engines across the six Vietnamese tones ngang, sắc, huyền, hỏi, ngã, nặng; no engine has nonzero recall on more than 3 of 6 tones and the classifier never predicts more than 4 of 6 classes.](files/2026-12-29-vietnamese-tone-tts/figure-recall.svg)

**Per-tone recall** (correct predictions / intended-tone samples):

| Engine | ngang | sắc | huyền | hỏi | ngã | nặng |
|---|---:|---:|---:|---:|---:|---:|
| Kanti Tiny | 0.33 | 0.00 | 0.50 | 0.00 | 0.00 | 0.00 |
| Kokoro-82M | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 | 0.00 |
| loudkit/LoudR | 0.20 | 0.60 | 0.60 | 0.00 | 0.00 | 0.00 |
| JustinJoshi/mms-tts-vie | 0.40 | 0.00 | 1.00 | 0.00 | 0.00 | 0.00 |
| SanoTTS (vi-vais1000-nano) | 1.00 | 1.00 | 0.50 | 0.00 | 0.00 | 0.00 |

**No engine has nonzero recall on 5 or more tones; the maximum is 3 tones (loudkit, SanoTTS).** The classifier predictions collapse: Kanti and MMS predict only ngang and huyền, Kokoro only huyền, loudkit ngang/sắc/huyền/hỏi (hỏi is predicted once for an intended ngang, never correctly), SanoTTS ngang/sắc/huyền. Hỏi, ngã and nặng are never predicted correctly by any engine, and for Kanti, Kokoro, MMS and SanoTTS they are never predicted at all.

**Confusion matrices.** Rows are the intended tone, columns the predicted tone, order `ngang, sắc, huyền, hỏi, ngã, nặng`. Counts are across all 3 seeds; classifier failures are excluded from the denominator and listed below each matrix.

*Kanti Tiny* (36/36 scored, 0 failed):

| intended \ predicted | ngang | sắc | huyền | hỏi | ngã | nặng |
|---|---:|---:|---:|---:|---:|---:|
| ngang | 2 | 0 | 4 | 0 | 0 | 0 |
| sắc | 3 | 0 | 3 | 0 | 0 | 0 |
| huyền | 3 | 0 | 3 | 0 | 0 | 0 |
| hỏi | 3 | 0 | 3 | 0 | 0 | 0 |
| ngã | 3 | 0 | 3 | 0 | 0 | 0 |
| nặng | 3 | 0 | 3 | 0 | 0 | 0 |

*Kokoro-82M* (36/36 scored, 0 failed):

| intended \ predicted | ngang | sắc | huyền | hỏi | ngã | nặng |
|---|---:|---:|---:|---:|---:|---:|
| ngang | 0 | 0 | 6 | 0 | 0 | 0 |
| sắc | 0 | 0 | 6 | 0 | 0 | 0 |
| huyền | 0 | 0 | 6 | 0 | 0 | 0 |
| hỏi | 0 | 0 | 6 | 0 | 0 | 0 |
| ngã | 0 | 0 | 6 | 0 | 0 | 0 |
| nặng | 0 | 0 | 6 | 0 | 0 | 0 |

*loudkit/LoudR* (36/36 scored, 3 failed: `06-23.wav`, `07-23.wav`, `08-23.wav`, insufficient voiced context or invalid interval):

| intended \ predicted | ngang | sắc | huyền | hỏi | ngã | nặng |
|---|---:|---:|---:|---:|---:|---:|
| ngang | 1 | 0 | 3 | 1 | 0 | 0 |
| sắc | 0 | 3 | 2 | 0 | 0 | 0 |
| huyền | 1 | 1 | 3 | 0 | 0 | 0 |
| hỏi | 0 | 2 | 4 | 0 | 0 | 0 |
| ngã | 0 | 1 | 5 | 0 | 0 | 0 |
| nặng | 2 | 1 | 3 | 0 | 0 | 0 |

*JustinJoshi/mms-tts-vie* (36/36 scored, 4 failed: `00-23.wav`, `08-23.wav`, `08-47.wav`, `09-47.wav`, insufficient voiced context or invalid interval):

| intended \ predicted | ngang | sắc | huyền | hỏi | ngã | nặng |
|---|---:|---:|---:|---:|---:|---:|
| ngang | 2 | 0 | 3 | 0 | 0 | 0 |
| sắc | 1 | 0 | 5 | 0 | 0 | 0 |
| huyền | 0 | 0 | 4 | 0 | 0 | 0 |
| hỏi | 3 | 0 | 2 | 0 | 0 | 0 |
| ngã | 2 | 0 | 4 | 0 | 0 | 0 |
| nặng | 3 | 0 | 3 | 0 | 0 | 0 |

*SanoTTS (vi-vais1000-nano)* (36/36 scored, 0 failed):

| intended \ predicted | ngang | sắc | huyền | hỏi | ngã | nặng |
|---|---:|---:|---:|---:|---:|---:|
| ngang | 6 | 0 | 0 | 0 | 0 | 0 |
| sắc | 0 | 6 | 0 | 0 | 0 | 0 |
| huyền | 3 | 0 | 3 | 0 | 0 | 0 |
| hỏi | 0 | 0 | 6 | 0 | 0 | 0 |
| ngã | 0 | 6 | 0 | 0 | 0 | 0 |
| nặng | 0 | 0 | 6 | 0 | 0 | 0 |

**Whisper-small round trip.** Strict protocol-literal NFC full-string exact match is 0/36 for every engine. The supplementary tone-recovery metric, which tolerates Whisper's capitalization and punctuation, reads: Kanti Tiny 2/36 (5.6%, both ngang), Kokoro-82M 3/36 (8.3%, huyền only), loudkit/LoudR 5/36 (13.9%: ngang 2/6, sắc 2/6, huyền 1/6), JustinJoshi/mms-tts-vie 0/36, SanoTTS 0/36. SanoTTS — the highest scorer on the tone classifier (41.7%) — is transcribed as other words, e.g. `ma` renders heard as "Mẹ" and huyền variants as "Mày"/"Này", so its classifier lead does not carry through to intelligible tone recovery.

**IPA path and the call used.**

| Engine | Path | Call / mapping | Result |
|---|---|---|---|
| Kanti Tiny | partial | `kt_ids([0, 31, 34, 50, 16, 0], 6, 11, sink, out)` via `kanti-harness ids 11 'ŋɔːj˨˩' out.wav`; mapping ŋ=31, ɔ=34, ː=50, j=16 | Probe returns audio (12,288 samples); tone letters ˨ and ˩ have no IDs and are unsupported. Not evidence of tone realization. |
| Kokoro-82M | partial | `pipeline.generate_from_tokens(text, voice=voice, speed=1)` (KPipeline, Kokoro-82M vocab); lookup [112, 76, 158, 52] | Probe returns audio after dropping the two tone letters ˨ ˩; the vocabulary lacks all IPA tone letters and four of five Vietnamese tone-mark combining characters. Not a faithful tone path. |
| loudkit/LoudR | no | Text-only `engine.synthesize(text=..., language="pt", voice=...)`; no documented IPA/phoneme or phoneme-ID API | No IPA probe run. |
| JustinJoshi/mms-tts-vie | no | Character-input VITS model; `ipa_probe.status = not_supported`, no documented IPA/phoneme-ID API | No probe sample run. |
| SanoTTS (vi-vais1000-nano) | not_probed | Internal `synth.synthesize_ids(synth._piper_front.sentences(text)[...], seed=seed)` used for text synthesis; accepts PiperFront-produced IDs, not IPA text | No documented IPA input API; IPA path unverified. |

**Six-tone audio samples.** Seed-11 samples of the syllable `ma` with each tone, one set per engine that ran, copied from the verified raw archives (all 30 WAVs are under `files/2026-12-29-vietnamese-tone-tts/samples/`). These are the files the claims can be checked against by ear.

- **Kanti Tiny** — ngang <audio src="files/2026-12-29-vietnamese-tone-tts/samples/kanti/00-ngang.wav" controls></audio> sắc <audio src="files/2026-12-29-vietnamese-tone-tts/samples/kanti/01-sac.wav" controls></audio> huyền <audio src="files/2026-12-29-vietnamese-tone-tts/samples/kanti/02-huyen.wav" controls></audio> hỏi <audio src="files/2026-12-29-vietnamese-tone-tts/samples/kanti/03-hoi.wav" controls></audio> ngã <audio src="files/2026-12-29-vietnamese-tone-tts/samples/kanti/04-nga.wav" controls></audio> nặng <audio src="files/2026-12-29-vietnamese-tone-tts/samples/kanti/05-nang.wav" controls></audio>. The five marked-tone files (`sac`, `huyen`, `hoi`, `nga`, `nang`) are byte-identical (SHA-256 `d17bd1f647d4…`); only unmarked `ngang` differs. Kanti renders one sound for five tone marks.
- **Kokoro-82M** — ngang <audio src="files/2026-12-29-vietnamese-tone-tts/samples/kokoro/00-ngang.wav" controls></audio> sắc <audio src="files/2026-12-29-vietnamese-tone-tts/samples/kokoro/01-sac.wav" controls></audio> huyền <audio src="files/2026-12-29-vietnamese-tone-tts/samples/kokoro/02-huyen.wav" controls></audio> hỏi <audio src="files/2026-12-29-vietnamese-tone-tts/samples/kokoro/03-hoi.wav" controls></audio> ngã <audio src="files/2026-12-29-vietnamese-tone-tts/samples/kokoro/04-nga.wav" controls></audio> nặng <audio src="files/2026-12-29-vietnamese-tone-tts/samples/kokoro/05-nang.wav" controls></audio>. Pre-registered pitch-arrow proxy through the Mandarin voice `zf_xiaobei`, not Vietnamese text input; this row describes that proxy only.
- **loudkit/LoudR** — ngang <audio src="files/2026-12-29-vietnamese-tone-tts/samples/loudkit/00-ngang.wav" controls></audio> sắc <audio src="files/2026-12-29-vietnamese-tone-tts/samples/loudkit/01-sac.wav" controls></audio> huyền <audio src="files/2026-12-29-vietnamese-tone-tts/samples/loudkit/02-huyen.wav" controls></audio> hỏi <audio src="files/2026-12-29-vietnamese-tone-tts/samples/loudkit/03-hoi.wav" controls></audio> ngã <audio src="files/2026-12-29-vietnamese-tone-tts/samples/loudkit/04-nga.wav" controls></audio> nặng <audio src="files/2026-12-29-vietnamese-tone-tts/samples/loudkit/05-nang.wav" controls></audio>.
- **JustinJoshi/mms-tts-vie** — ngang <audio src="files/2026-12-29-vietnamese-tone-tts/samples/mms/00-ngang.wav" controls></audio> sắc <audio src="files/2026-12-29-vietnamese-tone-tts/samples/mms/01-sac.wav" controls></audio> huyền <audio src="files/2026-12-29-vietnamese-tone-tts/samples/mms/02-huyen.wav" controls></audio> hỏi <audio src="files/2026-12-29-vietnamese-tone-tts/samples/mms/03-hoi.wav" controls></audio> ngã <audio src="files/2026-12-29-vietnamese-tone-tts/samples/mms/04-nga.wav" controls></audio> nặng <audio src="files/2026-12-29-vietnamese-tone-tts/samples/mms/05-nang.wav" controls></audio>.
- **SanoTTS (vi-vais1000-nano)** — ngang <audio src="files/2026-12-29-vietnamese-tone-tts/samples/sano/00-ngang.wav" controls></audio> sắc <audio src="files/2026-12-29-vietnamese-tone-tts/samples/sano/01-sac.wav" controls></audio> huyền <audio src="files/2026-12-29-vietnamese-tone-tts/samples/sano/02-huyen.wav" controls></audio> hỏi <audio src="files/2026-12-29-vietnamese-tone-tts/samples/sano/03-hoi.wav" controls></audio> ngã <audio src="files/2026-12-29-vietnamese-tone-tts/samples/sano/04-nga.wav" controls></audio> nặng <audio src="files/2026-12-29-vietnamese-tone-tts/samples/sano/05-nang.wav" controls></audio>.

Audio8-TTS-Preview-0.6B was dropped before synthesis and has no samples.

## What the numbers mean: approximate with Kanti

**The hypothesis is not supported on either clause.** No engine reaches 5 of 6 distinguishable tones: the best is 3 tones with nonzero recall (loudkit/LoudR and SanoTTS), and classifier predictions never span more than 4 of the 6 classes (loudkit; the other engines span 1–3). And of the two engines that expose any phoneme-ID path, neither accepts IPA tone letters: Kanti's `kt_ids` maps segments (ŋ=31, ɔ=34, ː=50, j=16) and rejects ˨/˩, while Kokoro's vocabulary drops all IPA tone letters and four of five Vietnamese tone-mark combining characters. Neither of those engines passes the tone test either. So there is no engine that both separates the tones and takes a phoneme/IPA path.

The two instruments agree that none of these engines delivers Vietnamese tone marks. The primary classifier is itself distribution-shifted on isolated clips (66.05% reference accuracy is utterance-context VIVOS), and its predictions collapse onto a subset of tones, so its per-engine percentages are weak evidence either way. The secondary Whisper-small round trip is independent of that classifier and recovers at most 5/36 syllables with the right tone mark (13.9%, loudkit); the two Vietnamese-language arms, MMS-vie and SanoTTS, recover 0/36. SanoTTS's 41.7% classifier accuracy is the one apparently positive signal, but it predicts only 3 classes, and Whisper transcribes its `ma` renders as different words ("Mẹ", "Mày", "Này"), so it does not survive the second instrument. Kanti's byte-identical marked-tone samples show the negative control directly: the five tone marks produce the same audio.

**Recommendation for storysatchel/alt-viet.** Approximate with Kanti Tiny and say so on the page — this is the pre-registered null, not a tone-capable result. Feed Kanti **quốc ngữ text via `kt_say(text)`**: it is the path the arm ran, at 0.0610 RTF (second-fastest after SanoTTS) and 29,855,744 B peak RAM (the lowest of the five). Do not feed it IPA IDs: the `kt_ids` entry point accepts only its 53-ID English IPA alphabet, has no IDs for the tone letters ˨ ˩ or Vietnamese tone marks, and therefore cannot add tone; the text path is simpler and no worse for tone (2/36 tone recovery, 5/36 tone-classifier accuracy). Label the audio as an approximation in the button or its caption, not as a Vietnamese pronunciation. If a later card wants a Vietnamese-capable candidate, MMS-vie is CC-BY-NC-4.0 (non-commercial) and SanoTTS's voice/license lineage is unresolved (GPL-3.0 repository, MIT core runtime, per-voice terms vary), so neither is deployable on license grounds without a separate decision.

## What this does not settle

- **No listening test.** No human or MOS score is recorded; the tone classifier and Whisper are instruments, and the primary classifier is not validated on isolated TTS syllables (its reference set is utterance-context read speech, and predictions collapse onto a subset of classes). An engine might sound tonal or non-tonal to a listener while this classifier fails, and the SanoTTS 41.7% row may be instrument noise as much as signal. The null establishes that this instrument on these 12 syllables x 3 seeds does not demonstrate separable tones; it is not a general claim about every Vietnamese-capable model.
- **One voice per engine, 12 single-syllable stimuli.** Other voices, fine-tunes, or continuous-speech inputs are untested. Seeds are not independent samples where the engine makes them deterministic.
- **Kokoro-82M's row is a proxy.** Its Mandarin voice does not accept Vietnamese tone marks, so its 36 stimuli use pre-registered pitch-arrow strings through `zf_xiaobei`; the tone scores describe that proxy, not Vietnamese text synthesis.
- **SanoTTS's IPA path was not probed** (recorded `not_probed`): the arm exposes an internal phoneme-ID method that consumes PiperFront-produced IDs rather than IPA text. That path is unverified, though `kt_ids`/`generate_from_tokens` show how such a probe would be run.
- **Whisper-small is supplementary, not ground truth.** The strict NFC full-string count is 0/36 partly because Whisper emits capitalized, punctuated text; the normalized tone-recovery counts are low across all engines regardless.
- **License and deployability were recorded, not resolved.** MMS-vie is non-commercial; SanoTTS voice lineage is not established; Audio8 was dropped for lack of a consented voice profile. None of these blocks a local CPU measurement but all block assuming commercial deployability.

## Cost

- **Calendar time from the first ask.** The experiment card is created 2026-12-29 11:22 PST; all five synthesis builds and scoring finish the same afternoon, and this report publishes about 15:30 PST — a calendar span of about four hours from the first ask.
- **Render time as a ratio to output.** Per-sample RTF medians: SanoTTS 0.0149 (about 67x faster than real time — 1 s of audio in 15 ms), Kanti Tiny 0.0610 (16x faster, 61 ms per second of audio), MMS-vie 0.5115 (about 0.51 s per second of audio), Kokoro-82M 0.9914 (about real time), loudkit/LoudR 15.9207 (about 16 s per second of audio, 260x slower than Kanti). Ranges are in the results table; loading, download and WAV writing are excluded. Setup times recorded by the arms: loudkit download 45.75 s + load 4.10 s; MMS load 2.74 s; SanoTTS load 0.07 s + seed warm-up 0.47 s; Kanti init 0.011 s/sample; Kokoro setup 1.5–1.8 s/sample.
- **Peak memory against capacity.** Max per-sample process memory: Kanti 29.9 MB, SanoTTS 111.9 MB, MMS-vie 640.1 MB, Kokoro-82M 1.28 GB, loudkit/LoudR 1.78 GB (methods differ slightly per arm and are recorded in `arm-cost-and-ipa.json`). The CPU worker's RAM capacity is not recorded in the committed evidence, so the share of worker memory is not stated; even the largest peak is 1.78 GB.
- **Failed and superseded builds.** The scored builds are #2 (Kanti, Kokoro), #3 (loudkit) and #4 (MMS, SanoTTS). Earlier builds were discarded during loader, dependency and egress bring-up: loudkit #1 failed because the job invoked the runner without a subcommand and no runtime was installed in the task; loudkit #2 failed at the S3 `put` because the resource regexp expected `b<N>` while the build stamp is `b<name>-<id>`; MMS build 2 used a different checkpoint and sampler and its WAV hashes and numbers are superseded. No arm was re-run by the scoring pass: it verified archive and per-WAV SHA-256 against the committed manifests and scored the published raw archives.

## Files

Everything is under [`files/2026-12-29-vietnamese-tone-tts/`](files/2026-12-29-vietnamese-tone-tts/):

- **Protocol and hash check:** [`protocol.yml`](files/2026-12-29-vietnamese-tone-tts/protocol.yml), [`verify_protocol.py`](files/2026-12-29-vietnamese-tone-tts/verify_protocol.py) (run `python3 verify_protocol.py protocol.yml`; prints `sha256:b7328c66203b680e2ab7e820558667893603bcc76d437958e8712840bc1def57` and exits 0).
- **Results data:** [`scoring/results-table.csv`](files/2026-12-29-vietnamese-tone-tts/scoring/results-table.csv), [`scoring/tone-scores.json`](files/2026-12-29-vietnamese-tone-tts/scoring/tone-scores.json), [`scoring/confusion-matrices.csv`](files/2026-12-29-vietnamese-tone-tts/scoring/confusion-matrices.csv), [`scoring/whisper-roundtrip.csv`](files/2026-12-29-vietnamese-tone-tts/scoring/whisper-roundtrip.csv), [`scoring/whisper-roundtrip.json`](files/2026-12-29-vietnamese-tone-tts/scoring/whisper-roundtrip.json), [`scoring/arm-cost-and-ipa.json`](files/2026-12-29-vietnamese-tone-tts/scoring/arm-cost-and-ipa.json), [`scoring/scoring-config.json`](files/2026-12-29-vietnamese-tone-tts/scoring/scoring-config.json), [`scoring/SCORING-REPORT.md`](files/2026-12-29-vietnamese-tone-tts/scoring/SCORING-REPORT.md), [`scoring/tone-labels.csv`](files/2026-12-29-vietnamese-tone-tts/scoring/tone-labels.csv).
- **Figure:** [`figure-recall.svg`](files/2026-12-29-vietnamese-tone-tts/figure-recall.svg) (source data in `scoring/tone-scores.json`).
- **Audio and manifests:** [`scoring/samples-manifest.json`](files/2026-12-29-vietnamese-tone-tts/scoring/samples-manifest.json) and `samples/<engine>/` for all five engines (30 WAVs; raw archives in `s3://blades68-3d/vietnamese-tone-tts/`, archive SHA-256s in `arm-cost-and-ipa.json`).
- **Pipeline and runners:** [`concourse/vietnamese-tone-tts-pipeline.yml`](files/2026-12-29-vietnamese-tone-tts/concourse/vietnamese-tone-tts-pipeline.yml), [`runners/kanti_harness.c`](files/2026-12-29-vietnamese-tone-tts/runners/kanti_harness.c), [`runners/kanti_runner.py`](files/2026-12-29-vietnamese-tone-tts/runners/kanti_runner.py), [`runners/kokoro_runner.py`](files/2026-12-29-vietnamese-tone-tts/runners/kokoro_runner.py), [`runners/loudkit_runner.py`](files/2026-12-29-vietnamese-tone-tts/runners/loudkit_runner.py), [`runners/mms_runner.py`](files/2026-12-29-vietnamese-tone-tts/runners/mms_runner.py), [`runners/sano_runner.py`](files/2026-12-29-vietnamese-tone-tts/runners/sano_runner.py). The runners are Python (plus a C harness for Kanti) invoked inside Concourse CPU tasks; they fetch pinned models and expect the private `gpu-lock`-free CPU worker path, so they are an executable record rather than drag-and-drop.
- **Arm evidence:** [`arms/ARM-kokoro-REPORT.md`](files/2026-12-29-vietnamese-tone-tts/arms/ARM-kokoro-REPORT.md), [`arms/ARM-loudkit-REPORT.md`](files/2026-12-29-vietnamese-tone-tts/arms/ARM-loudkit-REPORT.md), [`arms/ARM-mms-REPORT.md`](files/2026-12-29-vietnamese-tone-tts/arms/ARM-mms-REPORT.md), [`arms/ARM-sano-REPORT.md`](files/2026-12-29-vietnamese-tone-tts/arms/ARM-sano-REPORT.md), [`arms/ARM-audio8-REPORT.md`](files/2026-12-29-vietnamese-tone-tts/arms/ARM-audio8-REPORT.md) (dropped arm), [`arms/KANTI-REPORT.md`](files/2026-12-29-vietnamese-tone-tts/arms/KANTI-REPORT.md).
