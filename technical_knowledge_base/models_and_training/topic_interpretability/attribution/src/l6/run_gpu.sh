#!/bin/bash
# run_gpu.sh: lesson 6's GPU runs: l6_atp.py on magpie seeds 0, 1, 2 (final checkpoint, every lesson-5 pair) and the untrained
# control (step 0, the first 30 pairs). One hold per call of l6_atp.py (it stops itself after 22 minutes and resumes), on
# whichever card is free (card 0 lock bench, card 1 lock gpu1), released after each hold. Outputs in ~/kb_data/interp/l6/.
cd "$(dirname "$0")" || exit 1
export KB_SCRATCH=~/kb_data/inference/scratch IT_WORLD=~/kb_data/interp/world CUDA_DEVICE_ORDER=PCI_BUS_ID
L=~/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh; PY=$IT_WORLD/venv/bin/python; BIG=~/kb_data/interp/l6
R=$IT_WORLD/magpie/runs
jobs=(); for s in ${SEEDS:-0 1 2}; do jobs+=("s$s|$R/magpie_s$s/ckpt_7539.pt|"); done
for s in ${SEEDS:-0 1 2}; do jobs+=("u$s|$R/magpie_s$s/ckpt_0.pt|--limit 30"); done
complete() { $PY -c "import torch,sys; d=torch.load(sys.argv[1]); sys.exit(0 if d.get('complete') else 1)" "$1" 2>/dev/null; }
for j in "${jobs[@]}"; do
  IFS='|' read -r name ck extra <<< "$j"; s=${name:1}
  until complete $BIG/$name.pt; do
    [ -e $KB_SCRATCH/QUIET ] && { sleep 60; continue; }
    ran=0
    for card in 0 1; do
      lock=gpu1; [ $card = 0 ] && lock=bench
      [ "$(nvidia-smi -i $card --query-compute-apps=pid --format=csv,noheader | wc -l)" -eq 0 ] || continue
      sh $L acquire $lock it-l6 5 >/dev/null 2>&1 || continue
      if [ "$(nvidia-smi -i $card --query-compute-apps=pid --format=csv,noheader | wc -l)" -ne 0 ]; then sh $L release $lock it-l6; continue; fi
      echo "$name on card $card $(date)"
      ( while sleep 300; do sh $L touch $lock it-l6; done ) & tp=$!
      CUDA_VISIBLE_DEVICES=$card OMP_NUM_THREADS=8 timeout 1440 nice -n 15 $PY l6_atp.py $ck $HOME/kb_data/interp/l5/s$s.json $BIG/$name.pt --device cuda $extra
      kill $tp; sh $L release $lock it-l6; echo "released $(date)"; ran=1; break
    done
    [ $ran = 0 ] && sleep 30
  done
done
echo ALL DONE
