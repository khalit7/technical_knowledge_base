#!/bin/sh
# run_all.sh: every canonical run, one after another (world README, "Rerun everything"). Each run script takes the docker
# lock itself (owner swe-world), starts its stack, stops it with down -v, and releases the lock; the guest run uses no
# Docker (llama.cpp on 4 CPU cores, no GPU). CPU only throughout. About 90 minutes in all; run it detached:
#   nohup sh run_all.sh > ~/kb_data/swe/world_big/run_all.log 2>&1 &
#   sh run_all.sh knee cache            # only some runs
# Then: $P build_numbers.py && $P check_world.py
cd "$(dirname "$0")/harness"
P=${P:-$HOME/kb_data/swe/venv/bin/python}
export KB_SCRATCH=${KB_SCRATCH:-$HOME/kb_data/swe/scratch}
runs=${*:-"request knee replica cache faults observe etcd kafka guest"}
failed=""
for r in $runs; do
  echo "=== $r $(date +%H:%M:%S)"
  sh "$HOME/tech_knowledge_base/.claude/skills/explainer-page/scripts/guard.sh"
  nice -n 5 $P r_$r.py || { echo "FAILED $r"; failed="$failed $r"; }
done
echo "=== done $(date +%H:%M:%S) failed:${failed:- none}"
