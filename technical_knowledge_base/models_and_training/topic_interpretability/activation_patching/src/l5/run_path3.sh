#!/bin/bash
# run_path3.sh: l5_path3.py (section 7's stand-ins) on the CPU, 8 threads, nice 15, seeds 0-2 on the page's pairs.
cd "$(dirname "$0")" || exit 1
export IT_WORLD=~/kb_data/interp/world L5_THREADS=8; PY=$IT_WORLD/venv/bin/python
for s in 0 1 2; do nice -n 15 $PY l5_path3.py $IT_WORLD/magpie/runs/magpie_s$s/ckpt_7539.pt ~/kb_data/interp/l5/s$s.json out/path3_s$s.json; done; echo ALL DONE
