"""N endless loops for 5 s: throttled_usec per stopped period."""
import multiprocessing as mp, sys, time
stat=lambda:{k:int(v) for k,v in (l.split() for l in open('/sys/fs/cgroup/cpu.stat'))}
def busy():
    while True: pass
n=int(sys.argv[1]); ps=[mp.Process(target=busy,daemon=True) for _ in range(n)]
[p.start() for p in ps]; time.sleep(1); a=stat(); time.sleep(5); b=stat(); d={k:b[k]-a[k] for k in a}
print(n,'loops: stopped',d['nr_throttled'],'of',d['nr_periods'],'; stopped CPU time per stopped period %.0f ms'%(d['throttled_usec']/1e3/max(1,d['nr_throttled'])))
