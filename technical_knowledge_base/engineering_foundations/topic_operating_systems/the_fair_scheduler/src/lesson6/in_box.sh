# runs inside the container on CPU $1 ($2: only these blocks); every block begins with a line "=== name", run.sh cuts the output there
cp *.py *.c /tmp; cd /tmp; A=$1; ONLY=$2; W() { [ -z "$ONLY" ] || case " $ONLY " in *" $1 "*) ;; *) return 1;; esac; echo "=== $1"; }
gcc -O2 -Wall -o wake wake.c || exit 1
if W versions; then uname -r | cut -d- -f1; python3 --version; gcc --version | head -1; fi
if W puzzle; then for i in 1 2 3; do echo "- nice"; taskset -c $A python3 share.py trainer:0:0 evaluator:5:0; echo "- late"; taskset -c $A python3 share.py trainer:0:0 evaluator:0:3; done; fi
if W nice; then for i in 1 2 3; do for w in "trainer:0:0 evaluator:1:0" "trainer:0:0 evaluator:5:0" "trainer:5:0 evaluator:10:0" "trainer:10:0 evaluator:15:0" "trainer:0:0 evaluator:5:0 notebook:10:0"; do echo "- $w"; taskset -c $A python3 share.py $w; done; done; fi
if W by_hand; then python3 by_hand.py; fi
if W vclock; then for i in 1 2 3; do python3 vclock.py $A; done; fi
if W wake; then for w in 0.02 0.4 1 1.5; do for i in 1 2 3; do ./wake $A 2 $w; done; done; fi
if W ask; then for i in 1 2 3; do ./wake $A 2 0.4 100; done; fi
if W turns; then for n in "0 0" "0 5" "0 0 5" "0 0 0 0 0 0 0 0"; do for i in 1 2 3; do echo "- nice $n"; python3 turns.py $A $n; done; done; fi
if W realtime; then chrt -f 10 true 2>&1; echo "exit code $?"; cat /proc/sys/kernel/sched_rt_period_us /proc/sys/kernel/sched_rt_runtime_us; fi
