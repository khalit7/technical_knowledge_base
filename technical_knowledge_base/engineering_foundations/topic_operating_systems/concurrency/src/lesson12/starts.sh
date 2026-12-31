# Section 3, in the container; $1 $2: two CPUs. 300 fresh starts of race.c's loop, sorted by result; then a single add instruction on one CPU and on two
G="gcc -O2 -Wall -pthread"; $G -o /tmp/o overlap.c; $G -DN=1000000000 -o /tmp/ol overlap.c; $G -DONE -DN=1000000000 -o /tmp/o1 overlap.c; $G -DONE -o /tmp/o2 overlap.c
for i in $(seq 300); do taskset -c $1,$2 /tmp/o; done > /tmp/l; echo "$(grep -c wrong /tmp/l) of 300 starts wrong"; cut -d' ' -f2- /tmp/l | sort | uniq -c
[ "$3" ] || exit 0
echo "- one CPU, 1,000 million additions, one add instruction each"; for i in 1 2 3 4 5; do taskset -c $1 /tmp/o1; done
echo "- two CPUs, 1 million additions, one add instruction each"; for i in 1 2 3 4 5; do taskset -c $1,$2 /tmp/o2; done
