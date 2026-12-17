#!/usr/bin/env bash
# Run round-2 (post-fix verification) reviews for every cluster, sequentially
# to avoid hammering the review provider with parallel calls.
set -u
cd "$(dirname "$0")/.."
LOG=data/reviews/r2.log
: > "$LOG"
for c in d1_ab d1_cd d2_ab d2_cd d3_ab d3_cd d4_ab d4_cd d5_ab d5_cd; do
  echo "--- $c ---" >> "$LOG"
  python3 scripts/review_round2.py "data/clusters/cluster_$c.json" data/reviews >> "$LOG" 2>&1
  sleep 8
done
echo "R2_ALL_DONE" >> "$LOG"
