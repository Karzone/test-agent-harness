#!/usr/bin/env bash
# Runs the Ledgerly pilot per model in isolated repo copies, metering each run's API usage.
set -u
XM=${XM:-/tmp/tah-models}; SRC=${SRC:-$(cd "$(dirname "$0")/../../../.." && pwd)}; TOOLS=$(cd "$(dirname "$0")" && pwd)
run_one() {
  local model=$1 n=$2 port=$3 id="$1-run$2"
  local dir=$XM/runs/$id; rm -rf "$dir"; mkdir -p "$dir"
  cp -r "$SRC" "$dir/repo"
  python3 $TOOLS/meter.py $port $dir/usage.jsonl & local mp=$!
  sleep 1
  local t0=$(date +%s)
  ( cd "$dir/repo" && TAH_BASE_URL=http://127.0.0.1:$port/v1 TAH_MODEL=$model pilot/run-pilot.sh --model "$model" ) > "$dir/pilot.log" 2>&1
  echo "{\"model\":\"$model\",\"run\":$n,\"exit\":$?,\"wallSeconds\":$(( $(date +%s)-t0 ))}" > "$dir/wall.json"
  kill $mp
}
round() { local pids=(); local p=19000; while [[ $# -gt 0 ]]; do run_one $1 $2 $p & pids+=($!); p=$((p+1)); shift 2; done; wait "${pids[@]}"; echo "round done $(date)"; }
round claude-opus-5-5 1 claude-haiku-5-5 1
round claude-opus-5-5 2 claude-haiku-5-5 2
round claude-opus-5-5 3 claude-haiku-5-5 3
round claude-sonnet-5-5 1
echo ALL DONE
