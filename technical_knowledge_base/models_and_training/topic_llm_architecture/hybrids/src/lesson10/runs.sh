#!/bin/sh
# runs.sh: every GPU run of lesson 10, on card 1 in holds of under 10 minutes (the shared "gpu1" lock, owner arch-l10; lessons 3
# and 5 share the card through the same lock). Needs KB_SCRATCH (the lock folder). Usage: sh runs.sh <step>.
# One run (r4, seed 0) took 104 s to train plus about 15 s for the held-out loss (out/runs/r4_s0.json), so four runs fit a hold.
H=$(cd "$(dirname "$0")" && pwd); G="$H/gpu1.sh"; PY=${PY:-$HOME/kb_data/llm_training/venv/bin/python}
cd "$H" || exit 1; T="$PY train_wren10.py"
case "$1" in
h1) sh "$G" arch-l10 sh -c "$T attn 0; $T attn 1; $T attn 2; $T gate 0";;
h2) sh "$G" arch-l10 sh -c "$T gate 1; $T gate 2; $T r4 1; $T r4 2";;
h3) sh "$G" arch-l10 sh -c "$T r8mid 0; $T r8mid 1; $T r8mid 2; $T r8last 0";;
h4) sh "$G" arch-l10 sh -c "$T r8last 1; $T r8last 2; $T r8first 0; $T r8first 1";;
h5) sh "$G" arch-l10 sh -c "$T r8first 2";;
train) for x in h1 h2 h3 h4 h5; do sh "$0" $x; done;;
probe) for w in attn,gate r4 r8mid,r8last r8first; do sh "$G" arch-l10 timeout 560 $PY wren_probe10.py $w; done;;
granite) for st in a b c; do sh "$G" arch-l10 timeout 560 $PY granite_probe.py $st; done;;
three) for w in pythia mamba granite; do sh "$G" arch-l10 timeout 560 $PY copy_three.py $w; done;;
esac
