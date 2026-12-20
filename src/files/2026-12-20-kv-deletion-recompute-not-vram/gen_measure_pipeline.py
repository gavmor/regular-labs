#!/usr/bin/env python3
"""Deterministic generator for concourse/kv-reuse-measure-pipeline.yml.

Two jobs (measure-8k, measure-16k), each with the same shape: CPU prep
(pilot-gate/fixtures/plan) -> stage pinned model -> CPU tokenizer gate ->
9 sequential one-arm GPU steps, each acquiring/releasing gpu-lock around one
bounded GPU task and egressing/verifying its own raw bundle -> CPU aggregate
analysis -> summary S3 put/read-back -> final gate check.

No in_parallel inside ensure; gpu-lock release is the first sequential step in
each arm's ensure. Case 16k is triggered manually only after the 8k measurement
build succeeds and its gate/artifacts verify.
"""
import argparse
import sys
from pathlib import Path

CASES = {
    "8k": {"n_ctx": 8192, "fixture_var": "kvreuse_fixture_8k_sha256",
           "manifest_var": "kvreuse_manifest_8k_sha256"},
    "16k": {"n_ctx": 16384, "fixture_var": "kvreuse_fixture_16k_sha256",
            "manifest_var": "kvreuse_manifest_16k_sha256"},
}
ORDERS = [["A", "B", "C"], ["B", "C", "A"], ["C", "A", "B"]]
# CPU-only reanalysis jobs: each pins the original per-arm raw egress manifest
# from its measurement build; fetched S3 objects are sha256-verified against it.
REANALYZE_CASES = {
    "8k": {"manifest": "experiments/kv-reuse/results/raw-egress-8k-build7417648.json"},
}
REL_IMAGE = [
    "image_resource:",
    "  type: registry-image",
    "  source:",
    "    repository: ((lab_registry))/kvdel-llama",
    "    insecure: true",
    "  version:",
    "    digest: ((kvreuse_image_digest))",
]


def image(indent="          "):
    return "\n".join(indent + line for line in REL_IMAGE)


def reanalyze_resources():
    out = []
    for case in sorted(REANALYZE_CASES):
        for rep_idx, order in enumerate(ORDERS, start=1):
            for arm in order:
                key = f"arm-{case}-r{rep_idx}-{arm.lower()}"
                out.append(f"""  - name: measure-raw-{key}
    type: s3
    icon: archive-outline
    source:
      endpoint: ((minio_endpoint))
      bucket: ((minio_bucket))
      regexp: kvdel-reuse/measure/raw/kvdel-reuse-measure-raw-{case}-r{rep_idx}-{arm}-(.*)\\.tar\\.gz
      access_key_id: ((minio_access_key))
      secret_access_key: ((minio_secret_key))
      region_name: us-east-1
      disable_ssl: true""")
    return "\n".join(out)


def reanalyze_job(case):
    manifest = REANALYZE_CASES[case]["manifest"]
    n_ctx = CASES[case]["n_ctx"]
    keys = [f"arm-{case}-r{rep_idx}-{arm.lower()}"
            for rep_idx, order in enumerate(ORDERS, start=1) for arm in order]
    gets = "\n".join(f"""      - get: measure-raw-{k}
        trigger: false""" for k in keys)
    task_inputs = "\n".join(f"            - name: measure-raw-{k}" for k in keys)
    return f"""  - name: reanalyze-{case}
    plan:
      - get: repo
        trigger: false
{gets}
      - task: reanalyze
        timeout: 30m
        params:
          CASE: "{case}"
          N_CTX: "{n_ctx}"
          ROUNDS: "3"
          RAW_EGRESS_MANIFEST: "{manifest}"
        config:
          platform: linux
{image("          ")}
          inputs:
            - name: repo
{task_inputs}
          outputs:
            - name: summary-bundle
            - name: summary-meta
            - name: gate-out
            - name: raw-verify
          run:
            path: bash
            args:
              - repo/experiments/kv-reuse/ci/reanalyze_measure_from_raw.sh

      - put: measure-summary-artifacts
        attempts: 3
        params:
          file: summary-bundle/kvdel-reuse-measure-summary-*.tar.gz

      - task: verify-summary-egress
        timeout: 10m
        params:
          OUT_DIR: verify-summary-egress
        input_mapping:
          meta: summary-meta
          resource: measure-summary-artifacts
        config:
          platform: linux
{image("          ")}
          inputs:
            - name: repo
            - name: meta
            - name: resource
          outputs:
            - name: verify-summary-egress
          run:
            path: bash
            args:
              - repo/experiments/kv-reuse/ci/verify_egress.sh

      - task: gate-check
        timeout: 5m
        input_mapping:
          gate: gate-out
          summary-egress: verify-summary-egress
        config:
          platform: linux
{image("          ")}
          inputs:
            - name: repo
            - name: gate
            - name: summary-egress
            - name: raw-verify
          run:
            path: python3
            args:
              - repo/experiments/kv-reuse/ci/measure_gate_check.py
              - --gate
              - gate/measure_gate.json
              - --summary-egress
              - summary-egress/verify.json
              - --raw-verify-glob
              - "raw-verify/verify-arm-{case}-r*/verify.json"
              - --expected-raw
              - "9"
"""


def arm_groups(case, n_ctx, fx_var, mf_var):
    out = []
    for rep_idx, order in enumerate(ORDERS, start=1):
        for pos, arm in enumerate(order):
            key = f"arm-{case}-r{rep_idx}-{arm.lower()}"
            task = f"run-{key}"
            bundle = f"bundle-{case}-r{rep_idx}-{arm.lower()}"
            meta = f"meta-{case}-r{rep_idx}-{arm.lower()}"
            vdir = f"verify-{key}"
            out.append(f"""      - put: gpu-lock
        params: {{ acquire: true }}
      - do:
          - task: {task}
            timeout: ((kvreuse_measure_gpu_timeout))
            params:
              NVIDIA_VISIBLE_DEVICES: all
              NVIDIA_DRIVER_CAPABILITIES: all
              OUT_NAME: {key}
              CASE: "{case}"
              ARM: "{arm}"
              REP: "{rep_idx}"
              ORDER_POS: "{pos}"
              N_CTX: "{n_ctx}"
              ROUNDS: "3"
              MIN_FREE_VRAM_MIB: ((kvreuse_measure_min_free_vram_mib))
              PEAK_FREE_REQUIRED_MIB: ((kvreuse_measure_peak_free_required_mib))
              EXPECT_MODEL_SHA256: ((kvreuse_model_sha256))
              EXPECT_MODEL_BYTES: "((kvreuse_model_bytes))"
              EXPECT_FIXTURE_SHA256: (({fx_var}))
              EXPECT_MANIFEST_SHA256: (({mf_var}))
              EXPECT_PILOT_GATE_SHA256: ((kvreuse_pilot_gate_sha256))
            config:
              platform: linux
{image("              ")}
              inputs:
                - name: repo
                - name: kvreuse-prep
                - name: kvreuse-gate
                - name: blob
              outputs:
                - name: {key}
              run:
                path: bash
                args:
                  - repo/experiments/kv-reuse/ci/run_measure_arm.sh
            ensure:
              do:
                - put: gpu-lock
                  params: {{ release: gpu-lock }}
                - task: package-{key}
                  timeout: 10m
                  params:
                    ARM_KEY: {key}
                    CASE: "{case}"
                    ARM: "{arm}"
                    REP: "{rep_idx}"
                    BUNDLE_DIR: {bundle}
                    META_DIR: {meta}
                  config:
                    platform: linux
{image("                    ")}
                    inputs:
                      - name: repo
                      - name: {key}
                        optional: true
                      - name: kvreuse-prep
                        optional: true
                      - name: kvreuse-gate
                        optional: true
                    outputs:
                      - name: {bundle}
                      - name: {meta}
                    run:
                      path: bash
                      args:
                        - repo/experiments/kv-reuse/ci/package_measure_arm.sh
                - put: measure-raw-artifacts
                  attempts: 3
                  params:
                    file: {bundle}/kvdel-reuse-measure-raw-*.tar.gz
                - task: {vdir}
                  timeout: 10m
                  params:
                    OUT_DIR: {vdir}
                  input_mapping:
                    meta: {meta}
                    resource: measure-raw-artifacts
                  config:
                    platform: linux
{image("                    ")}
                    inputs:
                      - name: repo
                      - name: meta
                      - name: resource
                    outputs:
                      - name: {vdir}
                    run:
                      path: bash
                      args:
                        - repo/experiments/kv-reuse/ci/verify_egress.sh""")
    return "\n".join(out)


def job(case):
    meta = CASES[case]
    n_ctx = meta["n_ctx"]
    fx_var, mf_var = meta["fixture_var"], meta["manifest_var"]
    arm_keys = []
    vdirs = []
    for rep_idx, order in enumerate(ORDERS, start=1):
        for arm in order:
            arm_keys.append(f"arm-{case}-r{rep_idx}-{arm.lower()}")
            vdirs.append(f"verify-arm-{case}-r{rep_idx}-{arm.lower()}")
    analyze_inputs = "\n".join(
        [f"            - name: {k}\n              optional: true" for k in arm_keys + vdirs])
    gate_inputs = "\n".join([f"            - name: {v}" for v in vdirs])
    return f"""  - name: measure-{case}
    serial_groups: [gpu]
    plan:
      - get: repo
        trigger: false

      # 1. CPU prep, untagged => GPU worker, no lock: verify passing pilot gate,
      #    frozen fixtures 3-round bounds, tokenizer pin, write predeclared plan.
      - task: prep
        timeout: 15m
        params:
          EXPECT_FIXTURE_8K_SHA256: ((kvreuse_fixture_8k_sha256))
          EXPECT_MANIFEST_8K_SHA256: ((kvreuse_manifest_8k_sha256))
          EXPECT_FIXTURE_16K_SHA256: ((kvreuse_fixture_16k_sha256))
          EXPECT_MANIFEST_16K_SHA256: ((kvreuse_manifest_16k_sha256))
          EXPECT_TOKENIZER_SHA256: ((kvreuse_tokenizer_sha256))
          EXPECT_MODEL_SHA256: ((kvreuse_model_sha256))
          EXPECT_MODEL_BYTES: "((kvreuse_model_bytes))"
          EXPECT_IMAGE_DIGEST: ((kvreuse_image_digest))
          EXPECT_PILOT_GATE_SHA256: ((kvreuse_pilot_gate_sha256))
          TOKENIZER_URL: ((kvreuse_tokenizer_url))
          MIN_FREE_VRAM_MIB: ((kvreuse_measure_min_free_vram_mib))
          PEAK_FREE_REQUIRED_MIB: ((kvreuse_measure_peak_free_required_mib))
          GPU_TASK_TIMEOUT_SECONDS: "600"
        config:
          platform: linux
{image("          ")}
          inputs:
            - name: repo
          outputs:
            - name: kvreuse-prep
          run:
            path: bash
            args:
              - repo/experiments/kv-reuse/ci/prep_measure.sh

      # 2. Stage pinned 17.67 GB model once on GPU worker's root-backed volume
      #    (CPU only, verifies size+SHA-256, no lock).
      - task: stage-model
        file: repo/concourse/tasks/stage-pinned-blob/stage.yml
        timeout: 30m
        params:
          BLOB_URL: ((kvreuse_model_url))
          EXPECT_SHA256: ((kvreuse_model_sha256))
          EXPECT_BYTES: ((kvreuse_model_bytes))
          MIN_FREE_AFTER_BYTES: ((kvreuse_stage_min_free_after_bytes))

      # 3. CPU-only per-ID tokenizer compatibility gate (vocab-only load, no GPU,
      #    no lock). Fails closed before any GPU work.
      - task: tokenizer-gate
        timeout: 15m
        params:
          EXPECT_MODEL_SHA256: ((kvreuse_model_sha256))
        config:
          platform: linux
{image("          ")}
          inputs:
            - name: repo
            - name: kvreuse-prep
            - name: blob
          outputs:
            - name: kvreuse-gate
          run:
            path: bash
            args:
              - repo/experiments/kv-reuse/ci/tokenizer_gate.sh

      # 4. 9 sequential one-arm GPU tasks: balanced orders ABC/BCA/CAB, 3 rounds
      #    each. Each arm acquires the lock, runs one fresh-process arm, and in
      #    its sequential ensure releases the lock FIRST then packages, puts and
      #    verifies that arm's raw bundle. A failed arm stops the job (stop gate).
{arm_groups(case, n_ctx, fx_var, mf_var)}

      # 5. CPU-only aggregate analysis of all 9 arms of this case, after lock
      #    release and raw egress read-backs.
      - task: analyze
        timeout: 30m
        params:
          CASE: "{case}"
          N_CTX: "{n_ctx}"
          ROUNDS: "3"
        config:
          platform: linux
{image("          ")}
          inputs:
            - name: repo
            - name: kvreuse-prep
            - name: kvreuse-gate
{analyze_inputs}
          outputs:
            - name: summary-bundle
            - name: summary-meta
            - name: gate-out
          run:
            path: bash
            args:
              - repo/experiments/kv-reuse/ci/analyze_measure.sh

      - put: measure-summary-artifacts
        attempts: 3
        params:
          file: summary-bundle/kvdel-reuse-measure-summary-*.tar.gz

      - task: verify-summary-egress
        timeout: 10m
        params:
          OUT_DIR: verify-summary-egress
        input_mapping:
          meta: summary-meta
          resource: measure-summary-artifacts
        config:
          platform: linux
{image("          ")}
          inputs:
            - name: repo
            - name: meta
            - name: resource
          outputs:
            - name: verify-summary-egress
          run:
            path: bash
            args:
              - repo/experiments/kv-reuse/ci/verify_egress.sh

      - task: gate-check
        timeout: 5m
        input_mapping:
          gate: gate-out
          summary-egress: verify-summary-egress
        config:
          platform: linux
{image("          ")}
          inputs:
            - name: repo
            - name: gate
            - name: summary-egress
{gate_inputs}
          run:
            path: python3
            args:
              - repo/experiments/kv-reuse/ci/measure_gate_check.py
              - --gate
              - gate/measure_gate.json
              - --summary-egress
              - summary-egress/verify.json
              - --raw-verify-glob
              - "verify-arm-{case}-r*/verify.json"
              - --expected-raw
              - "9"
"""


def generate():
    header = """# GENERATED FILE — do not edit by hand. Regenerate with:
#   python3 experiments/kv-reuse/ci/gen_measure_pipeline.py --out concourse/kv-reuse-measure-pipeline.yml
#
# Matched repeated KV-reuse measurement pipeline (task t_fc860975).
# Pipeline name: kvdel-reuse-measure
# Protocol: experiments/kv-reuse/PROTOCOL.md
# Jobs:
#   measure-8k  : 3 balanced repetitions (ABC,BCA,CAB) x arms A/B/C x 3 rounds,
#                 one arm per bounded GPU task and gpu-lock hold; raw put+readback
#                 per arm; aggregate analysis + summary put+readback + gate-check.
#   measure-16k : identical shape at n_ctx=16384 with the separate P8K fixture.
#                 Trigger ONLY after measure-8k succeeds and its artifacts verify.
# Every arm ensure releases gpu-lock FIRST and sequentially (never in_parallel).
resources:
  - name: repo
    type: git
    icon: source-repository
    source:
      uri: git@github.com:gavmor/genops-pipeline.git
      branch: ((kvreuse_measure_branch))
      private_key: ((workflow_repo_private_key))

  - name: gpu-lock
    type: pool
    icon: lock
    source:
      uri: git@github.com:gavmor/concourse-locks.git
      branch: main
      pool: gpu
      private_key: ((gpu_lock_repo_private_key))

  - name: measure-raw-artifacts
    type: s3
    icon: archive-outline
    source:
      endpoint: ((minio_endpoint))
      bucket: ((minio_bucket))
      regexp: kvdel-reuse/measure/raw/kvdel-reuse-measure-raw-(.*)\\.tar\\.gz
      access_key_id: ((minio_access_key))
      secret_access_key: ((minio_secret_key))
      region_name: us-east-1
      disable_ssl: true

  - name: measure-summary-artifacts
    type: s3
    icon: archive-outline
    source:
      endpoint: ((minio_endpoint))
      bucket: ((minio_bucket))
      regexp: kvdel-reuse/measure/summary/kvdel-reuse-measure-summary-(.*)\\.tar\\.gz
      access_key_id: ((minio_access_key))
      secret_access_key: ((minio_secret_key))
      region_name: us-east-1
      disable_ssl: true"""

    extra_resources = reanalyze_resources()
    resources_block = header.rstrip("\n")
    jobs_text = "\n".join([job("8k"), job("16k")]
                          + [reanalyze_job(c) for c in sorted(REANALYZE_CASES)])
    return (resources_block + ("\n\n" + extra_resources if extra_resources else "")
            + "\n\njobs:\n" + jobs_text)


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=None)
    p.add_argument("--check", type=Path, default=None)
    a = p.parse_args(argv)
    text = generate()
    if a.check:
        existing = a.check.read_text()
        if existing != text:
            print(f"DRIFT: {a.check} differs from generator output", file=sys.stderr)
            return 1
        print(f"OK: {a.check} matches generator")
        return 0
    if a.out:
        a.out.write_text(text, encoding="utf-8")
        print(f"wrote {a.out} ({len(text)} bytes, {len(text.splitlines())} lines)")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
