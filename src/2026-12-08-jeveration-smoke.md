# Jeveration is fast on a 3090, but one of eight prompts fails the visual smoke test

*Status: smoke-tested, N=1 per prompt. One-pass and timing criteria pass; the combined hypothesis is not supported because one output fails the registered visual criterion.*

**Post-hoc amendment — 8 December 2026:** The original “not supported” summary overstated the negative; the formal outcome is unchanged. **Mostly supported, formally failed on the strict all-eight rule.** The speed criterion passed with a large margin: worst warm median 106.36 ms versus the 780 ms limit. The one-pass criterion also passed, with one backbone traversal per measured call. Seven of eight images were recognizable and graded 2. Image 02, the bakery with a green door and “OPEN” sign, was graded 1: it lacked recognizable bakery context and its lettering was garbled. Exact spelling was not required for grade 2; the missing context was the reason for the grade.

This is a smoke test (N=8, single seed), not an estimate of general reliability. A larger follow-up is queued (GenOps card t_483d35c0: Jeveration at scale, about 200 prompts across five categories).

Formal outcome: fail per protocol.yml outcomes.fail: any output graded 0 or 1

## The question

[Jeveration](https://carol-lyh.github.io/Jeveration/) claims a whole 512 px image in one forward pass and reports 78 ms on an H200. Can the released checkpoint produce recognizable images on the lab GPU in one pass and within ten times that latency?

## Method

The [registered protocol](files/2026-12-08-jeveration-smoke/protocol.yml) specifies eight fixed text-to-image prompts, one retained image each, seed 0, batch size one, two warmups and five measured repetitions per prompt. Timing covers the full text-to-image pipeline through decoded output with CUDA synchronization, excluding loading and saving. The primary latency is the worst per-prompt median. A hook counts backbone traversals; text encoder and decoder calls are outside that count.

Pass requires all eight images to be nonconstant 512×512 RGB and grade 2, exactly one backbone traversal, maximum median at most 780 ms, and recorded provenance. Grade 2 means recognizable and broadly follows the prompt; 1 means major elements missing or wrong; 0 means blank, noise or unrecognizable. Exact sign spelling is not required for grade 2. A missing required measurement with no failure would be null; an observed failure takes precedence. There is no measured null or matched comparison; no decision rides on this smoke test.

GPU: NVIDIA RTX 3090, capacity 25,289,555,968 bytes. Upstream code commit `cf74be36efe522bdf49adc3326fe233190731812`; checkpoint revision `48c66dceebe76fbfa588072547d5360f8029ee29`, file SHA-256 `93ed4b40ac245922bb59159e8643f5444f8b028473e671227ded848eba27b694`; prompt SHA-256 `5b204ec6702382769ac363a4786e149f6cce05a8ff0538780924395107652514`. Workflow repository commit `d47a7033f625754bf24aaa71ae1ff9aa5dd7730b`; runtime image digest `sha256:24df6f8dda9c52a6f91a95bc1b494cc6e43f89426da41bb37e899b462e6f644e`; PyTorch 2.7.1+cu126. The separate [provenance record](files/2026-12-08-jeveration-smoke/provenance.json) records component hashes; the raw harness file itself retains nulls for provenance not captured inside the harness.

## Results

Worst warm median: **106.36 ms**, approximately 1.36 times the authors' 78 ms figure and below 780 ms. The hook records one backbone traversal for each of 40 measured invocations. All eight images are nonconstant 512×512 RGB. Output 02 lacks recognizable bakery context and is grade 1; its lettering is also illegible, though exact text is not required. Seven outputs grade 2.

| Image and prompt | Median ms | Grade | Observation |
|---|---:|---:|---|
| 00 Red teapot | 103.95 | 2 | Teapot by a window; anomalous second spout/handle. |
| 01 Rainy street and bicycle | 103.26 | 2 | Yellow bicycle, rainy street and reflections. |
| 02 Bakery sign | 105.30 | 1 | Door and sign-like graphic, no recognizable bakery context; lettering does not read OPEN. |
| 03 Watercolor fox | 106.36 | 2 | Fox in autumn woodland, painted style. |
| 04 Wristwatch | 102.73 | 2 | Silver watch on blue fabric; distorted dial lettering. |
| 05 Astronaut gardening | 104.41 | 2 | Patched astronaut tending plants on reddish terrain. |
| 06 Colored shapes | 102.68 | 2 | Blue cube, red sphere and yellow pointed form; cone is faceted. |
| 07 Mountain river | 106.00 | 2 | Winding river through mountains at sunrise. |

![00: Red teapot on wooden table by a window](files/2026-12-08-jeveration-smoke/00.png)

![01: Yellow bicycle on rainy city street](files/2026-12-08-jeveration-smoke/01.png)

![02: Green door with a distorted sign and no recognizable bakery](files/2026-12-08-jeveration-smoke/02.png)

![03: Fox in an autumn forest](files/2026-12-08-jeveration-smoke/03.png)

![04: Silver wristwatch on blue fabric](files/2026-12-08-jeveration-smoke/04.png)

![05: Astronaut tending tomato plants](files/2026-12-08-jeveration-smoke/05.png)

![06: Blue cube, red sphere and yellow pointed shape](files/2026-12-08-jeveration-smoke/06.png)

![07: River through green mountains](files/2026-12-08-jeveration-smoke/07.png)

The [raw results](files/2026-12-08-jeveration-smoke/results.json) retain original null grades and verdict; [separate visual grades](files/2026-12-08-jeveration-smoke/grades.json) record the assessment. All 40 individual timings are in the raw file.

## What the result means

One backbone traversal and the registered latency band are observed on this path, but the combined hypothesis is **not supported** because it fails the visual criterion. This does not refute the H200 timing or establish the advertised Janus speedup. Image-to-image and the Janus-Pro-7B reference are not run, not failures.

## What this does not settle

An RTX 3090 is not an H200, and timing boundaries may differ from the published figure. Eight prompts and one retained sample each cannot establish general image quality or reliability. Grades are subjective, assessed by one agent. Repeat runs can vary slightly because one kernel retains autotuning. Dense prediction, image-to-image, and a same-hardware Janus comparison are unmeasured.

## Cost

The task was filed on 8 December 2026; exact calendar time from the original ask is not established in the available record. The worst warm median is 106.36 ms per 512×512 image, excluding startup and saving; this is not end-to-end job time. Peak PyTorch allocation is 15,247,855,104 bytes and reserved is 15,357,444,096 bytes against 25,289,555,968 bytes capacity. These are not total device memory usage. The first warmup takes 10.37 seconds. Build and failed-attempt costs are not established here.

## Files

- [Download the Concourse pipeline](files/2026-12-08-jeveration-smoke/pipeline.yml) and [Python inference harness](files/2026-12-08-jeveration-smoke/run_harness.py); this is not a ComfyUI graph and requires pinned model inputs and the lab environment.
- [Protocol](files/2026-12-08-jeveration-smoke/protocol.yml), [timings and runtime counts](files/2026-12-08-jeveration-smoke/results.json), [visual grades](files/2026-12-08-jeveration-smoke/grades.json), and [run log](files/2026-12-08-jeveration-smoke/run.log).
- [Input manifest](files/2026-12-08-jeveration-smoke/manifest.json) and [environment packages](files/2026-12-08-jeveration-smoke/pip-freeze.txt).
