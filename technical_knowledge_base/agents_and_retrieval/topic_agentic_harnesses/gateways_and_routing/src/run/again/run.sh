#!/bin/bash
# Everything that needs LiteLLM, in one box without a network and without the home folder: bash run.sh <venv> <out folder> <script> [args]
set -e; V=$(realpath "$1"); mkdir -p "$2"; O=$(realpath "$2"); shift 2; SRC=$(realpath "$(dirname "$0")/../.."); REC=$(realpath ~/kb_data/agents/world/records/loop_small)
PY=$(dirname "$(dirname "$(dirname "$(realpath "$V/bin/python")")")")
exec nice -n 15 bwrap --die-with-parent --unshare-net --unshare-pid --ro-bind /usr /usr --ro-bind /etc /etc --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64 --proc /proc --dev /dev --tmpfs /tmp --ro-bind "$PY" "$PY" --ro-bind "$V" "$V" --ro-bind "$SRC" /src --ro-bind "$REC" /rec --bind "$O" /out \
  --clearenv --setenv PATH "$V/bin:/usr/bin:/bin" --setenv HOME /tmp --setenv LITELLM_LOCAL_MODEL_COST_MAP True --setenv OMP_NUM_THREADS 2 --setenv PYTHONDONTWRITEBYTECODE 1 --chdir /out bash -c "$*"
