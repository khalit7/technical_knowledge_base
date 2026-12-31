# runs in the lab's container (the PC's kernel 6.8, at most 2.1 GB of memory); run.sh keeps each part as out/<name>.txt
cp *.py /tmp; cd /tmp
echo "=== versions"; uname -r | cut -d- -f1; python3 -V; python3 -c 'import numpy, torch; print("numpy", numpy.__version__, "torch", torch.__version__)'; cat /sys/fs/cgroup/memory.max /proc/sys/vm/overcommit_memory
echo "=== ten_gb"; python3 ten_gb.py
echo "=== promise_too_much"; python3 promise_too_much.py 2>&1 | tail -1
echo "=== first_touch_huge"; for i in 1 2 3; do python3 first_touch.py; done
export NUMPY_MADVISE_HUGEPAGE=0
echo "=== first_touch"; python3 first_touch.py
echo "=== read_zeros"; python3 read_zeros.py
python3 make_data.py data.bin
echo "=== one_row"; python3 one_row.py
echo "=== one_row_calls"; strace -P data.bin -e trace=openat,read,pread64,mmap python3 one_row.py 2>&1 | grep 'data.bin"\|^mmap\|^p*read'
echo "=== all_rows"; for i in 1 2 3; do python3 all_rows.py; done
echo "=== shared"; python3 shared.py
echo "=== fork_copy"; python3 fork_copy.py
echo "=== counter"; python3 counter.py
echo "=== read_a_list"; python3 read_a_list.py
unset NUMPY_MADVISE_HUGEPAGE
for k in list array; do for m in fork forkserver; do echo "=== workers_${k}_$m"; python3 workers.py $k $m; done; done
echo "=== huge_pieces"; for i in 1 2 3 4 5 6; do python3 huge_pieces.py; done
echo "=== walk_small"; python3 walk_small.py
echo "=== tensor_data"; python3 tensor_data.py
echo "=== name_sizes"; python3 -c "
import sys, numpy as np
n = '/data/shard_0000/sample_00000000.jpg'
print(len(n), 'characters; the object', sys.getsizeof(n), 'bytes; in an array', np.array([n], dtype='S').itemsize, 'bytes; a float object', sys.getsizeof(0.5), 'bytes')"
echo "=== modes"; for m in r r+ c; do python3 -c "
import sys, numpy as np
np.full(1024, 3.0, dtype='float32').tofile('small.bin')
table = np.memmap('small.bin', dtype='float32', mode=sys.argv[1])
try: table -= table.mean()
except ValueError as e: print(e)
print(sys.argv[1], 'the table', float(table[0]), 'the file', float(np.fromfile('small.bin', dtype='float32')[0]))" $m; done
echo "=== pickled"; python3 -c "
import pickle, numpy as np
print(len(pickle.dumps(np.memmap('data.bin', dtype=np.float32, mode='r'))))"
python3 -c "
import torch
torch.save({f'layer {i}': torch.ones(12_500_000) for i in range(4)}, 'ckpt.pt')"
for h in read map; do echo "=== load_$h"; python3 load.py $h; done
echo "=== load_calls"; strace -P ckpt.pt -e trace=openat,mmap python3 load.py map 2>&1 | grep '^mmap'
echo "=== cut"; python3 cut.py; echo "exit $?"
