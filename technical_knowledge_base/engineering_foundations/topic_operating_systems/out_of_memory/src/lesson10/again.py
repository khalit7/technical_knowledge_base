import mmap,os,time,signal
MB=10**6
def ev(): return {k:int(v) for k,v in (l.split() for l in open('/sys/fs/cgroup/memory.events'))}
def rss(p):
    try: return round(sum(int(l.split()[1])*1024/1e6 for l in open(f'/proc/{p}/status') if l.startswith('VmRSS')))
    except OSError: return None
base=os.fork()
if base==0:
    d=mmap.mmap(-1,200*MB,flags=mmap.MAP_PRIVATE|mmap.MAP_ANONYMOUS); [d.write(b'x'*MB) for _ in range(200)]
    for i in range(3):
        if os.fork()==0:
            s=0
            for a in range(0,200*MB,4096): s+=d[a]
            time.sleep(100); os._exit(0)
    time.sleep(100); os._exit(0)
time.sleep(4)
g=os.fork()
if g==0:
    k=[]
    for i in range(int(os.environ.get('GROW','190'))//5): k.append(b'g'*(5*MB)); time.sleep(.03)
    time.sleep(100)
def procs(): return {p:rss(p) for p in os.listdir('/proc') if p.isdigit() and int(p)>1}
print('before',ev()['oom_kill'],procs(),flush=True)
last=0
for i in range(600):
    e=ev()
    if e['oom_kill']!=last:
        last=e['oom_kill']; print(f'{i/100:.2f}s oom {e["oom"]} oom_kill {last} current {int(open("/sys/fs/cgroup/memory.current").read())/1e6:.0f}',{p:r for p,r in procs().items() if r},flush=True)
    time.sleep(.01)
print('end',ev(),{p:r for p,r in procs().items() if r})
