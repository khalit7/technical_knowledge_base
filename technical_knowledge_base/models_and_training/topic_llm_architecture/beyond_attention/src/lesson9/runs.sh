#!/bin/sh
# runs.sh: every GPU run of lesson 9, in holds of card 0 of under 10 minutes (the shared "bench" lock, owner arch-l9).
# Needs KB_SCRATCH (the lock folder) set. Usage: sh runs.sh <step>. One gated run took 96 s to train (out/one.log).
H=$(cd "$(dirname "$0")" && pwd); G="$H/gpu0.sh"; PY=${PY:-$HOME/kb_data/llm_training/venv/bin/python}
cd "$H" || exit 1; T="$PY train_wren9.py"
case "$1" in
one)   sh "$G" arch-l9 $T gate 0;;
w1)    sh "$G" arch-l9 sh -c "$T attn 0; $T attn 1; $T attn 2; $T gate 1; $T gate 2; $T linear 0";;
w2)    sh "$G" arch-l9 sh -c "$T linear 1; $T linear 2; $T decay 0; $T decay 1";;
w3)    sh "$G" arch-l9 sh -c "$T decay 2; $T ssm 0; $T ssm 1; $T ssm 2";;
w4)    ;;
all)   for x in copy1 copy2 w1 w2 w3 w4 probe; do sh "$0" $x; done;;
probe) sh "$G" arch-l9 $PY wren_probe.py;;
copy1) sh "$G" arch-l9 $PY copy_probe.py pythia;;
copy2) sh "$G" arch-l9 $PY copy_probe.py mamba;;
esac
