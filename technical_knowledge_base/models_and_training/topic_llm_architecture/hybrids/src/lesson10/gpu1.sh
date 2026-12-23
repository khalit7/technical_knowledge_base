#!/bin/sh
# gpu1.sh: run one command on graphics card 1 under the shared "gpu1" lock (never takes it over), at low priority with 4 CPU
# threads, and release the lock when it ends. Usage: sh gpu1.sh <owner> <command...>. Needs KB_SCRATCH (the folder with the locks).
L="$(cd "$(dirname "$0")" && git rev-parse --show-toplevel)/.claude/skills/explainer-page/scripts/lock.sh"
owner=$1; shift
[ -e "$KB_SCRATCH/QUIET" ] && { echo "QUIET: nothing may run now"; exit 1; }
sh "$L" acquire gpu1 "$owner" 3600 || exit 1
used=$(nvidia-smi -i 1 --query-compute-apps=pid --format=csv,noheader | wc -l)
[ "$used" -gt 0 ] && { echo "card 1 is in use"; sh "$L" release gpu1 "$owner"; exit 1; }
CUDA_VISIBLE_DEVICES=1 OMP_NUM_THREADS=4 RAYON_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 nice -n 15 "$@"; rc=$?
sh "$L" release gpu1 "$owner"; exit $rc
