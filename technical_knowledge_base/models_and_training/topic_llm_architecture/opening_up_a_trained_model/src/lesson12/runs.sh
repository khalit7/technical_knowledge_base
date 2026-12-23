#!/bin/sh
# runs.sh: every GPU run of lesson 12, on card 1 under the shared "gpu1" lock (owner arch-l12; holds under 10 minutes; waits its turn, never takes it over).
# Needs KB_SCRATCH (the lock folder). Usage: sh runs.sh <step>; retries until the lock is free.
H=$(cd "$(dirname "$0")" && pwd); G="$H/../../../src/lesson0/gpu1.sh"; PY=${PY:-$HOME/kb_data/llm_training/venv/bin/python}
cd "$H" || exit 1
go() { until sh "$G" arch-l12 "$@"; do echo "retry in 30 s"; sleep 30; done; }
case "$1" in
guest)   go $PY guest_patch.py;;                                    # about 4 minutes
wren1)   go $PY train_wren_copy.py 0;;                               # one run first, to know its time
wren)    go sh -c "for s in 1 2; do $PY train_wren_copy.py \$s; done";;
*)       echo "steps: guest wren1 wren";;
esac
