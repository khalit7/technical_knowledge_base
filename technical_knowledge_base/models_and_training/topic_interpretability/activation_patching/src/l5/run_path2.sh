#!/bin/bash
# run_path2.sh [DRAWS=page|DRAWS=_draw2 to split the work over two runners]: l5_path2.py on the CPU (4 threads, nice 15) for seeds 0-2, first on the page's pairs, then on the second draw's.
cd "$(dirname "$0")" || exit 1
export IT_WORLD=~/kb_data/interp/world L5_THREADS=4; PY=$IT_WORLD/venv/bin/python; BIG=~/kb_data/interp/l5
for s in 0 1 2; do for d in ${DRAWS:-page _draw2}; do [ $d = page ] && d=""
  [ -s out/path2_s$s$d.json ] && continue
  nice -n 15 $PY l5_path2.py $IT_WORLD/magpie/runs/magpie_s$s/ckpt_7539.pt $BIG/s$s$d.json out/path2_s$s$d.json
done; done; echo ALL DONE
