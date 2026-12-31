#!/bin/bash
# bash run.sh   the lesson's runs in the lab's container (the PC's kernel 6.8, at most 1.5 GB); out/<name>.txt keeps what each printed. About 4 minutes.
cd "$(dirname "$0")" || exit 1; L=$HOME/kb_data/os/lab; W=$HOME/kb_data/os/review_work/l11; mkdir -p out
"$L/box" -n os-l11-all -m 1500m -t 290 -x --cap-add=SYS_PTRACE -- bash in_box.sh > "$W/all.txt" 2>&1 < /dev/null; tail -1 "$W/all.txt"
"$L/box" -n os-l11-other -m 1500m -t 290 -- bash in_box.sh other >> "$W/all.txt" 2>&1 < /dev/null; tail -1 "$W/all.txt"
awk '/^=== /{f="out/" $2 ".txt"; printf "" > f; next} /^BOX exit/{next} f{print > f}' "$W/all.txt"
tail -n 20 out/*.txt
