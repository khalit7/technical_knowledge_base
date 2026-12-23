#!/bin/sh
# runs.sh: every GPU run of lesson 11, in holds of card 1 of at most about 10 minutes (the shared "gpu1" lock, owner arch-l11).
# Needs KB_SCRATCH (the lock folder) set. Usage: sh runs.sh <step>
H=$(cd "$(dirname "$0")" && pwd); G="$H/../../../src/lesson0/gpu1.sh"; PY=${PY:-$HOME/kb_data/llm_training/venv/bin/python}
cd "$H" || exit 1
case "$1" in
one)    sh "$G" arch-l11 sh -c "$PY train_wren.py clm 0 && $PY train_wren.py t5 0";;          # one run of each kind first, to know its time (about 30 s)
train1) sh "$G" arch-l11 sh -c "for s in 1 2; do $PY train_wren.py clm \$s; $PY train_wren.py t5 \$s; done; for s in 0 1 2; do $PY train_wren.py mlm \$s; $PY train_wren.py leak \$s; done";;
train2) sh "$G" arch-l11 sh -c "for s in 0 1 2; do $PY train_wren.py prefix \$s; $PY train_wren.py mtp \$s; $PY train_wren.py clm_eq \$s; done";;
jtest)  sh "$G" arch-l11 sh -c "for v in clm mlm t5 prefix mtp; do $PY judge.py \$v 0 || exit 1; done";;
judge)  sh "$G" arch-l11 sh -c "for v in clm clm_eq mtp leak prefix mlm t5; do for s in 0 1 2; do $PY judge.py \$v \$s || exit 1; done; done";;
probe)  sh "$G" arch-l11 sh -c "for s in 0 1 2; do $PY probe.py clm \$s; $PY probe.py mlm \$s; $PY probe.py random \$s; done";;
esac
# added after the first runs: at 50 million tokens the encoder-decoder had not yet learned to find its spans (training loss
# still 3.3, falling only after about 80 million tokens in a 200-million-token run), so t5, mlm and clm again at 4 times the tokens
case "$1" in
x4a) sh "$G" arch-l11 sh -c "for s in 1 2; do $PY train_wren.py t5 \$s 4; done";;
x4b) sh "$G" arch-l11 sh -c "for s in 0 1 2; do $PY train_wren.py mlm \$s 4; done";;
x4c) sh "$G" arch-l11 sh -c "for s in 0 1 2; do $PY train_wren.py clm \$s 4; done";;
judge4) sh "$G" arch-l11 sh -c "for v in clm_x4 mlm_x4 t5_x4; do for s in 0 1 2; do $PY judge.py \$v \$s || exit 1; done; done";;
esac
# added after the four-times runs (only seed 0 of the encoder-decoder learned within 200 million tokens): is it the learning rate?
case "$1" in
t5lr) sh "$G" arch-l11 sh -c "for lr in 0.001 0.0003; do for s in 0 1 2; do $PY train_wren.py t5 \$s 1 \$lr; done; done";;
esac
case "$1" in
jlr) sh "$G" arch-l11 sh -c "for v in t5 t5_x4 t5_lr0.001 t5_lr0.0003; do for s in 0 1 2; do $PY judge.py \$v \$s || exit 1; done; done";;
esac
