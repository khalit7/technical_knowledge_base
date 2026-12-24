#!/bin/sh
# on_card.py with the lock "bench".   PY=the python to use  sh on_card.sh   (the current folder holds book.txt; WAIT=seconds to wait for the lock, 60)
H="$(cd "$(dirname "$0")" && pwd)"; W="$H/../../../src/world"; lock="$(git -C "$H" rev-parse --show-toplevel)/.claude/skills/explainer-page/scripts/lock.sh"
export KB_SCRATCH="$HOME/kb_data/inference/scratch" PYTHONPATH="$W:$W/stages:$W/../model" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1
unset CUDA_VISIBLE_DEVICES
sh "$lock" acquire bench pt-l6 "${WAIT:-60}" || exit 1
trap 'sh "$lock" release bench pt-l6' EXIT; trap 'exit 1' INT TERM
nice -n 15 "${PY:-python}" "$H/on_card.py" "$@"
