#!/bin/sh
# runs.sh: every GPU run of lesson 3, in holds of card 1 of at most about 10 minutes (the shared "gpu1" lock, owner arch-l3).
# Needs KB_SCRATCH (the lock folder) set. Usage: sh runs.sh <step>
# A first run of base seed 0 took 30.5 s in all (27.3 s of training, then the held-out loss on all 4.88 million validation tokens).
H=$(cd "$(dirname "$0")" && pwd); G="$H/../../../src/lesson0/gpu1.sh"; PY=${PY:-$HOME/kb_data/llm_training/venv/bin/python}
cd "$H" || exit 1
case "$1" in
one)    sh "$G" arch-l3 $PY train_wren.py base 0;;
wren1)  sh "$G" arch-l3 sh -c "for s in 1 2; do $PY train_wren.py base \$s; done; for v in noffn attn18 linear; do for s in 0 1 2; do $PY train_wren.py \$v \$s; done; done";;
wren2)  sh "$G" arch-l3 sh -c "for v in relu h256 h512; do for s in 0 1 2; do $PY train_wren.py \$v \$s; done; done";;
wren3)  sh "$G" arch-l3 sh -c "for v in h2048 swiglu; do for s in 0 1 2; do $PY train_wren.py \$v \$s; done; done";;

esac
# analyses (each one hold)
case "$1" in
tokens) sh "$G" arch-l3 $PY wren_tokens.py;;
robin)  sh "$G" arch-l3 $PY robin_ffn.py;;
check)  sh "$G" arch-l3 sh -c "$PY guest_ffn.py check; $PY guest_ffn.py check --base";;
guest)  sh "$G" arch-l3 $PY guest_ffn.py;;
esac
case "$1" in units2) sh "$G" arch-l3 $PY guest_units2.py;; edit) sh "$G" arch-l3 $PY edit_gpt2.py;; esac
