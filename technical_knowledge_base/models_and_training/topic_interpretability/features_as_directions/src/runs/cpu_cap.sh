#!/bin/bash
export CUDA_VISIBLE_DEVICES=""   # CPU only: importing torch/transformer-lens must not open a context on any card
# cpu_cap.sh: probes.py with MLP probes at the name, point 1 only (--mlp-at=1), for the models given (default all 6); CPU, 2 lanes x 4 threads.
IT=~/kb_data/interp/world; OUT=~/kb_data/interp/l2; DATA=$(cd "$(dirname "$0")/../data" && pwd); cd "$(dirname "$0")"
run() { OMP_NUM_THREADS=4 nice -n 15 $IT/venv/bin/python probes.py $OUT/acts_$1.npz $DATA/probes_$1.json --mlp-at=1 > $OUT/probes_$1.log 2>&1; }
( run s1_final; run s2_final ) & ( run s1_untrained; run s2_untrained ) & wait; echo CAP_DONE
