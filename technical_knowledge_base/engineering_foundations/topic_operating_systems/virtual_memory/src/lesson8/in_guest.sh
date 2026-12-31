# runs as root in the lab's virtual machine; huge pages set as on the PC ("madvise": only for programs that ask)
echo madvise > /sys/kernel/mm/transparent_hugepage/enabled
for i in walk far read_only null_call; do gcc -O2 -Wall -o /tmp/$i $i.c; done
n() { perf stat -x, -e dTLB-load-misses -o /tmp/p "$@" > /tmp/o; grep dTLB /tmp/p | cut -d, -f1; }     # how often the page table was read during a program
want() { case " ${ONLY:-frames segfault_log walk far} " in *" $1 "*) echo "=== $1";; *) false;; esac; }     # ONLY="walk far" runs only these parts
want frames && python3 frames.py
want segfault_log && {
python3 show.py > /tmp/s & sleep 1; python3 peek.py $(cut -d' ' -f1 /tmp/s) 2>&1; /tmp/read_only 2>&1; /tmp/null_call 2>&1; dmesg | grep segfault; }
want walk && for i in 1 2 3 4 5 6; do for p in small huge; do for w in none rows columns; do echo "$p $w $(n /tmp/walk $w $p)"; done; done; done
want far && for i in 1 2 3; do for k in 16 1024 2048 4096 8192 16384 32768 131072; do for r in 0 10000000; do echo "$k small $r $(n /tmp/far $k small $r 1)"; done; done; for r in 0 10000000; do echo "131072 huge $r $(n /tmp/far 131072 huge $r 1)"; done; done
true
