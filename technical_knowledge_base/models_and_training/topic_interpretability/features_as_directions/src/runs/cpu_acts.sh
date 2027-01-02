#!/bin/bash
export CUDA_VISIBLE_DEVICES=""   # CPU only: importing torch/transformer-lens must not open a context on any card
# cpu_acts.sh: acts + behaviour for the final checkpoint and step 0 of each seed, on CPU (8 threads, nice 15); scatter for seed 0.
IT=~/kb_data/interp/world; PY="nice -n 15 $IT/venv/bin/python"; OUT=~/kb_data/interp/l2; DATA=$(cd "$(dirname "$0")/../data" && pwd)
cd "$(dirname "$0")"; export OMP_NUM_THREADS=8
for s in 0 1 2; do
  R=$IT/magpie/runs/magpie_s$s; F=$(python3 -c "import json; print(json.load(open('$R/meta.json'))['total_steps'])")
  [ -f $OUT/acts_s${s}_final.npz ] || $PY acts.py $R/ckpt_$F.pt $OUT/acts_s${s}_final.npz
  [ -f $OUT/acts_s${s}_untrained.npz ] || $PY acts.py $R/ckpt_0.pt $OUT/acts_s${s}_untrained.npz
  echo $F > $OUT/final_step_s$s
  for k in final untrained; do $PY behaviour.py $OUT/acts_s${s}_$k.npz $DATA/behaviour_s${s}_$k.json | cut -c1-300; done
done
for k in final untrained; do $PY scatter.py $OUT/acts_s0_$k.npz $DATA/scatter_s0_$k.json > /dev/null; done
echo ACTS_DONE
