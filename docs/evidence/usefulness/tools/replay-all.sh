#!/bin/sh
# Replays each project once its mining has finished: both harness versions at
# once, each through its own token-counting relay (8765 before, 8766 after).
cd "$(dirname "$0")/.."
for p in "$@"; do
  until grep -qE "^kept|Traceback" results/logs/mine-$p.log 2>/dev/null; do sleep 30; done
  TAH_BASE_URL=http://127.0.0.1:8765/v1 python3 -u tools/replay.py config/$p.json results/$p /home/user/tah-before/tah.dll results/usage-before.jsonl before >> results/logs/replay-$p-before.log 2>&1 &
  TAH_BASE_URL=http://127.0.0.1:8766/v1 python3 -u tools/replay.py config/$p.json results/$p /home/user/tah-after/tah.dll results/usage-after.jsonl after --propose-changes >> results/logs/replay-$p-after.log 2>&1 &
  wait
  echo "replay $p finished" >> results/logs/replay-$p-after.log
done
