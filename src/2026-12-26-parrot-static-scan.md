# Parrot flags 21 items in twelve diffs; static scanning adds about 64 ms per paired run

*Status: complete for this local sample. Two controlled runs compare a Git diff alone with the same diff followed by a static-only Parrot scan.*

## The question

Can static scanning of recent test-related diffs surface useful test-coverage questions, and what elapsed time does it add to a minimal Git-diff baseline?

## Method

The survey selects twelve eligible single-commit diffs with valid static-only JSON and at least one scanned file. The scans use an empty configuration, no cache, and explicit parent-to-child ranges. Review of the flags identifies four defensible test-coverage gaps; issues are filed in three repositories. Other flags are dismissed on review. These are coverage gaps, not established product defects; no mutation testing is performed.

The preregistered benchmark uses the same twelve private diffs. The **null** is Git diff with output discarded; **treatment** is the identical diff followed by Parrot static scanning. Both include subprocess and timing-wrapper startup. Each of two separately invoked runs contains two discarded warmup pairs and six measured pairs per diff: 72 pairs per run. Order alternates and the second run reverses case order. The same host and diffs are reused, so runs are not independent datasets. The null is a minimal baseline, not a full CI pipeline.

The protocol specifies reporting paired deltas and ratios without significance or generalization claims; it does not preregister a quantitative adoption threshold or an indeterminate decision rule. The within-case null repeatability floor, defined here as the median across cases of each case's six-sample max-minus-min range, is 0.124 ms and 0.091 ms in runs 1 and 2 respectively. This descriptive spread is not a confidence interval or an upper bound on noise.

## Results

Medians are across the 72 measured pairs in each run; the delta and ratio are medians of paired differences and ratios, not calculations from the displayed marginal medians.

| Run | Null (ms) | Null + scanner (ms) | Paired delta (ms) | Paired ratio | Null peak RSS median (KiB) | Treatment peak RSS median (KiB) |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 7.546 | 71.284 | 63.741 | 9.463× | 5,340 | 7,606 |
| 2 | 7.519 | 71.250 | 63.718 | 9.478× | 5,328 | 7,572 |

![Measured null and scanner wall times for twelve anonymized diffs in two runs, with a logarithmic millisecond axis](files/2026-12-26-parrot-static-scan/chart.svg)

Each point is one arm of a measured pair; overlapping points are expected. The log axis shows absolute arm times, not paired differences.

## What it means

The scanner produces 21 flags across this sample; human review supports four coverage gaps. A flag is not itself a confirmed defect, and this sample cannot establish precision or recall. Against the small Git-only null, the median paired time increment is approximately 64 ms in both runs. The large ratio reflects the small denominator and is not a predicted full-CI slowdown.

## What this does not settle

The inputs are a convenience sample of private repositories and are not publishable; the anonymized timing data do not enable independent reproduction without authorized access to those diffs and the scanner binary. Anonymous case labels and timing patterns are not guaranteed to be de-identified. The warm, sequential samples share a machine and inputs; they do not measure cold starts, other projects, production CI, mutation testing, false negatives, or detection accuracy. The original preregistration provides no numerical decision threshold, so the measurements do not establish an adoption verdict.

## Cost

A measured null-plus-scan arm takes a median 71.284 ms in run 1 and 71.250 ms in run 2 for one diff, versus 7.546 and 7.519 ms for the null. The highest observed treatment subprocess peak RSS is 11,212 KiB in run 1 and 10,976 KiB in run 2, against 65,765,244 KiB host memory. GNU time's peak is the maximum of the separate subprocess peaks, not concurrent process-tree usage or incremental scanner allocation. Runs execute directly on the host, not through Concourse; no GPU lock is taken. Calendar time from the original ask is unavailable in the supplied record and is not inferred from file timestamps.

## Files

- [Anonymized arm measurements](files/2026-12-26-parrot-static-scan/measurements.json) and [Vega-Lite chart specification](files/2026-12-26-parrot-static-scan/chart.vl.json).
- The private protocol and experiment harness are retained with the original inputs; protocol and script hashes match both saved runs. The public spec embeds its anonymized measurements and can be rendered with Vega-Lite tooling. The private inputs and scanner binary are needed to rerun the experiment.
