#!/bin/bash
# bash run.sh   every run of lesson 13 in the lab's container (kernel 6.8 of this PC; about 17 minutes, in six parts; for the lines about Python 3.12 and 3.13.12 put those Pythons into pys/, not kept here); out/<name>.txt keeps what it printed
cd "$(dirname "$0")" || exit 1; W=$HOME/kb_data/os/review_work/l13; mkdir -p out "$W"
for h in ${*:-1 2 3 4 5 6}; do
  "$HOME/kb_data/os/lab/box" -n os-l13-all -c 4 -m 3g -t 295 -x --cap-add=SYS_PTRACE -- bash $([ $h -gt 3 ] && echo in_box2.sh || echo in_box.sh) $h > "$W/all$h.txt" 2> "$W/all$h.err"; tail -3 "$W/all$h.err"
  awk '/^=== /{f="out/" $2 ".txt"; if ($2 == "end") exit; printf "" > f; next} f{print > f}' "$W/all$h.txt"
done; ls out
