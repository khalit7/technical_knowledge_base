#!/bin/bash
export CUDA_VISIBLE_DEVICES=""   # CPU only: importing torch/transformer-lens must not open a context on any card
# cpu_quick.sh: linear probes, DIM, random-label fits and frame split (linear) at all 7 points, all 6 models; CPU, 2 processes x 4 threads.
IT=~/kb_data/interp/world; OUT=~/kb_data/interp/l2; DATA=$(cd "$(dirname "$0")/../data" && pwd); cd "$(dirname "$0")"
run() { OMP_NUM_THREADS=4 nice -n 15 $IT/venv/bin/python -c "import torch; torch.set_num_threads(4); import sys; sys.argv=['probes.py','$OUT/acts_$1.npz','$DATA/probes_$1.json','--quick']; exec(open('probes.py').read())" > $OUT/probes_$1.log 2>&1; }
( run s0_final; run s1_final; run s2_final ) & ( run s0_untrained; run s1_untrained; run s2_untrained ) & wait
echo QUICK_DONE
