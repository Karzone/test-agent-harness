#!/bin/sh
# Replays each project as soon as its mining has finished.
export TAH_BASE_URL=http://127.0.0.1:8765/v1
while pgrep -f "replay.py config" >/dev/null; do sleep 20; done
for p in markdig fluentvalidation humanizer; do
  until grep -qE "^kept|Traceback" logs/mine-$p.log 2>/dev/null; do sleep 20; done
  python3 -u tools/replay.py config/$p.json results/$p /home/user/tah-bin/tah.dll results/usage.jsonl >> logs/replay-$p.log 2>&1
  echo "replay $p finished" >> logs/replay-$p.log
done
