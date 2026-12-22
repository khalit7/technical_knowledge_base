#!/bin/bash
# Trains the ten grown models one after another (CPU, 8 threads, low priority) and repeats one to test determinism. Log: ~/kb_data/math/world/logs/train_all.log
cd "$(dirname "$0")" || exit 1
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 PYTHONDONTWRITEBYTECODE=1
P=${PY:-$HOME/kb_data/math/venv/bin/python}
for s in 0 1 2 3 4; do
  nice -n 15 "$P" train.py grown_seed$s --hidden 128 --seed $s || exit 1
  nice -n 15 "$P" train.py rival_seed$s --hidden 160 --seed $s || exit 1
done
nice -n 15 "$P" train.py grown_seed0_again --hidden 128 --seed 0 && echo ALL_DONE
