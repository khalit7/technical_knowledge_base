#!/bin/sh
# queue.sh <job file>: each line "OUTFILE NEEDFILE ARGS..." runs "python ARGS" through gpu_any.sh (one hold per job, owner
# it-l11, whichever card frees first, one job at a time) until OUTFILE exists (relative to src/l11/out, or absolute), at most
# 6 tries. NEEDFILE (or "-") must exist first.
S=$(cd "$(dirname "$0")" && pwd); cd "$S" || exit 1
PY=$HOME/kb_data/interp/world/venv/bin/python; export IT_WORLD=$HOME/kb_data/interp/world
while read -r out need args; do
  [ -z "$out" ] && continue
  case $out in /*) o=$out;; *) o=out/$out;; esac
  tries=0
  until [ -f "$o" ] || [ $tries -ge 6 ]; do
    if [ "$need" != "-" ] && [ ! -f "$need" ] && [ ! -f "out/$need" ]; then sleep 30; continue; fi
    sh ./gpu_any.sh $PY $args >> $HOME/kb_data/interp/l11/logs/$(basename $out).log 2>&1
    tail -2 $HOME/kb_data/interp/l11/logs/$(basename $out).log; tries=$((tries+1))
    [ -f "$o" ] || sleep 30
  done
done < "$1"
echo "queue $1 done $(date +%T)"
