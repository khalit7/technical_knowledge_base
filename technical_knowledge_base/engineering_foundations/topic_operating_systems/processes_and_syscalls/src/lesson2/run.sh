#!/bin/bash
# bash run.sh   every run of lesson 2 in the lab's container (kernel 6.8 of this PC); out/<name>.txt keeps what each printed. A run on the PC itself: orphan_pc, default_314.
cd "$(dirname "$0")" || exit 1; L=$HOME/kb_data/os/lab; W=$HOME/kb_data/os/review_work/l2; mkdir -p out "$W"
cut3() { awk '/^=== /{f="out/" $2 ".txt"; printf "" > f; next} f{print > f}' "$1"; }
rm -rf "$W/box"; mkdir -p "$W/box"; cp *.py *.c in_box.sh "$W/box/"; cp -r ../../../src/world/job "$W/box/job"
"$L/box" -n os-l2-all -d "$W/box" -t 295 -x --init -- sh -c "cp -r job /job; bash in_box.sh" > "$W/all.txt" 2> "$W/all.err"; tail -3 "$W/all.err"; cut3 "$W/all.txt"
{ echo "=== number_one"; "$L/box" -n os-l2-one -d "$W/box" -- python3 as_number_one.py 2>/dev/null; echo "=== number_one_init"; "$L/box" -n os-l2-init -d "$W/box" -x --init -- python3 as_number_one.py 2>/dev/null
  echo "=== never_wait"; "$L/box" -n os-l2-never -p 50 -t 20 -d "$W/box" -- python3 never_wait.py 2>&1 | grep -v '^BOX' | tail -9
  echo "=== default_314"; "$HOME"/kb_data/os/world/py/cpython-3.14.3*/bin/python3.14t -c 'import sys, multiprocessing as m; print(sys.version.split()[0], m.get_start_method())'
  # does a worker of 3.14.3's forkserver start with the main module's imports already done? (a module that says when it is imported stands in for torch)
  echo "=== preload_314"; mkdir -p "$W/p314"; printf 'import os\nprint("imported in process", os.getpid(), flush=True)\n' > "$W/p314/heavy.py"; for m in spawn forkserver; do sed "s/, torch\$/, heavy/; /preload/d; s/forkserver\")/$m\")/" workers.py > "$W/p314/m.py"; echo "$m:"; (cd "$W/p314"; "$HOME"/kb_data/os/world/py/cpython-3.14.3*/bin/python3.14t -B m.py | sed 's/process [0-9]*/process .../'); done
  echo "=== no_guard_314"; cp no_guard_default.py "$W/p314/"; for i in 1 2 3; do (cd "$W/p314"; "$HOME"/kb_data/os/world/py/cpython-3.14.3*/bin/python3.14t -B no_guard_default.py 2>&1 | grep '^ *[A-Za-z]*Error' ); done
  echo "=== numpy_threads"; nice -n 15 "$HOME"/tech_knowledge_base/.venv/bin/python3 -c 'import numpy
print("numpy", numpy.__version__, "from pip on the PC, threads after the import:", open("/proc/self/status").read().split("Threads:")[1].split()[0])'
  echo "=== orphan_pc"; python3 -c 'import os, time
if os.fork() == 0:
    time.sleep(.5); p = os.getppid(); print("the new parent is number", "1" if p == 1 else "(not 1)", "named", open(f"/proc/{p}/comm").read().strip(), flush=True); os._exit(0)'; sleep 1
} > "$W/more.txt" 2>&1; cut3 "$W/more.txt"; ls out
