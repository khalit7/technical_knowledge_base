#!/bin/sh
# measure.py gpu under the course's lock:  PY=the python to use  sh run_gpu.sh [owner, default pt-l1] [seconds to wait, default 60]
H="$(cd "$(dirname "$0")" && pwd)"; W="$H/../../../src/world"; me=${1:-pt-l1}; lock="$(git -C "$H" rev-parse --show-toplevel)/.claude/skills/explainer-page/scripts/lock.sh"
export KB_SCRATCH="$HOME/kb_data/inference/scratch" PYTHONPATH="$W:$W/stages" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=4
sh "$lock" acquire bench "$me" "${2:-60}" || exit 1
trap 'sh "$lock" release bench "$me"' EXIT
trap 'exit 1' INT TERM
nice -n 15 "${PY:-python}" "$H/measure.py" gpu
