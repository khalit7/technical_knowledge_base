"""Two programs in one group: A with 6 loops, B with 2, limit 4; CPUs each got. Then A or B at nice 10."""
import multiprocessing as mp, os, time
def busy(n):
    os.nice(n)
    while True: pass
used=lambda ps:sum(int(open(f'/proc/{p.pid}/schedstat').read().split()[0]) for p in ps)/1e9
for na,nb in ((0,0),(0,10),(10,0)):
    A=[mp.Process(target=busy,args=(na,),daemon=True) for _ in range(6)]; B=[mp.Process(target=busy,args=(nb,),daemon=True) for _ in range(2)]
    [p.start() for p in A+B]; time.sleep(1); a,b,t=used(A),used(B),time.time(); time.sleep(5); c=time.time()-t
    print(f'nice A {na} B {nb}: A {(used(A)-a)/c:.2f} CPUs, B {(used(B)-b)/c:.2f} CPUs',flush=True); [p.kill() for p in A+B]; [p.join() for p in A+B]
