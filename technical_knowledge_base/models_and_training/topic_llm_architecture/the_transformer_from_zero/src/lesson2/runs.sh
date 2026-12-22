#!/bin/sh
# runs.sh: every GPU run of lesson 2, in holds of card 1 of at most about 10 minutes (the shared "gpu1" lock, owner arch-l2).
# Needs KB_SCRATCH (the lock folder) set. Usage: sh runs.sh <step>   step: one | wren1 | wren2 | wren3 | robin | guest
H=$(cd "$(dirname "$0")" && pwd); G="$H/../../../src/lesson0/gpu1.sh"; PY=${PY:-$HOME/kb_data/llm_training/venv/bin/python}
cd "$H" || exit 1
case "$1" in
one)   sh "$G" arch-l2 $PY train_wren.py base 0;;                                   # one run first, to know its time
wren1) sh "$G" arch-l2 sh -c "for s in 1 2; do $PY train_wren.py base \$s; done; for s in 0 1 2; do $PY train_wren.py noattn \$s; done";;
wren2) sh "$G" arch-l2 sh -c "for s in 0 1 2; do $PY train_wren.py onehead \$s; done";;
wren3) sh "$G" arch-l2 sh -c "for s in 0 1 2; do $PY train_wren.py noscale \$s; done";;
robin) sh "$G" arch-l2 $PY robin_attn2.py;;
guest) sh "$G" arch-l2 $PY guest.py;;
esac
# added after a first pass: the one-head runs again (their first config kept 8 key heads), and one head of width 256 without the division
case "$1" in
wren4) sh "$G" arch-l2 sh -c "for s in 0 1 2; do $PY train_wren.py onehead \$s; done";;
wren5) sh "$G" arch-l2 sh -c "for s in 0 1 2; do $PY train_wren.py onehead_noscale \$s; done";;
esac
