"""Which calls of the whole command  python3 -c "import torch"  ask about a file in the Python folders (named as arguments). Reads a trace made with strace -y (a path beside each open number)."""
import collections, re, sys
n = 0; where = collections.Counter(); all_ = collections.Counter()
for l in open(sys.argv[1]):
    m = re.match(r'(\w+)\(', l)
    if not m: continue
    n += 1; all_[m[1]] += 1
    if any(d in l for d in sys.argv[2:]): where[m[1]] += 1
trip = {k: where[k] for k in ('newfstatat', 'openat', 'read', 'pread64', 'getdents64', 'readlink') if where[k]}
print(n, 'calls in all; in the Python folder', sum(where.values()), dict(where.most_common(12)))
print('that need an answer from the disk of the folder, at most:', sum(trip.values()), trip)
