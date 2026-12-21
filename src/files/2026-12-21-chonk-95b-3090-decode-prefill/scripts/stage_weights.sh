#!/bin/sh
# Stage the two pinned GGUFs into the task output volume `blob/`, verify exact
# sizes + sha256 from the HF repo listing, and refuse to start without disk
# headroom. Runs on the GPU worker (untagged) BEFORE gpu-lock is acquired so
# the blob volume lands on the same worker disk the GPU task can mount.
set -eu

: "${TARGET_URL:?TARGET_URL required}"
: "${TARGET_SHA256:?TARGET_SHA256 required}"
: "${TARGET_BYTES:?TARGET_BYTES required}"
: "${DRAFT_URL:?DRAFT_URL required}"
: "${DRAFT_SHA256:?DRAFT_SHA256 required}"
: "${DRAFT_BYTES:?DRAFT_BYTES required}"
MIN_FREE_AFTER_BYTES=${MIN_FREE_AFTER_BYTES:-21474836480}

mkdir -p blob

free_now=$(df -Pk blob | awk 'NR==2{print $4 * 1024}')
need=$((TARGET_BYTES + DRAFT_BYTES + MIN_FREE_AFTER_BYTES))
echo "disk_free_bytes_before=$free_now need_bytes=$need (target=$TARGET_BYTES draft=$DRAFT_BYTES min_free_after=$MIN_FREE_AFTER_BYTES)"
if [ "$free_now" -lt "$need" ]; then
  echo "ABORT: insufficient disk headroom on worker volume"
  exit 3
fi

fetch_one() {
  url=$1
  out=$2
  ebytes=$3
  esha=$4
  if [ -f "$out" ]; then
    cur=$(wc -c < "$out")
    if [ "$cur" -gt "$ebytes" ]; then
      rm -f "$out"
    elif [ "$cur" = "$ebytes" ]; then
      sha=$(sha256sum "$out" | cut -d' ' -f1)
      if [ "$sha" = "$esha" ]; then
        echo "already present and verified: $out"
        return 0
      fi
    fi
  fi
  i=1
  while [ "$i" -le 20 ]; do
    echo "fetch attempt=$i out=$out"
    if curl -fSL -C - --connect-timeout 30 --retry 5 --retry-delay 10 \
        --retry-all-errors --speed-time 120 --speed-limit 1024 \
        -o "$out" "$url"; then
      break
    fi
    echo "fetch attempt=$i failed; retrying after pause"
    sleep 10
    if [ -f "$out" ] && [ "$(wc -c < "$out")" = "$ebytes" ]; then
      break
    fi
    i=$((i + 1))
  done
  sz=$(wc -c < "$out" 2>/dev/null || echo 0)
  sha=$(sha256sum "$out" | cut -d' ' -f1)
  echo "downloaded size=$sz sha256=$sha expected_bytes=$ebytes expected_sha256=$esha"
  if [ "$sz" != "$ebytes" ] || [ "$sha" != "$esha" ]; then
    echo "ABORT: size/hash mismatch for $out"
    exit 4
  fi
}

t0=$(date -u +%Y-%m-%dT%H:%M:%SZ)
fetch_one "$TARGET_URL" blob/NemoChonk-Nano-95B-A7B-Preview-Q8_0-MXFP4.gguf "$TARGET_BYTES" "$TARGET_SHA256"
fetch_one "$DRAFT_URL" blob/mtp-NemoChonk-Nano-Q3Kout-Q2Kexp.gguf "$DRAFT_BYTES" "$DRAFT_SHA256"
t1=$(date -u +%Y-%m-%dT%H:%M:%SZ)
free_after=$(df -Pk blob | awk 'NR==2{print $4 * 1024}')

cat > blob/manifest.json <<EOF
{
  "hf_repo": "V3sr/NemoChonk-Nano-95B-A7B-chonk-GGUF",
  "hf_repo_head": "649a2530021bdb01180685b5c223af1cac309688",
  "fetched_start": "$t0",
  "fetched_end": "$t1",
  "disk_free_bytes_before": $free_now,
  "disk_free_bytes_after": $free_after,
  "files": [
    {"name": "NemoChonk-Nano-95B-A7B-Preview-Q8_0-MXFP4.gguf", "bytes": $TARGET_BYTES, "sha256": "$TARGET_SHA256", "url": "$TARGET_URL"},
    {"name": "mtp-NemoChonk-Nano-Q3Kout-Q2Kexp.gguf", "bytes": $DRAFT_BYTES, "sha256": "$DRAFT_SHA256", "url": "$DRAFT_URL"}
  ]
}
EOF
cat blob/manifest.json
echo "disk_free_bytes_after=$free_after"
echo "staged OK"
