#!/bin/bash
# bash run.sh   every run of lesson 4 in the lab's container (kernel 6.8 of this PC); out/<name>.txt keeps what each printed. bash run.sh box|ctrlc|torchrun|docker|guest|late|loop: one part. "late" is a timing: it takes the lab's one timing slot.
cd "$(dirname "$0")" || exit 1; export L=$HOME/kb_data/os/lab W=$HOME/kb_data/os/review_work/l4; mkdir -p out "$W/box"; rm -rf "$W/box"/*; cp *.py *.sh ../../../src/world/job/*.py "$W/box/"
cut3() { awk '/^=== /{f="out/" $2 ".txt"; printf "" > f; next} f{print > f}' "$1"; }
part() { [ -z "$1" ] || [ "$1" = "$2" ]; }; E="--init --env=PYTHONDONTWRITEBYTECODE=1"
part "$1" box && { "$L/box" -n os-l4-all -d "$W/box" -t 280 -x "$E" -- bash in_box.sh > "$W/all.txt" 2> "$W/all.err"; tail -3 "$W/all.err"; cut3 "$W/all.txt"; }
part "$1" ctrlc && { "$L/box" -n os-l4-ctrlc -d "$W/box" -t 300 -x "$E" -- bash in_box_ctrl_c.sh > "$W/cc.txt" 2> "$W/cc.err"; cut3 "$W/cc.txt"; }
part "$1" torchrun && { "$L/box" -n os-l4-torchrun -d "$W/box" -t 300 -x "$E" -- bash in_box_torchrun.sh > "$W/tr.txt" 2> "$W/tr.err"; tail -3 "$W/tr.err"; cut3 "$W/tr.txt"; }
part "$1" docker && { S="bash stop_from_outside.sh"
  { echo "=== number_one"; for i in 1 2 3; do $S 'step 3' - "" python3 no_handler.py; $S 'step 3' - "--init" python3 no_handler.py; $S 'step 3' - "" python3 small_job.py; $S 'step 3' - "" sh start.sh; $S 'step 3' - "--init" sh start.sh; $S 'step 3' - "" sh start_exec.sh; $S 'step 3' - "--init" sh start_exec.sh; $S 'step 3' - "" bash start_trap.sh; $S 'step 3' - "" sh -c "python3 small_job.py"; done; INSIDE="kill -9 1" $S 'step 3' "-t 1" "" python3 no_handler.py
    echo "=== grace"; TAIL=9 $S begins - "" python3 slow_job.py 8 5; TAIL=9 $S begins "-t 20" "" python3 slow_job.py 8 5
    echo "=== problem"; TAIL=3 $S - - "" sh start_log.sh; TAIL=3 $S - - "" sh start_log_exec.sh; } > "$W/docker.txt" 2>&1; cut3 "$W/docker.txt"; }
part "$1" guest && { mkdir -p "$W/g"; cp in_guest.sh "$W/g/"; rm -f "$W/g/slow.img"; "$L/guest" -d "$W/g" -t 200 -D "$W/g/slow.img" -S 256M -- 'bash in_guest.sh' > "$W/guest.txt" 2>&1; rm -f "$W/g/slow.img"; { echo "=== slow_kill"; tr -d '\r' < "$W/guest.txt" | grep -E '^[0-9]+\.[0-9.]+|^(read|fsync|direct):'; } > "$W/guest_cut.txt"; cut3 "$W/guest_cut.txt"; }
part "$1" late && { { echo "=== late"; for i in 1 2 3; do for w in loop sleep call; do echo "start $i"; "$L/timelock" "$L/box" -n os-l4-late -c 4 -t 120 -d "$W/box" -x "$E" -- python3 late.py $w 20; done; done; } 2>&1 | grep -v ^BOX > "$W/late.txt"; cut3 "$W/late.txt"; }
part "$1" loop && "$L/box" -n os-l4-loop -d "$W/box" -m 300m -c 1 -p 32 -t 60 -- bash -c 'python3 --version; for i in 1 2 3; do python3 loop_signal.py plain; python3 loop_signal.py loop; done' > out/loop_signal.txt
ls out
