#!/bin/sh
# Everything of the world that needs the GPU, in one command, from any folder:   PY=the python to use  sh gpu/run.sh [owner, default pt-world]
# Takes the lock "bench" (waits 60 s at most), refuses when somebody else is on card 0 (ptw.use_card), gives the lock back in every case.
W="$(cd "$(dirname "$0")/.." && pwd)"; cd "$W" || exit 1
me=${1:-pt-world}; lock="$(git rev-parse --show-toplevel)/.claude/skills/explainer-page/scripts/lock.sh"
export KB_SCRATCH="$HOME/kb_data/inference/scratch" PYTHONPATH="$W:$W/stages" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=4
sh "$lock" acquire bench "$me" 60 || exit 1
trap 'sh "$lock" release bench "$me"' EXIT
trap 'exit 1' INT TERM
nice -n 15 "${PY:-python}" failures/f09_timer_gpu.py > runs/gpu_timer.txt || { rm -f runs/gpu_timer.txt; exit 1; }
cat runs/gpu_timer.txt
nice -n 15 "${PY:-python}" gpu/gpt_on_card.py
