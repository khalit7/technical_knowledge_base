#!/bin/bash
export CUDA_VISIBLE_DEVICES=""   # CPU only: importing torch/transformer-lens must not open a context on any card
IT=~/kb_data/interp/world; OUT=~/kb_data/interp/l2; cd "$(dirname "$0")"; export OMP_NUM_THREADS=8
for s in 0 1 2; do for k in final untrained; do st=$([ $k = final ] && python3 -c "import json; print(json.load(open('$IT/magpie/runs/magpie_s$s/meta.json'))['total_steps'])" || echo 0)
  nice -n 15 $IT/venv/bin/python answer_acts.py $IT/magpie/runs/magpie_s$s/ckpt_$st.pt $OUT/answer_s${s}_$k.npz; done; done
