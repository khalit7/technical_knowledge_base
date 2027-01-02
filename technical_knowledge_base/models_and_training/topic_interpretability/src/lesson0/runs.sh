#!/bin/bash
# runs.sh: every lesson 0 run, in order (CPU only, 4 threads, nice 15). Large outputs in ~/kb_data/interp/l0/, condensed ones in out/.
# CKPT_FINAL and CKPT_STEP0 are printf patterns with the seed, e.g. CKPT_FINAL=$IT_WORLD/magpie/runs/magpie_s%d/ckpt_7539.pt
set -euo pipefail
cd "$(dirname "$0")"
export IT_WORLD=${IT_WORLD:-$HOME/kb_data/interp/world}; PY=$IT_WORLD/venv/bin/python; BIG=$HOME/kb_data/interp/l0
: "${CKPT_FINAL:?set CKPT_FINAL}"; : "${CKPT_STEP0:?set CKPT_STEP0}"
export L0_THREADS=4
for s in 0 1 2; do nice -n 15 $PY l0_measure.py "$(printf "$CKPT_FINAL" $s)" $BIG/acc_s$s.json --acc-only; done
$PY l0_choose.py $BIG/acc_s0.json $BIG/acc_s1.json $BIG/acc_s2.json
$PY l0_towns.py                                        # how the towns split into pieces (out/towns.json)
FORCE=$(python3 -c "import json;print(json.load(open('out/choice.json'))['force'])"); P1=${FORCE%%:*}
# v2 (whole-town measure; v1's raw outputs, first piece only, are kept as $BIG/s<k>.json for out/v1_note.json)
for s in 0 1 2; do
  nice -n 15 $PY l0_measure.py "$(printf "$CKPT_FINAL" $s)" $BIG/v2_s$s.json --force $FORCE --p1 $P1
  nice -n 15 $PY l0_measure.py "$(printf "$CKPT_STEP0" $s)" $BIG/v2_s${s}_u.json --pairs $BIG/v2_s$s.json --p1 $P1
  nice -n 15 $PY l0_measure.py "$(printf "$CKPT_FINAL" $s)" $BIG/v2_s${s}_d2.json --force $FORCE --p1 $P1 --pair-seed 2000
  for k in "" _u _d2; do $PY l0_condense.py $BIG/v2_s$s$k.json out/l0_s$s$k.json; done
done
echo done
