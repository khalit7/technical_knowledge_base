# runs in the lab's container (the PC's kernel); each part is kept as out/<name>.txt by run.sh
cp *.py *.c /tmp; cd /tmp; for i in lookups read_only cpuid; do gcc -O2 -Wall -o $i $i.c; done
echo "=== versions"; uname -r | cut -d- -f1; python3 -V; gcc --version | head -1; ldd --version | head -1; python3 -c 'import numpy, torch; print("numpy", numpy.__version__, "torch", torch.__version__)'
echo "=== two_values"; python3 two_values.py
echo "=== peek"; python3 show.py > s & P=$!; sleep 4; cat s; A=$(cut -d' ' -f1 s); python3 peek.py $A; echo "exit $?"
echo "=== fault"; python3 -X faulthandler peek.py $A; echo "exit $?"; kill $P
echo "=== many"; for i in 1 2 3 4 5 6 7 8 9 10; do python3 show.py > s & P=$!; sleep 1; python3 peek.py $(cut -d' ' -f1 s) > /dev/null 2>&1; echo "exit $?"; kill $P; done
echo "=== read_only"; ./read_only; echo "exit $?"
echo "=== lookups"; for n in 4096 100000000; do strace -f -o t ./lookups $n; echo "$(wc -l < t) lines of strace"; done
echo "=== tables"; for i in 1 2 3 4 5 6 7 8 9 10; do python3 tables.py; done
echo "=== sparse"; python3 sparse.py
echo "=== maps"; python3 maps.py | sed 's/ 00:[0-9a-f]* [0-9]* / /'
echo "=== torch_maps"; python3 -c '
import torch
print("ranges", len(open("/proc/self/maps").readlines()))
for l in open("/proc/self/status"):
    if l.startswith(("VmSize", "VmRSS", "VmPTE")): print(l.strip())'
echo "=== numpy_asks"; strace -e trace=madvise python3 -c '
import numpy as np
a = np.ones(500_000)
print("4,000,000 bytes: made", flush=True)
b = np.ones(1_000_000)
print("8,000,000 bytes: made", flush=True)'
echo "=== torch_asks"; strace -f -e trace=madvise python3 -c '
import torch
print("start", flush=True)
b = torch.ones(1_000_000, dtype=torch.float64)
print("8,000,000 bytes: made", flush=True)'
echo "=== cpuid"; ./cpuid
echo "=== thp"; cat /sys/kernel/mm/transparent_hugepage/enabled
