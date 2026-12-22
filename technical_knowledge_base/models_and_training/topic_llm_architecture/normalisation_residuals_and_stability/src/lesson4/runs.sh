#!/bin/sh
# runs.sh: every GPU run of lesson 4, in holds of card 1 of at most about 10 minutes (the shared "gpu1" lock, owner arch-l4).
# Needs KB_SCRATCH (the lock folder) set. Usage: sh runs.sh <step>
H=$(cd "$(dirname "$0")" && pwd); G="$H/../../../src/lesson0/gpu1.sh"; PY=${PY:-$HOME/kb_data/llm_training/venv/bin/python}
cd "$H" || exit 1
w() { for v in "$@"; do for s in 0 1 2; do $PY train_wren.py $v $s || return 1; done; done; }
case "$1" in
one)   sh "$G" arch-l4 $PY train_wren.py base 0;;                         # one run first, to know its time
w1)    sh "$G" arch-l4 sh -c "for s in 1 2; do $PY train_wren.py base \$s; done; for s in 0 1 2; do $PY train_wren.py noresid \$s; done";;
w2)    sh "$G" arch-l4 sh -c "for v in nonorm post; do for s in 0 1 2; do $PY train_wren.py \$v \$s; done; done";;
w3)    sh "$G" arch-l4 sh -c "for v in post_w0 base_w0; do for s in 0 1 2; do $PY train_wren.py \$v \$s; done; done";;
w4)    sh "$G" arch-l4 sh -c "for v in rms nofinal; do for s in 0 1 2; do $PY train_wren.py \$v \$s; done; done";;
w5)    sh "$G" arch-l4 sh -c "for v in post_lr1e-3 base_lr1e-3; do for s in 0 1 2; do $PY train_wren.py \$v \$s; done; done";;
w6)    sh "$G" arch-l4 sh -c "for v in post_w1500; do for s in 0 1 2; do $PY train_wren.py \$v \$s; done; done; for s in 3 4 5; do $PY train_wren.py post \$s; done";;
guest) sh "$G" arch-l4 $PY guest.py;;
relay2) sh "$G" arch-l4 $PY relay2.py;;
*)     shift 0; sh "$G" arch-l4 "$@";;
esac
