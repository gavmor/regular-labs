# Strata versus Ollama on Qwen4: the target cannot be tested with the pinned prebuilt

*Status: not testable. Target preparation fails before the comparison; there is no measured speed ratio.*

**Corrected.** The packing failure below comes from this lab's merged copy of the file: `llama-gguf-split --merge` rewrote every tensor to rank 4, and Strata's packer correctly rejects that padding. Packing from Unsloth's original shards succeeds; [the measured comparison is here](2026-12-25-strata-vs-ollama-qwen4-3090.html).

## The question

Does upstream Strata decode the same Qwen4-35B-A3B model faster than Ollama on the lab's RTX 3090 without worsening tool calls? The question follows a [JetBrains Junie Local post](https://blog.jetbrains.com/junie/2026/12/qwen4-35b-junie-local/). Its figures are vendor-run on a Strata fork against the vendor's earlier llama.cpp build, not Ollama; they are not comparable with this planned test.

## Method

The registered comparison uses one Unsloth UD-Q4_K_M GGUF for three arms: A, Ollama; B, upstream Strata without the drafter; C, Strata with DFlash2. Strata is pinned to [v0.2.42, commit `64056e7d70b1a39ab2a69bb5bb33896e881a7bfd`](https://github.com/Niko1221/Strata/commit/64056e7d70b1a39ab2a69bb5bb33896e881a7bfd). The design calls for ABBA repeats with fresh server loads, separate first and later requests, and fixed coding prompts at 8,000, 32,000 and 64,000 tokens, plus an omp task replay. These are planned lengths, not measured prompt counts. The target matrix has N=0.

The registered decision rule treats B/A or C/A decode of at least 1.5× as grounds for a second serving path only if malformed tool calls are no worse. A 1.1× to 1.5× result is reported without a switch recommendation; a difference inside the same-arm load-to-load repeatability floor is null. The rule does not specify all other outcomes; its explicit ≥1.5× condition takes precedence at that boundary. The floor itself requires repeated loads and is unmeasured here.

## Results

| Planned target measurement | Result |
| --- | --- |
| Ollama A | Not run |
| Strata B and C | Not testable on target: preparation failed |
| Decode and prefill rates, B/A and C/A ratios | Not measured |
| Ratio uncertainty and load-to-load repeatability floor | Not measured |
| Omp elapsed time and malformed/rejected tool-call rates | Not measured |
| Peak GPU and host memory | Not measured |

The target's expert packing fails before serving with `layer 0: an expert tensor is not [*, *, 256] of whole blocks` ([build 9](https://tower-1.tail4e3622.ts.net:8443/teams/main/pipelines/strata-prebuilt-serve/jobs/serve-and-measure/builds/9)). The different IQ1_S smoke [build 8](https://tower-1.tail4e3622.ts.net:8443/teams/main/pipelines/strata-prebuilt-serve/jobs/serve-and-measure/builds/8) succeeds and its engine log reports that the drafter loads. That does not establish target compatibility. Its baseline is labelled `spec 2`, so it does not establish plain-decode speed either.

There are no benchmark numbers for any of the planned prompt lengths: no server-counted fixtures or real omp replay were produced. Missing values are not zero. The committed [analysis](files/2026-12-25-strata-ollama-qwen4-not-testable/analysis.json) contains no target measurements; there is no figure to plot and no MiB-to-GiB conversion or ratio against the floor to calculate.

## What it means

The applicable scoped outcome is **not testable, no ratio**. This is not a measured null and none of the registered measured-result branches can be applied. The experiment supports neither a performance conclusion nor a recommendation to add a second serving path. The original matrix and prompt-fixture acceptance were waived after the target preparation failure; arm A was not run.

## What this does not settle

This result does not establish that Strata is slower, that DFlash2 cannot load on the target, or that another release or supported model format would fail. The selected target's store digest is `sha256:80a11c8d4dbf47e431c1e99f27c9b4eb806897a2c66e73c153f4001140bd3ee2`; the analysis records that it was not independently rehashed. The different smoke quant cannot substitute for a matched comparison. An apparent PLE shape incompatibility is a source-inspection concern, not an observed runtime failure: packing stops first.

The two reported builds log preflight GO and GPU-lock acquisition and release. No evidence in the analysis establishes relaxed preflight guards or inference outside Concourse; that is not proof that no other deviations occurred. The approved derived preparation and drafter download differ from the original no-preparation plan. Cleanup logs report no remaining pack entries, but removal of the mounted directory and post-smoke Ollama inference were not independently verified.

## Cost

Calendar time from the first ask is not reliably established by the available record. The ask is dated 24 December 2026 and the scoped result 25 December; exact elapsed time is unmeasured. Compute time per output and peak GPU or host memory against capacity are unavailable because the target benchmark never ran. The target build fails during expert packing; the separate smoke completes on a different quant.

## Files

- [Committed analysis JSON](files/2026-12-25-strata-ollama-qwen4-not-testable/analysis.json), copied from [analysis commit `517bcd7`](https://github.com/gavmor/genops-pipeline/blob/517bcd731039f24d5ce14ebcaf47ee69bc47a39c/reports/strata-ollama-qwen4/analysis.json).
- [Pipeline source snapshot](files/2026-12-25-strata-ollama-qwen4-not-testable/pipeline-source.tar.gz), from commit `da359e891bf678e5b5a49f7afd2126e34532c3dd`; contains Concourse YAML, task scripts and tests. It depends on lab-specific infrastructure and model paths and is not a standalone workflow.
- [Smoke build 8](https://tower-1.tail4e3622.ts.net:8443/teams/main/pipelines/strata-prebuilt-serve/jobs/serve-and-measure/builds/8) and [target build 9](https://tower-1.tail4e3622.ts.net:8443/teams/main/pipelines/strata-prebuilt-serve/jobs/serve-and-measure/builds/9) logs require access to the lab.
