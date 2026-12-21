#!/bin/sh
# Stage the pinned chonk weights once onto DataLinux (single copy, read-only mount later).
set -eu
DEST=/mnt/DataLinux/data/chonk-95b
REV=649a2530021bdb01180685b5c223af1cac309688
BASE=https://huggingface.co/V3sr/NemoChonk-Nano-95B-A7B-chonk-GGUF/resolve/$REV
mkdir -p "$DEST"
cd "$DEST"
export TARGET_URL="$BASE/NemoChonk-Nano-95B-A7B-Preview-Q8_0-MXFP4.gguf"
export TARGET_SHA256=e79d2191f53f239f8e136d73a755d0cec24f28c12bf636005b4f5465d9cd474a
export TARGET_BYTES=53382838528
export DRAFT_URL="$BASE/mtp-NemoChonk-Nano-Q3Kout-Q2Kexp.gguf"
export DRAFT_SHA256=62d56f8c3599cdc8299c33f05ce162053ca425027100b1edefb8ef8080f9069e
export DRAFT_BYTES=1928586464
exec sh /home/user/code/genops-pipelines/.worktrees/t_997819b9/experiments/chonk-95b/ci/stage_weights.sh
