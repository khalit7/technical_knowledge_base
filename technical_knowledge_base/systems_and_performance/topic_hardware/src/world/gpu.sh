#!/bin/sh
# gpu.sh: run one GPU command under the shared bench lock (.claude/skills/explainer-page/evidence/resource-safety.md),
# touching the lock every 5 minutes and releasing it when the command ends.
#   sh gpu.sh <owner> <command...>        e.g. sh gpu.sh hw-world $P m_matmul.py
# Lock folder: $KB_SCRATCH/locks if KB_SCRATCH is set, else /tmp/kb_locks (lock.sh's rule; every agent must resolve the same one).
# GPU: CUDA_VISIBLE_DEVICES (default 0: the bench's single-GPU numbers all come from GPU 0, the 600 W board), numbered by PCI bus
# like nvidia-smi. CPU: 8 threads, nice 15.
L="$(dirname "$0")/../../../../../.claude/skills/explainer-page/scripts/lock.sh"
owner=$1; shift
sh "$L" acquire bench "$owner" ${BENCH_WAIT:-600} || exit 1
( while sleep 300; do sh "$L" touch bench "$owner"; done ) >/dev/null 2>&1 </dev/null & toucher=$!
CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0} OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 nice -n 15 "$@"; rc=$?
kill $toucher; sh "$L" release bench "$owner"; exit $rc
