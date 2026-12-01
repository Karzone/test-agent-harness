#!/bin/sh
# Side check: the 13 cases of the earlier study, on the fixed harness only.
cd "$(dirname "$0")/.."
for p in markdig fluentvalidation; do
  TAH_BASE_URL=http://127.0.0.1:8767/v1 python3 -u tools/replay.py secondary/config/$p.json secondary/$p /home/user/tah-after/tah.dll secondary/usage-after.jsonl after --propose-changes >> secondary/replay-$p.log 2>&1
done
echo "secondary finished" >> secondary/replay-fluentvalidation.log
