#!/bin/sh
# runs.sh: every GPU run of lesson 13, in holds of card 1 of at most about 10 minutes (the shared "gpu1" lock, owner arch-l13).
# Needs KB_SCRATCH (the lock folder) set. Usage: sh runs.sh <step>
H=$(cd "$(dirname "$0")" && pwd); G="$H/../../../src/lesson0/gpu1.sh"; PY=${PY:-$HOME/kb_data/llm_training/venv/bin/python}
cd "$H" || exit 1
case "$1" in
one)  sh "$G" arch-l13 $PY train_wren.py loop2x3 0;;                     # one run first, to know its time
a)    sh "$G" arch-l13 sh -c "for s in 1 2; do $PY train_wren.py loop2x3 \$s; done; for s in 0 1 2; do $PY train_wren.py plain2 \$s; done";;
b)    sh "$G" arch-l13 sh -c "for s in 0 1 2; do $PY train_wren.py plain6 \$s; done; for s in 0 1 2; do $PY train_wren.py loop1x6 \$s; done";;
c)    sh "$G" arch-l13 sh -c "for s in 0 1 2; do $PY train_wren.py loop6x2 \$s; done";;
d)    sh "$G" arch-l13 sh -c "for s in 0 1 2; do $PY train_wren.py loop2x3r \$s; done";;
e)    sh "$G" arch-l13 sh -c "for s in 0 1 2; do $PY train_wren.py plain3 \$s; done; for s in 0 1 2; do $PY train_wren.py plain4 \$s; done";;
f)    sh "$G" arch-l13 sh -c "for s in 0 1 2; do $PY train_wren.py plain1 \$s; done";;
esac
