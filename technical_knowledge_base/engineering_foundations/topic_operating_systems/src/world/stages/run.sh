#!/bin/bash
# sh stages/run.sh s05_switches     runs a stage in its place and keeps its output in runs/. Several names, or 'all', one after another.
# The place stands in the stage's own line "RUN: ..." : plain (this PC), box (a container on this PC's kernel) or guest (a virtual machine with its own kernel).
# KEEP=0: only show, keep nothing. NAME=os-l07: the containers' first name (default os-world).
W=$(cd "$(dirname "$0")/.." && pwd); LAB=$HOME/kb_data/os/lab; BIG=$HOME/kb_data/os/world; NAME=${NAME:-os-world}
plain() { nice -n 15 timeout 120 "$@"; }
box() { local x=--env=PYTHONDONTWRITEBYTECODE=1; "$LAB/box" -n $NAME-$$ -x "$x ${BOXFLAGS:-}" "$@"; }
guest() { "$LAB/guest" "$@" | awk '{print} /^GUEST exit/{exit}' 2>/dev/null; return ${PIPESTATUS[0]}; }
export -f box guest plain; export LAB BIG NAME PYTHONDONTWRITEBYTECODE=1 PY=$HOME/kb_data/os/venv/bin/python PYT=$(ls $BIG/py/cpython-3.14*/bin/python3.14t 2>/dev/null | head -1)
[ "$1" = all ] && set -- $(cd "$W/stages" && grep -l 'RUN: ' s*.py s*.sh s*.c b*.py 2>/dev/null | sort -u | sed 's/\.[a-z]*$//')
bad=0
for n; do
  f=$(ls "$W"/stages/$n.* 2>/dev/null | head -1); [ -f "$f" ] || { echo "no stage $n"; exit 2; }
  run=$(grep -m1 'RUN: ' "$f" | sed 's/.*RUN: //; s/ *\*\/$//; s/"""$//'); d=$(mktemp -d "$BIG/run.XXXXXX"); cp "$W"/stages/* "$W"/job/* "$d"/; cp "$W/small_machine.py" "$d"/
  out=$( cd "$d"; echo "\$ $run"; case $run in *guest*) ;; *) echo "kernel $(uname -r | cut -d- -f1) (this PC$(case $run in *box*) echo ', in a container';; esac))";; esac; eval "$run" 2>&1; r=$?; [ $r = 0 ] || echo "(exit code $r)" )
  out=$(printf '%s\n' "$out" | sed -e "s#$HOME#~#g" -e "s#$USER#you#g" -e "s#$(hostname)#pc#g" -e 's/\r//g' -e '/^\[ *[0-9.]*\] reboot/d')
  printf '%s\n' "$out"; [ "${KEEP:-1}" = 0 ] || printf '%s\n' "$out" > "$W/runs/$n.txt"
  docker run --rm --network none -v "$d":/d debian:trixie-20261218-slim sh -c 'rm -rf /d/* /d/.g*' >/dev/null 2>&1; rm -rf "$d"
done
