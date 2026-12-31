"""Count the system calls of each phase in a trace of launches.py (strace -f). usage: count.py trace.txt"""
import re, sys, collections
C = collections.OrderedDict(); cur = "before"; main = None; seen = collections.Counter()
for l in open(sys.argv[1], errors="replace"):
    m = re.match(r"(\d+)\s+(?:[\d.]+ )?(.*)", l)
    if not m: continue
    pid, r = m[1], m[2]; main = main or pid
    k = re.search(r'write\(\d+, "MARK (\w+)"', r)
    if k: seen[k[1]] += 1; cur = k[1] + ("" if seen[k[1]] == 1 else "_again"); continue
    k = re.match(r"(\w+)\(", r)
    if k and k[1] != "write_mark": C.setdefault(cur, collections.Counter())[(k[1], "main" if pid == main else "other")] += 1
for p in C:
    c = C[p]; M = sum(v for (n, w), v in c.items() if w == "main"); O = sum(c.values()) - M
    print(f"{p:<20} main thread {M:6}  other threads {O:5}  | " + ", ".join(f"{n}{'' if w == 'main' else '*'} {v}" for (n, w), v in c.most_common(7)))
