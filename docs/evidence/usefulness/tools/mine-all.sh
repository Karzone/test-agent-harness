#!/bin/sh
# Mines two projects at a time (4 cores). Usage: tools/mine-all.sh p1 p2 ...
cd "$(dirname "$0")/.."
for p in "$@"; do
  mkdir -p results/$p
  python3 -u tools/mine.py config/$p.json results/$p >> results/logs/mine-$p.log 2>&1
done
