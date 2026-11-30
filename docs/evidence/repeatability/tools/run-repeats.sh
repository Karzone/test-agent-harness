#!/usr/bin/env bash
# Runs the full Ledgerly pilot N times on a live model and keeps every run's results.
#
#   docs/evidence/repeatability/tools/run-repeats.sh <first> <last>    e.g. 1 8
#
# Each run is an unchanged `pilot/run-pilot.sh --model "$TAH_MODEL"`, with TAH_BASE_URL
# pointed at a local usage-logging proxy so token counts can be reported. After each run
# pilot/results/ is copied to docs/evidence/repeatability/runs/run-NN/ and restored from git.
set -uo pipefail
FIRST="${1:-1}"; LAST="${2:-8}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
EVID="$(cd "$HERE/.." && pwd)"
ROOT="$(cd "$EVID/../../.." && pwd)"
PORT=8787
: "${TAH_MODEL:?}" "${TAH_API_KEY:?}" "${TAH_BASE_URL:?}"

UPSTREAM_BASE_URL="$TAH_BASE_URL" USAGE_LOG="$EVID/runs/.usage-current.jsonl" python3 "$HERE/usage_proxy.py" $PORT &
PROXY=$!
trap 'kill $PROXY 2>/dev/null' EXIT
sleep 1

for i in $(seq "$FIRST" "$LAST"); do
  n=$(printf "%02d" "$i")
  dest="$EVID/runs/run-$n"
  mkdir -p "$dest"
  : > "$EVID/runs/.usage-current.jsonl"
  echo "[repeat] run $n start $(date -u +%H:%M:%S)"
  start=$(date +%s)
  TAH_BASE_URL="http://127.0.0.1:$PORT/v1" "$ROOT/pilot/run-pilot.sh" --model "$TAH_MODEL" > "$dest/pilot.log" 2>&1
  rc=$?
  end=$(date +%s)
  cp -r "$ROOT/pilot/results/." "$dest/"
  rm -f "$dest/pilot-report.html"   # rebuildable from the JSON; keeps the PR small
  mv "$EVID/runs/.usage-current.jsonl" "$dest/usage.jsonl"
  echo "{\"exitCode\": $rc, \"wallSeconds\": $((end-start))}" > "$dest/wall.json"
  (cd "$ROOT" && git checkout -q -- pilot/results && git clean -fdq pilot/results)
  echo "[repeat] run $n done rc=$rc in $((end-start)) s"
done
