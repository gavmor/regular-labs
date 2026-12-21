#!/bin/sh
# Matched chonk-vs-stock benchmark on the host GPU. Weights read-only from DataLinux; launcher RAM check enforced.
set -eu
OUT=${OUT:-/home/user/.hermes/cache/scratch/chonk-bench-out}
SCHEDULE=${SCHEDULE:-chonk:16384,stock:16384,stock:16384,chonk:16384,chonk:32768,stock:32768}
REPS=${REPS:-3}
mkdir -p "$OUT"
REPO=/home/user/code/genops-pipelines/.worktrees/t_997819b9
exec docker run --rm --gpus all --name chonk-bench \
  --entrypoint python3 \
  -e CHONK_ENFORCE_RAM_CHECK=1 \
  -v /mnt/DataLinux/data/chonk-95b/blob:/blob:ro \
  -v /home/user/code/regular-labs/src:/corpus:ro \
  -v "$OUT":/out \
  -v "$REPO":/repo:ro \
  127.0.0.1:5000/chonk-95b:smoke \
  -u /repo/experiments/chonk-95b/ci/bench_driver.py \
  --blob /blob --out /out --corpus-dir /corpus --schedule "$SCHEDULE" --reps "$REPS"
