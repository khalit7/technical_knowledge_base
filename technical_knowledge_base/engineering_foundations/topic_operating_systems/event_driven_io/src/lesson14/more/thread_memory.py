import os,socket,threading,time,sys
N=int(sys.argv[1])
def mi(): return {l.split(':')[0]:int(l.split()[1]) for l in open('/proc/meminfo')}
prs=[socket.socketpair() for _ in range(N)]
time.sleep(1); a=mi()
for x,y in prs: threading.Thread(target=x.recv,args=(10,),daemon=True).start()
time.sleep(2); b=mi()
print(N,'threads; bytes per thread:',{k:round((b[k]-a[k])*1024/N) for k in ('MemFree','MemAvailable','AnonPages','Slab','SUnreclaim','SReclaimable','KernelStack','PageTables','Percpu')},flush=True); os._exit(0)
