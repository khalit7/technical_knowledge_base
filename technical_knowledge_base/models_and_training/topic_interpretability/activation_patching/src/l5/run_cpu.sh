#!/bin/bash
# run_cpu.sh: fallback when no card is free: l5_patch.py on the CPU for 100 pairs a seed (the page pair first), 3 noise draws.
# 4 threads, nice 15. Outputs ~/kb_data/interp/l5/s<seed>_cpu100.json.
cd "$(dirname "$0")" || exit 1
export IT_WORLD=~/kb_data/interp/world L5_THREADS=4; PY=$IT_WORLD/venv/bin/python; BIG=~/kb_data/interp/l5
for s in ${SEEDS:-0 1 2}; do
  [ -s $BIG/s$s.json ] && continue
  [ -s $BIG/s${s}_cpu100.json ] || nice -n 15 $PY l5_patch.py $IT_WORLD/magpie/runs/magpie_s$s/ckpt_7539.pt $BIG/s${s}_cpu100.json --limit 100 --gn-draws 3
done
