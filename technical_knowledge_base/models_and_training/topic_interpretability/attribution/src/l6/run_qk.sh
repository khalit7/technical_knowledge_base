#!/bin/bash
# run_qk.sh: rerun only AtP*'s QK fix (fixed 2027-01-02 to count every query row) for seeds 0 to 2 on the CPU (8 threads),
# reading the pairs from ~/kb_data/interp/l6/s<k>.pt and writing s<k>_qk.pt beside it.
cd "$(dirname "$0")" || exit 1
PY=~/kb_data/interp/world/venv/bin/python; R=~/kb_data/interp/world/magpie/runs; BIG=~/kb_data/interp/l6
for s in 0 1 2; do
  L6_THREADS=8 OMP_NUM_THREADS=8 nice -n 15 $PY l6_atp.py $R/magpie_s$s/ckpt_7539.pt $HOME/kb_data/interp/l5/s$s.json $BIG/s$s.pt --qk-only --max-minutes 600
done
echo ALL DONE
