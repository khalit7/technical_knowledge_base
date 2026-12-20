#!/bin/sh
# run_all.sh: every canonical GPU run of the desk, one after another, inside ONE bench-lock hold (README.md, "Rerun").
#   KB_SCRATCH=~/kb_data/inference/scratch sh gpu.sh inf-world sh run_all.sh            # everything (about 2 hours)
#   sh gpu.sh inf-world sh run_all.sh toy naive                                         # only some steps
# Steps: toy naive client one sweep cap512 prefix chunk backend sglang stream smoke big14 big14u
# Then (CPU): $P build_numbers.py && $P check_world.py
cd "$(dirname "$0")"
P=${P:-$HOME/kb_data/inference/venv/bin/python}
steps=${*:-"toy naive client one sweep cap512 prefix chunk backend sglang stream smoke big14 big14u"}
for s in $steps; do
  echo "=== $s $(date +%H:%M:%S)"
  case $s in
    toy) (cd toy && CUDA_VISIBLE_DEVICES=0 $P test_toy.py && CUDA_VISIBLE_DEVICES=0 $P bench_toy.py) ;;
    naive) CUDA_VISIBLE_DEVICES=0 $P r_naive.py ;;
    one|sweep|cap512|prefix|chunk|backend) $P r_vllm.py $s ;;
    sglang) $P r_sglang.py sweep ;;
    stream) $P r_sglang.py stream ;;
    big14|big14u|smoke) $P r_more.py $s ;;
    client) $P r_check_client.py ;;
    *) echo "unknown step $s"; exit 2 ;;
  esac || { echo "FAILED $s"; exit 1; }
done
echo "=== done $(date +%H:%M:%S)"
