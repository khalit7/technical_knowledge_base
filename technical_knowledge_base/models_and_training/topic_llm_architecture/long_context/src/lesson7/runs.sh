#!/bin/sh
# runs.sh: the lesson's GPU work, in holds of under 10 minutes on card 0 (gpu0.sh: lock "bench", owner arch-l7).
#   sh runs.sh <hold>     with KB_SCRATCH set to the shared scratch folder; P = the training course's venv python
# Timed first: train_wren.py rope 0 took 32 s (hold 1).
P=${P:-$HOME/kb_data/llm_training/venv/bin/python}; cd "$(dirname "$0")"
case "$1" in
1) sh gpu0.sh $P train_wren.py rope 0 ;;
2) sh gpu0.sh sh -c "for s in 1 2; do $P train_wren.py rope \$s; done; for s in 0 1 2; do $P train_wren.py win64 \$s; done; for sc in none linear4 yarn4; do $P train_wren.py cont rope 0 1024 \$sc; done; $P train_wren.py cont rope 0 256 none" ;;
3) sh gpu0.sh sh -c "for s in 1 2; do for sc in none linear4 yarn4; do $P train_wren.py cont rope \$s 1024 \$sc; done; $P train_wren.py cont rope \$s 256 none; done" ;;
4) sh gpu0.sh $P wren_past.py ;;
5) sh gpu0.sh $P guest_past.py past ;;
6) sh gpu0.sh $P guest_needle.py heads ;;
7) sh gpu0.sh $P guest_needle.py length ;;
8) sh gpu0.sh $P guest_past.py time ;;
A) sh gpu0.sh sh -c "for s in 1 2; do for sc in none linear4 yarn4; do $P train_wren.py cont rope \$s 1024 \$sc; done; $P train_wren.py cont rope \$s 256 none; done; $P wren_past.py; $P guest_past.py time" ;;   # holds 3, 4 and 8 together (about 3 minutes)
esac
