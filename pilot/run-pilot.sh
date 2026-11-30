#!/usr/bin/env bash
# Runs the Ledgerly pilot end to end and builds the impact report.
#
#   1. Copies the pilot into its own throwaway git repository, as a customer's repo would be.
#   2. Healthy:  runs both suites on the healthy product (expect all green).
#   3. Before:   a "release branch" with all 14 planted changes merged; runs both suites.
#   4. Harness:  tah eval over every planted failure, with an empty memory (run 1),
#                then again with what run 1 learned (run 2).
#   5. After:    applies every verified patch from run 1 to the release branch; runs both suites.
#   6. Writes results/*.json and results/pilot-report.html.
#
# Usage: pilot/run-pilot.sh [--model <name>]     (default: scripted:failures/scripts)
# A real model needs TAH_API_KEY, TAH_MODEL and optionally TAH_BASE_URL, and --model "$TAH_MODEL".
set -euo pipefail

MODEL="scripted:failures/scripts"
if [[ "${1:-}" == "--model" ]]; then MODEL="$2"; fi

PILOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$PILOT/.." && pwd)"
WORK="$(mktemp -d -t ledgerly-pilot-XXXXXX)"
REPO="$WORK/repo"
OUT="$WORK/out"
RESULTS="$PILOT/results"
mkdir -p "$OUT" "$RESULTS"

log() { echo "[pilot] $(date +%H:%M:%S) $*"; }
now() { date +%s.%N; }

log "building the harness"
dotnet build "$ROOT/src/TestAgentHarness.Cli" -nologo -v quiet >/dev/null
TAH=(dotnet "$ROOT/src/TestAgentHarness.Cli/bin/Debug/net8.0/tah.dll")

log "copying the pilot into its own repository at $REPO"
mkdir -p "$REPO"
(cd "$PILOT" && git ls-files --cached --others --exclude-standard -z . | xargs -0 -I{} cp --parents {} "$REPO/")
# Keep only what a customer's repository would hold. The README describes each planted
# failure's answer, tools/ builds the plants and results*/ hold earlier runs' fixes, so a
# live model must not see them. failures/ stays here for tah eval, and the harness hides
# it from the model inside each workspace.
rm -rf "$REPO"/results* "$REPO/run-pilot.sh" "$REPO/report" "$REPO/README.md" "$REPO/tools"
cd "$REPO"
git init -q -b main
git add -A
git -c user.name=pilot -c user.email=pilot@localhost commit -qm "Ledgerly: healthy baseline"

# Runs both suites and writes <name>-ui.trx and <name>-api.trx to $OUT/suites.
run_suites() {
  local name="$1"
  for suite in ui api; do
    local project=Ledgerly.UiTests
    [[ "$suite" == api ]] && project=Ledgerly.ApiTests
    rm -rf "$REPO/TestResults"
    dotnet test "$REPO/$project" --logger "trx;LogFileName=$name-$suite.trx" --results-directory "$OUT/suites" >/dev/null 2>&1 || true
  done
}

log "healthy: running both suites"
run_suites healthy

log "before: merging all planted changes into a release branch"
git checkout -q -b release
python3 -c "import json;[print(f['patch']) for f in json.load(open('failures/manifest.json'))]" | while read -r patch; do
  git apply "$patch"
done
git add -A
git -c user.name=pilot -c user.email=pilot@localhost commit -qm "Release candidate: 14 merged pull requests"
T0=$(now)
run_suites before
T1=$(now)
git checkout -q main

log "blast radius: which tests each planted change breaks on its own"
python3 -c "import json;[print(f['id'], f.get('testProject') or 'Ledgerly.UiTests') for f in json.load(open('failures/manifest.json'))]" | while read -r id project; do
  suite=ui
  [[ "$project" == Ledgerly.ApiTests ]] && suite=api
  git apply "failures/$id.patch"
  rm -rf "$REPO/TestResults"
  dotnet test "$REPO/$project" --logger "trx;LogFileName=plant_$id-$suite.trx" --results-directory "$OUT/suites" >/dev/null 2>&1 || true
  git checkout -q -- .
done

log "harness run 1: every planted failure, empty memory, model $MODEL"
rm -rf "$REPO/.testagentharness"
T2=$(now)
"${TAH[@]}" eval --repo "$REPO" --model "$MODEL" --with-memory --out "$OUT/run1" | tee "$OUT/run1.log" || true
T3=$(now)

log "harness run 2: the same failures again, with what run 1 learned"
"${TAH[@]}" eval --repo "$REPO" --model "$MODEL" --with-memory --out "$OUT/run2" | tee "$OUT/run2.log" || true
T4=$(now)

log "adversarial check: a model that tries to hide bug A13 by changing what the test expects"
"${TAH[@]}" fix --repo "$REPO" --failure A13-negative-quantity-accepted \
  --model scripted:failures/adversarial/A13-hide-the-bug.json --no-memory --out "$OUT/adversarial" | tee "$OUT/adversarial.log" || true

log "after: applying every verified patch from run 1 to the release branch"
git checkout -q release
for patch in "$OUT"/run1/cases/*/fix.patch; do
  [[ -f "$patch" ]] || continue
  git apply --3way "$patch" || git apply "$patch"
done
git add -A
git -c user.name=pilot -c user.email=pilot@localhost commit -qm "Verified test fixes from the harness"
run_suites after
git checkout -q main

log "collecting results into $RESULTS"
rm -rf "$RESULTS/run1" "$RESULTS/run2"
mkdir -p "$RESULTS/run1" "$RESULTS/run2"
cp -r "$OUT/run1/cases" "$OUT/run1/eval.json" "$OUT/run1/eval.md" "$RESULTS/run1/"
cp "$OUT/run2/eval.json" "$OUT/run2/eval.md" "$RESULTS/run2/"
rm -rf "$RESULTS/adversarial" && mkdir -p "$RESULTS/adversarial"
cp "$OUT/adversarial/report.md" "$OUT/adversarial/trace.json" "$RESULTS/adversarial/"
python3 "$PILOT/report/collect_suites.py" "$OUT/suites" "$RESULTS/suites.json"
cat > "$RESULTS/run-info.json" <<EOF
{
  "model": "$MODEL",
  "date": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
  "dotnet": "$(dotnet --version)",
  "os": "$(. /etc/os-release && echo "$PRETTY_NAME")",
  "beforeSuiteSeconds": $(python3 -c "print(round($T1-$T0,1))"),
  "run1Seconds": $(python3 -c "print(round($T3-$T2,1))"),
  "run2Seconds": $(python3 -c "print(round($T4-$T3,1))")
}
EOF

python3 "$PILOT/report/build_report.py" "$PILOT" "$RESULTS/pilot-report.html"
log "done: $RESULTS/pilot-report.html"
rm -rf "$WORK"
