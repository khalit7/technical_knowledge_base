#!/bin/sh
# gpu_run.sh <card 0|1> <owner> <command...>: one GPU hold for the Interpretability world. Card 0 under lock "bench", card 1 under
# lock "gpu1" (KB_SCRATCH=~/kb_data/inference/scratch). Refuses when QUIET exists, when the card has another user's process, or when
# free memory is under 6 GB. Holds at most 25 minutes (timeout 1480 s); touches the lock every 5 minutes; releases at the end.
# Exit status is the command's; callers check outputs, not this status.
card=$1; owner=$2; shift 2
export KB_SCRATCH=${KB_SCRATCH:-$HOME/kb_data/inference/scratch}
L=$HOME/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh
[ -e "$KB_SCRATCH/QUIET" ] && { echo "QUIET set: no GPU work"; exit 3; }
[ "$(free -g | awk '/Mem:/{print $7}')" -ge 6 ] || { echo "under 6 GB free memory"; exit 3; }
lock=bench; [ "$card" = 1 ] && lock=gpu1
sh $L acquire $lock $owner 1200 || exit 3
busy=$(nvidia-smi -i $card --query-compute-apps=pid --format=csv,noheader | wc -l)
[ "$busy" -eq 0 ] || { echo "card $card has $busy compute processes: not used"; sh $L release $lock $owner; exit 3; }
( while sleep 300; do sh $L touch $lock $owner; done ) & tp=$!
CUDA_VISIBLE_DEVICES=$card OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 timeout 1480 nice -n 15 "$@"; rc=$?
kill $tp; sh $L release $lock $owner; exit $rc
