#!/bin/bash
# run_untrained.sh: the untrained control (step 0 of each seed) on the trained seed's pairs: 30 pairs a seed (the page pair first),
# no Gaussian noise. CPU, 4 threads, nice 15. Outputs ~/kb_data/interp/l5/u<seed>.json (pairs from p<seed>.json).
cd "$(dirname "$0")" || exit 1
export IT_WORLD=~/kb_data/interp/world L5_THREADS=4; PY=$IT_WORLD/venv/bin/python; BIG=~/kb_data/interp/l5
for s in 0 1 2; do
  [ -s $BIG/p$s.json ] || nice -n 15 $PY l5_patch.py $IT_WORLD/magpie/runs/magpie_s$s/ckpt_7539.pt $BIG/p$s.json --only-pairs
  [ -s $BIG/u$s.json ] || nice -n 15 $PY l5_patch.py $IT_WORLD/magpie/runs/magpie_s$s/ckpt_0.pt $BIG/u$s.json --pairs $BIG/p$s.json --skip-gn --limit 30
done
