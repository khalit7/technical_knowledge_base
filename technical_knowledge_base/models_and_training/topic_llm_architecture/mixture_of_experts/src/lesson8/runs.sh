#!/bin/sh
# runs.sh: every GPU run of lesson 8, in holds of card 0 of at most about 10 minutes (the shared "bench" lock, owner arch-l8).
# Needs KB_SCRATCH (the lock folder) set. Usage: sh runs.sh <step>
H=$(cd "$(dirname "$0")" && pwd); G="$H/gpu0.sh"; PY=${PY:-$HOME/kb_data/llm_training/venv/bin/python}
cd "$H" || exit 1
case "$1" in
one) sh "$G" arch-l8 $PY train_wren.py moe_aux 0;;                                        # timed first: 93 s of training
A)   sh "$G" arch-l8 sh -c "for s in 1 2; do $PY train_wren.py moe_aux \$s; done; for s in 0 1 2; do $PY train_wren.py moe_none \$s; done";;
B)   sh "$G" arch-l8 sh -c "for s in 0 1 2; do $PY train_wren.py moe_bias \$s; done; for s in 0 1 2; do $PY train_wren.py base \$s; done";;
C)   sh "$G" arch-l8 sh -c "for s in 0 1 2; do $PY train_wren.py wide \$s; done; for s in 0 1; do $PY train_wren.py fine_shared \$s; done";;
D)   sh "$G" arch-l8 sh -c "$PY train_wren.py fine_shared 2; for s in 0 1 2; do $PY train_wren.py fine \$s; done";;
E)   sh "$G" arch-l8 sh -c "for s in 0 1 2; do $PY train_wren.py wide \$s 150e6; done";;                     # added after A to D: does the tie hold with 3x the tokens?
F)   sh "$G" arch-l8 sh -c "for s in 0 1; do $PY train_wren.py moe_aux \$s 150e6; done";;
G)   sh "$G" arch-l8 sh -c "$PY train_wren.py moe_aux 2 150e6; for s in 0 1; do $PY train_wren.py base \$s 150e6; done";;
H)   sh "$G" arch-l8 sh -c "$PY train_wren.py base 2 150e6";;
esac
