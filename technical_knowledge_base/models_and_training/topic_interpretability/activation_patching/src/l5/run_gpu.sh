#!/bin/bash
# run_gpu.sh: lesson 5's GPU runs: l5_patch.py on seeds 0, 1, 2 (final checkpoint), then a second pair draw without Gaussian
# noise. One job per hold (timeout 1400 s, under 25 minutes), on whichever card is free (card 1 lock gpu1, card 0 lock bench),
# released after each job. Outputs in ~/kb_data/interp/l5/ (large); condensed by l5_condense.py.
cd "$(dirname "$0")" || exit 1
export KB_SCRATCH=~/kb_data/inference/scratch IT_WORLD=~/kb_data/interp/world CUDA_DEVICE_ORDER=PCI_BUS_ID
L=~/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh; PY=$IT_WORLD/venv/bin/python; BIG=~/kb_data/interp/l5
jobs=(); for s in ${SEEDS:-0 1 2}; do jobs+=("s$s|$s|"); done; for s in ${SEEDS:-0 1 2}; do jobs+=("s${s}_draw2|$s|--pair-seed 9000 --skip-gn"); done
# review round 1: the second draw again, with Gaussian noise, so every headline number can be compared between draws
[ "$REDRAW" = 1 ] && { jobs=(); for s in ${SEEDS:-0 1 2}; do jobs+=("s${s}_draw2gn|$s|--pair-seed 9000"); done; }
for j in "${jobs[@]}"; do
  IFS='|' read -r name s extra <<< "$j"; [ -s $BIG/$name.json ] && continue
  done_=0
  while [ $done_ = 0 ]; do
    [ -e $KB_SCRATCH/QUIET ] && { sleep 60; continue; }
    for card in 1 0; do
      lock=gpu1; [ $card = 0 ] && lock=bench
      [ "$(nvidia-smi -i $card --query-compute-apps=pid --format=csv,noheader | wc -l)" -eq 0 ] || continue
      sh $L acquire $lock it-l5 5 >/dev/null 2>&1 || continue
      if [ "$(nvidia-smi -i $card --query-compute-apps=pid --format=csv,noheader | wc -l)" -ne 0 ]; then sh $L release $lock it-l5; continue; fi
      echo "$name on card $card $(date)"
      ( while sleep 300; do sh $L touch $lock it-l5; done ) & tp=$!
      CUDA_VISIBLE_DEVICES=$card OMP_NUM_THREADS=8 timeout 1400 nice -n 15 $PY l5_patch.py $IT_WORLD/magpie/runs/magpie_s$s/ckpt_7539.pt $BIG/$name.json --device cuda $extra
      kill $tp; sh $L release $lock it-l5; echo "released $(date)"; done_=1; break
    done
    [ $done_ = 0 ] && sleep 30
  done
done
echo ALL DONE
