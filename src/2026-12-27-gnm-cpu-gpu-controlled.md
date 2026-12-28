# GNM's fixed-ROI GPU inference is faster on one RTX 3090

*Status: complete for this fixed-image experiment. Two preregistered campaigns support a GPU latency saving, with a separate instrumented replication.*

## The question

Does the GNM v4 head landmark model run at least 20% faster on the GPU than CPU for the same image and region of interest, once warmed? This is a fixed-ROI inference question, not a comparison of complete video rendering or tracking accuracy.

## Method

The preregistration (commit `6ba2627`, before the first controlled run) specifies a single 480 × 384 image, EDGE_XXS head model, common CPU-detected ROI, matched runtime and worker, CPU versus LiteRT WebGPU, three discarded warmups and 30 alternating-order pairs per campaign. Two fresh-process campaigns form the primary build; a second build adds per-arm process resource instrumentation and repeats both campaigns. Both Concourse builds acquire the shared GPU lock. GPU delegation reports all 577 nodes delegated; model loading and detection are excluded from timed predictions.

The null is ROI extraction and stacking, timed before each pair. Its 95th minus 5th percentile is a **pre-inference repeatability floor**, not the variability of full inference. Before results, the decision rule requires both campaigns valid, median paired saving at least 20% of CPU median and greater than this null floor for support; both nonpositive savings falsify; everything else is indeterminate. Invalid outputs, shape other than 729 × 2, nonfinite values, or maximum CPU/GPU coordinate difference above 2 pixels invalidate the comparison. The threshold is numerical agreement, not ground-truth accuracy.

## Results

| Build / campaign | CPU median ms | GPU median ms | Median paired saving / CPU median | Null floor ms |
|---|---:|---:|---:|---:|
| Primary 1 | 99.450 | 19.118 | 81.02% | 0.111 |
| Primary 2 | 99.904 | 11.868 | 88.66% | 0.152 |
| Instrumented repeat 1 | 99.692 | 19.085 | 80.34% | 0.093 |
| Instrumented repeat 2 | 99.683 | 18.033 | 83.85% | 0.163 |

![Dot plot showing CPU, GPU and ROI-only null timing measurements for two campaigns in each of two builds; GPU points lie below CPU points on a logarithmic latency axis.](files/2026-12-27-gnm-cpu-gpu-controlled/figure.svg)

Each dot represents one call; black ticks mark medians. Max coordinate difference is 0.000481 pixels in all campaigns. All four pass the equivalence gate and each two-campaign build meets the support rule. The percentage is the median of the **paired differences** divided by the CPU median, not the difference between the two displayed medians.

## What the result means

On this host and one sample, warmed GPU prediction clears the declared 20% threshold by a wide margin. The null floor is much smaller than the observed paired saving but cannot establish total inference repeatability. GPU delegates all nodes; this does not imply that CPU involvement is zero.

A separate [30-second Cat Moth demonstration](files/2026-12-27-gnm-cpu-gpu-controlled/catmoth-puppet-30s.mp4) shows synthetic sources beside a 3D puppet. It combines three distinct ten-second subjects at 5 fps. Expressions are heuristically mapped to blink, vowels and emotions, with relative head rotation but no root translation. It is a qualitative illustration, not an accuracy measurement, a benchmark output, or an ARKit-52 mapping.

## What this does not settle

Thirty repeated calls to one image are not 30 independent images. Two campaigns share one machine, image and model; results do not establish general performance across subjects, hardware, ROI motion or video. Detection, model load, model fitting, rendering and GPU contention are outside the timed inference. A tiny CPU/GPU coordinate difference does not establish landmark accuracy. The avatar demo uses a fixed ROI, heuristic expression conversion and low-frame-rate rendering, without validated motion correspondence. The workflow uses a locally prepared runtime and model cache, NVIDIA drivers and a private lock resource, so it is an executable record rather than a turnkey portable container.

## Cost

The task card was created 2026-12-27 17:06:43 PST; by 17:20 PST the calendar span is about 13 minutes (not just GPU time). Primary campaign processes take 8.39 and 7.45 seconds for 30 paired measurements each, including initialization and warmups, approximately 0.28 and 0.25 seconds per pair; these are not video render times. The instrumented repeats take 8.02 and 7.48 seconds. Peak process RSS is 635,876 KiB across the four; total device memory is sampled at 460 MiB before and 592 MiB after out of 24,576 MiB, not a peak-VRAM measurement. The separately rendered 30-second demo has no verified render-time or peak-memory record here. Earlier exploratory runs are not part of this controlled result.

## Files

- [Preregistered experiment](files/2026-12-27-gnm-cpu-gpu-controlled/experiment-preregistered.py), [instrumented experiment](files/2026-12-27-gnm-cpu-gpu-controlled/experiment.py), and [Concourse workflow](files/2026-12-27-gnm-cpu-gpu-controlled/controlled-pipeline.yml). Build 1 uses the preregistered script; build 2 uses the instrumented script. Runtime and model paths, private lock and driver bindings need adaptation.
- [Primary raw log](files/2026-12-27-gnm-cpu-gpu-controlled/controlled-build-1.log), [instrumented raw log](files/2026-12-27-gnm-cpu-gpu-controlled/controlled-build-2.log), and [independent validator](files/2026-12-27-gnm-cpu-gpu-controlled/validate-controlled.py): run `python3 validate-controlled.py controlled-build-1.log controlled-build-2.log`.
- [Figure data](files/2026-12-27-gnm-cpu-gpu-controlled/observations.json) and [Vega-Lite specification](files/2026-12-27-gnm-cpu-gpu-controlled/figure.vl.json); the spec embeds the same observations for offline rendering.
- [Demo provenance and license notes](files/2026-12-27-gnm-cpu-gpu-controlled/catmoth-README.md), [source provenance](files/2026-12-27-gnm-cpu-gpu-controlled/puppet-pose-README.md), [avatar renderer](files/2026-12-27-gnm-cpu-gpu-controlled/catmoth-render.py), [pose extraction](files/2026-12-27-gnm-cpu-gpu-controlled/puppet-pose-video.py), and [environment freeze](files/2026-12-27-gnm-cpu-gpu-controlled/requirements.freeze.txt). Cat Moth is attributed to Polygonal Mind / Open Source Avatars, CC0 1.0; synthetic sample footage is from Google's GNM sample data, Apache 2.0. The original VRM, source clips, intermediate pose arrays and model weights are external inputs, not bundled; see provenance notes for retrieval and hashes.
