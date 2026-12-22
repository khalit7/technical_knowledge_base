"""Build chase.c and seqread.c and run them pinned to one core: memory latency by working-set size, and one-thread read bandwidth.
Run from src/num: python3 measure_mem.py <empty scratch folder for the two programs>   -> inputs/mem_local.json
Three runs of each; the middle value of every point is kept."""
import datetime, json, re, statistics, subprocess, sys
S = sys.argv[1]
for n in ('chase', 'seqread'): subprocess.run(['cc', '-O2', n + '.c', '-o', f'{S}/{n}'], check=True)
def out(*a): return subprocess.run(['taskset', '-c', '6', *a], capture_output=True, text=True, check=True).stdout
def chase(*a):
    runs = [[(int(l.split()[0]), float(l.split()[1])) for l in out(f'{S}/chase', *a).splitlines()] for _ in range(3)]
    return [{'kib': r[0][0], 'ns': statistics.median(x[1] for x in r)} for r in zip(*runs)]
g = [float(re.match(r'([\d.]+) GB/s', out(f'{S}/seqread')).group(1)) for _ in range(3)]
G = statistics.median(g)
r = {'date': datetime.date.today().isoformat(), 'machine': 'AMD Ryzen 9 9950X (one core), DDR5, Linux 6.8',
     'caches': 'per core: 48 KB L1 data, 1 MB L2; 32 MB L3 shared by 8 cores',
     'method': 'chase.c: dependent loads over a random cyclic permutation of 64-byte lines; ns per load by working-set size',
     'points': chase(), 'points_2mib_pages': chase('huge'),
     'seq_read': {'method': 'seqread.c: one thread sums a 1 GiB array, best of 5 in each of three runs', 'runs_GBps': g, 'GBps': G, 'us_per_MiB': round(1048576 / (G * 1e9) * 1e6, 1)}}
json.dump(r, open('inputs/mem_local.json', 'w'), indent=1); print(json.dumps(r))
