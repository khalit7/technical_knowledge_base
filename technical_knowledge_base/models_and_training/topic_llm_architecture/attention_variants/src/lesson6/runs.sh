#!/bin/sh
# runs.sh: every GPU run of lesson 6, each step one hold of card 0 of at most about 10 minutes (the shared "bench" lock, owner arch-l6).
# Needs KB_SCRATCH (the lock folder) set. Usage: sh runs.sh <step>
H=$(cd "$(dirname "$0")" && pwd); G="$H/gpu0.sh"; PY=${PY:-$HOME/kb_data/llm_training/venv/bin/python}
cd "$H" || exit 1
case "$1" in
one)   sh "$G" arch-l6 $PY train_wren.py mha 0;;                                    # one run first, to know its time
wren1) sh "$G" arch-l6 sh -c "for s in 1 2; do $PY train_wren.py mha \$s; done; for s in 0 1 2; do $PY train_wren.py mqa \$s; done";;
wren2) sh "$G" arch-l6 sh -c "for s in 0 1 2; do $PY train_wren.py gqa2 \$s; done; for s in 0 1 2; do $PY train_wren.py gqa4 \$s; done";;
wren3) sh "$G" arch-l6 sh -c "for s in 0 1 2; do $PY train_wren.py mla64 \$s; done; $PY train_wren.py mlarope 0; for s in 0 1 2; do for kv in 2 1 8; do $PY train_wren.py uptrain \$s \$kv 0; $PY train_wren.py uptrain \$s \$kv 153; done; done";;   # about 5 minutes
up)    echo "uptraining runs in the wren3 hold";;
guest) sh "$G" arch-l6 $PY guest.py;;
rank)  sh "$G" arch-l6 $PY lowrank.py;;
esac
