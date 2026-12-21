#!/bin/sh
# Every run of lesson 1, one part at a time (each takes and releases the docker lock), about 45 minutes in all.
# Usage (from this folder): nohup sh runs.sh > ~/kb_data/swe/scratch/l1/runs.log 2>&1 &
P=~/kb_data/swe/venv/bin/python
for part in ${@:-nagle conc cpu stream shutdown container capture}; do
  echo "== $part $(date +%T)"; nice -n 10 $P run_lab.py "$part" || echo "!! $part failed"
done
echo "== all done $(date +%T)"
