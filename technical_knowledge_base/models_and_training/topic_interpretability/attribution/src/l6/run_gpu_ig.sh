#!/bin/bash
# run_gpu_ig.sh: integrated gradients on magpie's token embeddings (ig_embed.py), seeds 0, 1, 2, every lesson-5 pair, one
# hold per seed on whichever card is free (card 0 lock bench, card 1 lock gpu1), released after each. Outputs ~/kb_data/interp/l6/ig_s<k>.json.
cd "$(dirname "$0")" || exit 1
export KB_SCRATCH=~/kb_data/inference/scratch IT_WORLD=~/kb_data/interp/world CUDA_DEVICE_ORDER=PCI_BUS_ID
L=~/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh; PY=$IT_WORLD/venv/bin/python; BIG=~/kb_data/interp/l6
for s in ${SEEDS:-0 1 2}; do
  until [ -s $BIG/ig_s$s.json ]; do
    [ -e $KB_SCRATCH/QUIET ] && { sleep 60; continue; }
    ran=0
    for card in 0 1; do
      lock=gpu1; [ $card = 0 ] && lock=bench
      [ "$(nvidia-smi -i $card --query-compute-apps=pid --format=csv,noheader | wc -l)" -eq 0 ] || continue
      sh $L acquire $lock it-l6 5 >/dev/null 2>&1 || continue
      if [ "$(nvidia-smi -i $card --query-compute-apps=pid --format=csv,noheader | wc -l)" -ne 0 ]; then sh $L release $lock it-l6; continue; fi
      echo "ig s$s on card $card $(date)"
      ( while sleep 300; do sh $L touch $lock it-l6; done ) & tp=$!
      CUDA_VISIBLE_DEVICES=$card OMP_NUM_THREADS=8 timeout 1440 nice -n 15 $PY ig_embed.py $IT_WORLD/magpie/runs/magpie_s$s/ckpt_7539.pt $HOME/kb_data/interp/l5/s$s.json $BIG/ig_s$s.json --device cuda
      kill $tp; sh $L release $lock it-l6; echo "released $(date)"; ran=1; break
    done
    [ $ran = 0 ] && sleep 30
  done
done
echo ALL DONE
