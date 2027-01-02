#!/bin/bash
# runs.sh <stage> <card 0|1> [seeds]: lesson 2's runs, one GPU hold per call (under 25 minutes), released at the end.
# Stages: acts (name vectors and answers, final checkpoint and step 0, each seed), probes (probes.py on each), erase
# (erase.py on the final checkpoint), scatter (seed 0, CPU). Large outputs in ~/kb_data/interp/l2; small json in ../data.
# Checkpoints: $IT_WORLD/magpie/runs/magpie_s<seed>/ckpt_<step>.pt; the final one is the highest step.
set -e
ST=$1; CARD=$2; SEEDS=${3:-"0 1 2"}
export KB_SCRATCH=~/kb_data/inference/scratch IT_WORLD=${IT_WORLD:-~/kb_data/interp/world}
LOCK=~/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh; NAME=it-l2
[ "$CARD" = 0 ] && LK=bench || LK=gpu1
PY="nice -n 15 $IT_WORLD/venv/bin/python"; OUT=~/kb_data/interp/l2; DATA=$(cd "$(dirname "$0")/../data" && pwd)
cd "$(dirname "$0")"
[ -e $KB_SCRATCH/QUIET ] && { echo "QUIET present: not starting"; exit 1; }
if nvidia-smi --query-compute-apps=gpu_bus_id --format=csv,noheader | grep -q "$(nvidia-smi --query-gpu=pci.bus_id --format=csv,noheader -i $CARD | sed 's/^0000//')"; then echo "card $CARD busy"; exit 1; fi
bash $LOCK acquire $LK $NAME || exit 1
trap "bash $LOCK release $LK $NAME" EXIT
export CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=$CARD IT2_DEVICE=cuda OMP_NUM_THREADS=2
( while sleep 300; do bash $LOCK touch $LK $NAME >/dev/null; done ) & TOUCH=$!
trap "kill $TOUCH; bash $LOCK release $LK $NAME" EXIT
final() { ls $IT_WORLD/magpie/runs/magpie_s$1/ckpt_*.pt | sed 's/.*ckpt_\([0-9]*\).pt/\1/' | sort -n | tail -1; }
for s in $SEEDS; do
  R=$IT_WORLD/magpie/runs/magpie_s$s; F=$(final $s)
  case $ST in
    acts)   timeout 600 $PY acts.py $R/ckpt_$F.pt $OUT/acts_s${s}_final.npz
            timeout 600 $PY acts.py $R/ckpt_0.pt $OUT/acts_s${s}_untrained.npz
            echo "$F" > $OUT/final_step_s$s
            for k in final untrained; do $PY behaviour.py $OUT/acts_s${s}_$k.npz $DATA/behaviour_s${s}_$k.json; done
            [ $s = 0 ] && for k in final untrained; do $PY scatter.py $OUT/acts_s0_$k.npz $DATA/scatter_s0_$k.json > /dev/null; done ;;
    probes) for k in final untrained; do timeout 1200 $PY probes.py $OUT/acts_s${s}_$k.npz $DATA/probes_s${s}_$k.json --mlp-at=1 > $OUT/probes_s${s}_$k.log; done ;;
    erase_sm) timeout 1200 $PY erase_sizematch.py $R/ckpt_$F.pt $OUT/answer_s${s}_final.npz $DATA/erase_sm_s${s}_final.json > $OUT/erase_sm_s$s.log ;;
    erase_ho) timeout 1400 $PY erase_heldout.py $R/ckpt_$F.pt $OUT/answer_s${s}_final.npz $DATA/erase_ho_s${s}_final.json > $OUT/erase_ho_s$s.log ;;
    erase)  timeout 1200 $PY erase.py $R/ckpt_$F.pt $OUT/answer_s${s}_final.npz $DATA/erase_s${s}_final.json > $OUT/erase_s$s.log ;;
  esac
  ls -la $OUT | tail -3
done
