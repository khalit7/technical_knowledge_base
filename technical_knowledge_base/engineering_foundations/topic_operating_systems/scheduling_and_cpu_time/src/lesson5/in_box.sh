# runs inside the container on CPUs $1 (measured), $2, $3, $4 and $5 (the other CPU of $1's core); $6: only these blocks; every block begins with a line "=== name", run.sh cuts the output there
cp *.py *.c /tmp; cd /tmp; S() { echo "=== $1"; }; W() { [ -z "$ONLY" ] || case " $ONLY " in *" $1 "*) ;; *) return 1;; esac; S $1; }; A=$1; B=$2; TW=$5; ONLY=$6
S versions; uname -r | cut -d- -f1; python3 --version; gcc --version | head -1
gcc -O2 -Wall -o wake wake.c || exit 1
if W puzzle; then for i in 1 2 3 4 5; do echo "- alone"; taskset -c $A python3 busy.py trainer; echo "- two busy"; taskset -c $A python3 busy.py trainer & taskset -c $A python3 busy.py evaluator; wait; echo "- busy and waiting"; taskset -c $A python3 busy.py trainer & taskset -c $A python3 keys.py; wait; done; fi
if W watch; then for i in 1 2 3; do python3 watch.py $A $B; done; fi
if W switches; then for i in 1 2 3; do echo "- alone"; taskset -c $A python3 switches.py trainer busy; echo "- two busy"; taskset -c $A python3 switches.py trainer busy & taskset -c $A python3 switches.py evaluator busy; wait; echo "- busy and waiting"; taskset -c $A python3 switches.py trainer busy & taskset -c $A python3 switches.py notebook waits; wait; done; fi
if W shares; then for i in 1 2; do python3 shares.py $A 0 1 5 10 19; done; nice -n 19 taskset -c $A python3 busy.py alone19; fi
if W wake; then for i in 1 2 3; do ./wake $A 2 0.02; done; ./wake $A 0 0.02; for i in 1 2 3; do ./wake $A 2 1; done; fi
if W moves; then for i in 1 2 3; do echo "- 2 programs, 1 CPU"; python3 moves.py 2 $A; echo "- 2 programs, 4 CPUs"; python3 moves.py 2 $A,$2,$3,$4; echo "- 3 programs, 2 CPUs"; python3 moves.py 3 $A,$2; done; for i in 1 2 3 4 5; do for p in $A,$2 $3,$4 $2,$3; do echo "- 3 programs, 2 CPUs"; python3 moves.py 3 $p; done; done; fi
if W own; then grep ctxt /proc/self/status; fi
if W twin; then for i in 1 2 3; do echo "- the other CPU idle"; taskset -c $A python3 busy.py trainer; echo "- the other CPU busy"; taskset -c $TW python3 -c "while True: pass" & h=$!; taskset -c $A python3 busy.py trainer; kill $h; wait $h; done; fi
if W turns; then python3 turns.py $A 0 5 10 19; fi
if W threads; then python3 threads.py $A,$2,$3,$4; fi
