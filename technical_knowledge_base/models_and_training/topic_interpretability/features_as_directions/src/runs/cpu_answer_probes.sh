#!/bin/bash
export CUDA_VISIBLE_DEVICES=""   # CPU only: importing torch/transformer-lens must not open a context on any card
# cpu_answer_probes.sh: probes_answer.py for the 6 models, one after another (4 threads); scatter for seed 0.
IT=~/kb_data/interp/world; OUT=~/kb_data/interp/l2; DATA=$(cd "$(dirname "$0")/../data" && pwd); cd "$(dirname "$0")"
run() { OMP_NUM_THREADS=4 nice -n 15 $IT/venv/bin/python probes_answer.py $OUT/answer_$1.npz $DATA/behaviour_$1.json $DATA/panswer_$1.json --name $OUT/acts_$1.npz $2 > $OUT/panswer_$1.log 2>&1; }
run s0_final "--scatter $DATA/scatter_ans_s0_final.json"; run s0_untrained "--scatter $DATA/scatter_ans_s0_untrained.json"
for k in s1_final s2_final s1_untrained s2_untrained; do run $k; done; echo DONE
