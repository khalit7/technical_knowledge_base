# runs in the lab's container (the PC's kernel 6.8, at most 1.5 GB of memory); run.sh keeps each part as out/<name>.txt
cp *.py *.c /tmp; cd /tmp; L=/usr/lib/x86_64-linux-gnu
if [ "$1" = other ]; then   # section 7, in a container of its own
pre() { case $1 in glibc) echo;; jemalloc) echo $L/libjemalloc.so.2;; mimalloc) echo $L/libmimalloc.so.3;; tcmalloc) echo $L/libtcmalloc_minimal.so.4;; esac; }
for a in glibc jemalloc mimalloc tcmalloc; do ( export LD_PRELOAD=$(pre $a); for i in 1 2 3; do for m in mixed asleep; do for k in 10 0; do python3 other.py $k $m; done; done; done > /tmp/other_$a.out ) & done; wait   # the four side by side, about 2.7 minutes
for a in glibc jemalloc mimalloc tcmalloc; do echo "=== other_$a"; LD_PRELOAD=$(pre $a) python3 threads.py | tail -1; LD_PRELOAD=$(pre $a) python3 piece_sizes.py; cat /tmp/other_$a.out; done
exit; fi
echo "=== versions"; uname -r | cut -d- -f1; python3 -V; ldd --version | head -1; dpkg-query -W -f '${Package} ${Version}\n' libjemalloc2 libmimalloc3 libtcmalloc-minimal4t64; nproc
echo "=== puzzle"; python3 puzzle.py
echo "=== puzzle_again"; python3 puzzle.py; python3 puzzle.py
for w in library kernel; do echo "=== two_ways_$w"; python3 two_ways.py $w; strace --seccomp-bpf -e trace=brk,mmap,getrandom python3 two_ways.py $w 2>&1 | sed '1,/, 1000, 0)/d' | grep -o '^brk\|^mmap' | sort | uniq -c; done
echo "=== reuse"; gcc -O2 -Wall -o reuse reuse.c; ./reuse
echo "=== reuse_calls"; strace -e trace=brk,mmap ./reuse 2>&1 >/dev/null | tail -3
echo "=== keep"; for k in 0 -1 100 40 10 4; do python3 keep.py $k; done
for s in 1000000 100000000; do echo "=== again_$s"; python3 again.py $s; done
echo "=== again_calls"; strace -e trace=brk,mmap,munmap,getrandom,write python3 again.py 1000000 2>&1 | sed '1,/^brk.*NULL/d' | sed -n '/^mmap(NULL, 1003520/,$p' | sed 's/getrandom(.*, 1000000, 0)/getrandom(..., 1000000, 0)/'
echo "=== grow_step"; strace --seccomp-bpf -e trace=brk python3 -c "
import os
r = [os.urandom(1000) for i in range(200_000)]
os._exit(0)" 2>&1 | grep -c '^brk'
echo "=== names"; python3 names.py
echo "=== arenas"; python3 arenas.py
echo "=== threads"; python3 threads.py
echo "=== threads_one"; MALLOC_ARENA_MAX=1 python3 threads.py
for k in leak cache holes; do echo "=== service_$k"; python3 service.py $k; done
echo "=== apart"; for k in turn first array; do python3 apart.py $k; done
echo "=== late"; python3 late.py
echo "=== freed_large"; for s in 100000000 1000000; do echo "freed $s, then 200000 bytes:" $(strace -e trace=brk,mmap,getrandom python3 -c "
import os
b = os.urandom($s); del b; c = os.urandom(200_000); os._exit(0)" 2>&1 | grep -B1 'getrandom(.*, 200000, ' | grep -o '^mmap(NULL, [0-9]*\|^brk\|^munmap\|^getrandom(.*, [0-9]*,' | sed 's/getrandom(.*, /getrandom /' | tr '\n' ' '); done
echo "=== holes"; for a in "1000 180000" "9000 19000" "9400 19000" "10000 19000"; do python3 holes.py $a; done
echo "=== who_grew"; python3 who_grew.py
echo "=== part3"; python3 part3.py
echo "=== kept_losses"; for k in keep backward item no_grad; do python3 kept_losses.py $k; done
for k in what_is_seen threads_end top_of_heap; do echo "=== $k"; python3 $k.py; done
