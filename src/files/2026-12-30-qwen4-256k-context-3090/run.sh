#!/usr/bin/env bash
# 256K context test: arm B (Q3_K) then arm A (production Q4_K_M), then restore production.
# Production `strata` is always restarted on exit.
set -u
OUT=/mnt/DataLinux/data/strata-256k-run
EXP=/home/user/.hermes/cache/scratch/ctx256
PY=/strata-dist/control/python/bin/python
STRATA=/strata-dist/control/strata.py
mkdir -p "$OUT"

restore() {
  docker rm -f strata-256k >/dev/null 2>&1
  docker stop strata-q3k >/dev/null 2>&1
  docker start strata >/dev/null 2>&1
  echo "restore done $(date -Is)"
}
trap restore EXIT

wait_ready() {  # up to 25 minutes
  for i in $(seq 1 150); do
    curl -s -m3 127.0.0.1:8081/v1/models | grep -q loaded && return 0
    sleep 10
  done
  return 1
}

docker stop strata >/dev/null 2>&1
sleep 5

echo "== arm B: Q3_K 256k $(date -Is)"
docker start strata-q3k >/dev/null
docker exec -w /runstrata strata-q3k $PY $STRATA launch --stop >"$OUT/b-stop.log" 2>&1
sleep 10
docker exec -w /runstrata strata-q3k $PY $STRATA launch \
  --model-path /models/strata-q3k/Qwen4-35B-A3B-GSQ-RCO-Q3_K-00001-of-00002.gguf \
  --custom-label q3k-gsq-rco --data-dir /runstrata/data --context 256k --kv int8 \
  --vision off --drafting dflash2 --tune skip --port 8081 --no-tui --yes >"$OUT/b-launch.log" 2>&1
echo "launch exit=$?"
if wait_ready; then
  curl -s 127.0.0.1:8081/v1/models >"$OUT/b-models.json"
  python3 "$EXP/experiment.py" --arm q3k --out "$OUT/results-q3k.json" >"$OUT/b-run.log" 2>&1
  echo "experiment exit=$?"
else
  echo "arm B server never became ready"
fi
docker exec -w /runstrata strata-q3k $PY $STRATA launch --stop >>"$OUT/b-stop.log" 2>&1
docker stop strata-q3k >/dev/null 2>&1
sleep 15

echo "== arm A: Q4_K_M production profile at 262144 $(date -Is)"
docker run -d --name strata-256k --gpus all --net host \
  -v /mnt/DataLinux/data/models:/models:ro -v "$OUT":/runstrata \
  -v /mnt/DataLinux/data/strata-dist:/strata-dist:ro -w /opt/chonk \
  127.0.0.1:5000/chonk-95b:smoke $PY /strata-dist/control/serve/server.py \
  --engine strata --config /runstrata/profile.json --host 127.0.0.1 --port 8081 --no-api-key >/dev/null
if wait_ready; then
  curl -s 127.0.0.1:8081/v1/models >"$OUT/a-models.json"
  python3 "$EXP/experiment.py" --arm q4km-prod --out "$OUT/results-q4km.json" >"$OUT/a-run.log" 2>&1
  echo "experiment exit=$?"
else
  echo "arm A server never became ready"
  docker logs --tail 20 strata-256k >"$OUT/a-fail.log" 2>&1
fi
docker logs strata-256k >"$OUT/a-server.log" 2>&1
echo "done $(date -Is)"
