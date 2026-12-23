#!/bin/sh
# runs.sh: every GPU run of lesson 5, in holds of card 1 of at most about 10 minutes (the shared "gpu1" lock, owner arch-l5).
# Needs KB_SCRATCH (the lock folder) set. Usage: sh runs.sh <step>
H=$(cd "$(dirname "$0")" && pwd); G="$H/../../../src/lesson0/gpu1.sh"; PY=${PY:-$HOME/kb_data/llm_training/venv/bin/python}
cd "$H" || exit 1
case "$1" in
one)   sh "$G" arch-l5 $PY train_wren.py nope 0;;                                    # one run first, to know its time (27 s)
wrenA) sh "$G" arch-l5 sh -c "for s in 1 2; do $PY train_wren.py nope \$s; done; for v in learned rope; do for s in 0 1 2; do $PY train_wren.py \$v \$s; done; done";;
wrenB) sh "$G" arch-l5 sh -c "for v in sin alibi; do for s in 0 1 2; do $PY train_wren.py \$v \$s; done; done";;
esac
