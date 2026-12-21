#!/bin/sh
# Guarded chonk smoke on the host GPU: weights mounted read-only from DataLinux, launcher RAM check enforced.
set -eu
OUT=/home/user/.hermes/cache/scratch/chonk-smoke-out
mkdir -p "$OUT"
REPO=/home/user/code/genops-pipelines/.worktrees/t_997819b9
exec docker run --rm --gpus all --name chonk-smoke \
  --entrypoint python3 \
  -e CHONK_ENFORCE_RAM_CHECK=1 \
  -e EXPECT_TARGET_SHA256=e79d2191f53f239f8e136d73a755d0cec24f28c12bf636005b4f5465d9cd474a \
  -e EXPECT_TARGET_BYTES=53382838528 \
  -e EXPECT_DRAFT_SHA256=62d56f8c3599cdc8299c33f05ce162053ca425027100b1edefb8ef8080f9069e \
  -e EXPECT_DRAFT_BYTES=1928586464 \
  -v /mnt/DataLinux/data/chonk-95b/blob:/blob:ro \
  -v "$OUT":/out \
  -v "$REPO":/repo:ro \
  127.0.0.1:5000/chonk-95b:smoke \
  -u /repo/experiments/chonk-95b/ci/smoke_driver.py \
  --blob /blob --out /out --chonk-dir /opt/chonk --chonk-bin /opt/chonk/bin --stock-bin /opt/stock/bin --n-predict 128
