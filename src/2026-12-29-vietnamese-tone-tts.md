# No CPU text-to-speech engine we tested produces Vietnamese tones a classifier can reliably hear; SanoTTS comes closest at 42%, on three of six tones

*Status: complete, N=36 per engine (12 syllables × 3 seeds), five engines. Scored by an independent six-class F0-contour tone classifier, with Whisper small as a secondary round trip. SanoTTS scored 15/36 (41.7%) against 16.7% chance, but predicted only three of six tone classes. The other four engines scored 13.9–21.2%, within noise of chance.*

## The question

Which small, CPU-runnable open TTS engines can say Vietnamese tones at all? Vietnamese has six tones, and the minimal set *ma má mà mả mã mạ* means six different things. An engine that ignores tone marks produces fluent-sounding but wrong speech. Three questions, in order: does the engine realize six distinguishable tones; can its phoneme or IPA path be driven directly; and what does it cost to run on a CPU.

## Method

One variable: the TTS engine and voice. Held constant: 12 stimuli (`ma má mà mả mã mạ`, `ba bá bà bả bã bạ`), CPU-only execution, scoring and normalization, and seeds 11/23/47 where supported. Design: matched control, with Kanti Tiny (an English-only engine) as the negative baseline.

Arms (five scored, one dropped):

- Kanti Tiny, Kokoro-82M, loudkit/LoudR, JustinJoshi/mms-tts-vie, SanoTTS (`vi-vais1000-nano`).
- Audio8-TTS-Preview-0.6B was dropped before synthesis. It requires a consented Cantonese/Chinese voice profile that is not available here.

Null: a classifier that guessed uniformly among six tones reads 1/6 = 16.7%. A classifier that collapses to one class reads 16.7% on balanced data too. So I also report confusion matrices and the number of classes each engine's output reached. The classifier's published reference accuracy is 66.05%, but on utterance-context VIVOS speech. Isolated syllables are a distribution shift, so I treat accuracy as indicative, not definitive.

Reading rule: the protocol registers the metrics but no numeric pass threshold, so this rule was set after seeing the confusion matrices and is interpretation, not preregistration. An engine counts as realizing tones only if the classifier predicts at least five of six classes and accuracy is well above chance. Otherwise the result is "no tone realization shown".

The protocol (hash `sha256:b7328c66…1def57`) was committed before generation. Generation ran only through Concourse CPU builds, one per arm. Raw WAVs are in the lab's S3, and archive and per-WAV SHA-256 were verified against committed manifests before scoring.

## Results

| Engine | Tone accuracy | Classes predicted | Whisper tone recovery | IPA path | RTF (median) | Peak RAM |
|---|---|---|---|---|---|---|
| Kanti Tiny | 5/36 (13.9%) | 2 (ngang, huyền) | 2/36 | partial | 0.061 | 28 MiB |
| Kokoro-82M | 6/36 (16.7%) | 1 (huyền) | 3/36 | partial | 0.99 | 1.19 GiB |
| loudkit/LoudR | 7/33 (21.2%), 3 failed | 4 | 5/36 | no | 15.9 | 1.66 GiB |
| MMS-vie | 6/32 (18.8%), 4 failed | 2 | 0/36 | no | 0.51 | 0.60 GiB |
| SanoTTS | 15/36 (41.7%) | 3 (ngang, sắc, huyền) | 0/36 | not probed | 0.015 | 107 MiB |

![Classifier tone accuracy per engine, with the 16.7% chance line: Kanti 5/36, Kokoro 6/36, loudkit 7/33, MMS 6/32, SanoTTS 15/36.](files/2026-12-29-vietnamese-tone-tts/tone-accuracy.png)

The confusion matrices show the shape behind the numbers. Kokoro's predictions are all huyền. Kanti's are all ngang or huyền, split evenly regardless of intended tone. SanoTTS separates ngang and sắc perfectly (6/6 each) and gets huyền half right (3/6). But every ngã sample is read as sắc, and every hỏi and nặng sample is read as huyền. It never produced hỏi, ngã or nặng as far as the classifier can tell.

Strict full-string Whisper match (NFC, case and punctuation preserved) was 0/36 for every engine. Under a lenient match (strip punctuation, case-fold, keep the tone mark), the best was loudkit at 5/36 (13.9%).

## What it means

No engine passed the reading rule above. None had predictions in five or more tone classes, and hỏi, ngã and nặng were never predicted for Kanti, Kokoro, MMS or Sano.

- **Kanti** was the negative control, and it behaves like one: 13.9%, below chance.
- **Kokoro** does not accept Vietnamese tone marks. Its stimuli went through a pre-registered pitch-arrow proxy using a Mandarin voice (`zf_xiaobei`). Its score describes that proxy, not Vietnamese.
- **SanoTTS** is the only engine with a signal. Three distinct tones, two of them perfectly separated, is more than the others show. Whisper recovered none of its syllables, though, so a human or a better classifier would have to confirm that listeners hear tones at all.
- **MMS-vie and loudkit** sit at 18.8–21.2%, within the noise of 33 samples.

## What this does not settle

- **The classifier is not validated on isolated syllables.** Its 66.05% reference is on running speech. The 41.7% for SanoTTS could be partly a classifier artifact, such as duration or amplitude cues that differ by tone category. No human listening panel was run.
- **Whisper small is a weak oracle for single syllables.** It capitalizes, punctuates, and often returns a different word entirely. Zero recovery for Sano, whose classifier score is highest, shows the two instruments disagree.
- **Single voice per engine, 12 syllables.** Three seeds are not three independent samples for deterministic engines.
- **IPA path unverified for three of five engines.** Kanti and Kokoro accepted a partial phoneme-ID call. Tone letters (˨˩) are unmapped in both, so neither can express the tone through that path. loudkit and MMS expose no phoneme API. SanoTTS was not probed.
- **Licensing.** MMS-vie is CC-BY-NC-4.0, so research comparison only. SanoTTS voice licence lineage is not established by its card.
- Next experiment: a human forced-choice listening test on Sano's output, and a classifier fine-tuned on isolated syllables.

## Cost

- **Real-time factor** (synthesis seconds per audio second, median, load excluded): SanoTTS 0.015 (about 67× real time), Kanti 0.061, MMS 0.51, Kokoro 0.99, loudkit 15.9. A one-second loudkit syllable is a sixteen-second wait on CPU.
- **Peak memory:** 28 MiB (Kanti) to 1.66 GiB (loudkit). Methods differ per arm (process `ru_maxrss`, sampled process-tree RSS, `VmHWM`) and are recorded in the per-arm reports on the branch.
- **Calendar time from the ask:** about 3 h 55 min, from the board card at 11:22 to scoring pushed at 15:15 on 2026-12-29. The preregistered protocol was committed at 11:26.
- **Wasted time:** the loudkit arm sat blocked on a credentials question until cleared, then ran for about 13 minutes. MMS-vie failed its first attempt on a missing `torchcodec` import and ran once pinned. Kokoro's front-end probe returned a null result, which is a valid outcome.

## Files

- [`results-table.csv`](files/2026-12-29-vietnamese-tone-tts/results-table.csv): per-engine scores, RTF, RAM, build IDs and methods.
- [`protocol.yml`](files/2026-12-29-vietnamese-tone-tts/protocol.yml): the preregistered protocol, with the amendments.
- [`make_figure.py`](files/2026-12-29-vietnamese-tone-tts/make_figure.py): regenerates the figure from the CSV (Vega-Lite via `vl-convert-python`).
- Full scoring report, confusion matrices and per-arm reports: [`SCORING-REPORT.md`](https://github.com/gavmor/genops-pipeline/blob/wt/t_da8a115c/experiments/vietnamese-tone-tts/scoring/SCORING-REPORT.md) on the genops branch. The raw WAVs are in lab S3.
