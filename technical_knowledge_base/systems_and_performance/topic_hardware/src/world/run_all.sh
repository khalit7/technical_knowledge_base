#!/bin/sh
# run_all.sh: every canonical measurement, one after another, inside ONE bench-lock hold (README.md, "Rerun everything").
#   KB_SCRATCH=<shared scratch> sh gpu.sh hw-world sh run_all.sh            # all GPU steps (about 15 minutes)
#   sh gpu.sh hw-world sh run_all.sh roofline token05                       # only some steps
# Steps: matmul fp8 memory roofline launch token05 token7b power transfer nccl. The CPU step (m_cpu.py) runs outside the lock:
#   nice -n 15 $P m_cpu.py
# Then: $P build_numbers.py && $P check_world.py
cd "$(dirname "$0")"
P=${P:-$HOME/kb_data/hardware/venv/bin/python}
export TRITON_DEFAULT_FP_FUSION=1
steps=${*:-"matmul fp8 memory roofline launch token05 token7b power transfer nccl"}
for s in $steps; do
  echo "=== $s $(date +%H:%M:%S)"
  case $s in
    matmul) $P m_matmul.py ;;
    fp8) $P m_fp8.py ;;
    memory) $P m_memory.py ;;
    roofline) $P m_roofline.py ;;
    launch) $P m_token.py launch ;;
    token05) $P m_token.py qwen0.5b ;;
    token7b) $P m_token.py qwen7b ;;
    power) $P m_power.py ;;
    transfer) CUDA_VISIBLE_DEVICES=0,1 $P m_transfer.py ;;
    nccl) CUDA_VISIBLE_DEVICES=0,1 $P -m torch.distributed.run --standalone --nproc_per_node 2 m_nccl.py ;;
    *) echo "unknown step $s"; exit 2 ;;
  esac || { echo "FAILED $s"; exit 1; }
done
echo "=== done $(date +%H:%M:%S)"
