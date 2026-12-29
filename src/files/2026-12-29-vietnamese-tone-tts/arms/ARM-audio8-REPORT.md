# Audio8-TTS-Preview-0.6B — DROPPED

**Status: DROPPED.** Reason: requires a consented Cantonese/Chinese voice profile that is unavailable.

## What happened

The arm was dropped before synthesis. Audio8's reference-conditioning path requires a
registered Cantonese/Chinese voice profile (`codes.npy` and `meta.json` with the exact
reference transcript, provenance, and consent). No such profile was supplied, and none
will be supplied. Running without it would mean inventing or using an unauthorized voice,
so no run was attempted.

No Concourse build was triggered for this arm, no model files were downloaded, no WAVs
were generated, no S3 upload or read-back verification took place, no report clips were
added, and no tone scoring was performed.

## What was prepared

- Model: `Audio8/Audio8-TTS-Preview-0.6B-ONNX-INT4`, revision
  `05a9558bb557e8a0fcf54422070d3daab4b379da` (base model
  `bb62f7fb854fc206ed4cfbbbda953ae3496fa3cd`). This is the pinned roster arm's ONNX INT4
  variant, checked as the CPU path.
- Runtime code pinned: `github.com/Audio8-AI/Audio8_TTS`, revision
  `7ccb2fa2f306de79077d1372d9ab18ab65dbe4cd` (recorded in `arms/audio8/preflight.json`,
  not downloaded).
- Per-file sizes and sha256 for the 12 model files are in
  `arms/audio8/preflight.json`. LFS sha256 values come from pinned repository metadata,
  not from locally downloaded and verified bytes; the small JSON files were hashed from
  pinned GET.
- License: Apache-2.0.
- CPU ONNX path: the release documents `CPUExecutionProvider` (tested upstream on macOS
  arm64, not verified on the lab's Linux CPU).
- Model-file preflight (`arms/audio8/preflight.json`): all 12 pinned files returned HEAD
  200, totaling **1,015,299,484 bytes**, below the exclusive 3,000,000,000-byte limit.
  That was a model-file size check only, not a complete execution-budget clearance:
  runtime code, third-party dependencies, and scoring models were excluded and not
  counted before the arm was dropped.
- Runner and pipeline job: `audio8_runner.py` and the `audio8` job in
  `concourse/vietnamese-tone-tts-pipeline.yml` were prepared, but never run.

## Results

None. The same 12 stimuli and three seeds as Kanti were not synthesized because the arm
was dropped. There are no RTF or peak-RAM measurements, no raw WAV set, no S3 location,
no read-back result, and no report clips to link.

## What failed

The gating requirement was missing: no authorized Cantonese/Chinese reference voice and
transcript were available. An earlier attempt was blocked on this requirement; the
decision on 2026-12-29 was to drop the arm rather than supply a voice. The intended
approach was to condition on a Cantonese/Chinese reference voice to read Vietnamese
text, as a tonal-language probe. That conditioning was never exercised.

## Honest limits

This is a dropped arm, not an audio-quality result. Vietnamese is not a supported
language for Audio8, so even a completed run would have been an unsupported-language
Cantonese/Chinese-conditioned proxy probe. The model is the preview checkpoint, and CPU
inference and conditioning behavior were never verified. No clips were produced, so the
one-seed clip limit does not arise here. No tone scores or tone-quality claims are made
here; tone scoring is a separate card.
