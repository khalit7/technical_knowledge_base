#!/bin/sh
# gpu.sh: run one GPU job under the shared bench lock (.claude/skills/explainer-page/evidence/resource-safety.md),
# touching the lock every 5 minutes and releasing it when the job ends.
#   KB_SCRATCH=~/kb_data/inference/scratch sh gpu.sh <owner> <command...>     e.g. sh gpu.sh inf-world $P r_vllm.py sweep
# Lock folder: $KB_SCRATCH/locks (every agent of the course sets KB_SCRATCH=~/kb_data/inference/scratch).
# GPUs: the job chooses (serve_lib passes CUDA_VISIBLE_DEVICES to each server; single-GPU numbers use GPU 0, the 600 W
# board, numbered by PCI bus like nvidia-smi). A two-GPU run (tensor parallel, two replicas) is still ONE job.
# CPU: nice 15, 8 threads.
L="$(dirname "$0")/../../../../../.claude/skills/explainer-page/scripts/lock.sh"
export KB_SCRATCH=${KB_SCRATCH:-$HOME/kb_data/inference/scratch}
owner=$1; shift
sh "$L" acquire bench "$owner" ${BENCH_WAIT:-600} || exit 1
( while sleep 300; do sh "$L" touch bench "$owner"; done ) >/dev/null 2>&1 </dev/null & toucher=$!
CUDA_DEVICE_ORDER=PCI_BUS_ID OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 nice -n 15 "$@"; rc=$?
kill $toucher; sh "$L" release bench "$owner"; exit $rc
