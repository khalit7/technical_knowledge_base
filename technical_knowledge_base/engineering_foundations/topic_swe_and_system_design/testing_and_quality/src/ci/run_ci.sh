#!/bin/sh
# Lesson 3, section 9: run ci.yml locally on three versions of the app's repository, one after the other, under the
# docker lock (owner swe-l3). Workspaces in $L3_WORK/ci_ws (outside the repository); results in ../runs/l3_ci_<variant>.json.
#   sg docker -c "PY=<venv python> L3_WORK=<work folder> KB_SCRATCH=<scratch folder> sh run_ci.sh"
cd "$(dirname "$0")" || exit 1
PY=${PY:?set PY to the python of the lesson venv}
: "${L3_WORK:?set L3_WORK to a work folder outside the repository}"
: "${KB_SCRATCH:?set KB_SCRATCH (resource-safety.md)}"; export KB_SCRATCH
L=$(git rev-parse --show-toplevel)/.claude/skills/explainer-page/scripts/lock.sh
sh "$L" acquire docker swe-l3 600 || exit 1
for v in base spend_change auth_revert; do
  $PY make_ws.py "$L3_WORK/ci_ws/$v" $v && nice -n 15 $PY run_local.py "$L3_WORK/ci_ws/$v" ../runs/l3_ci_$v.json
done
sh "$L" release docker swe-l3
