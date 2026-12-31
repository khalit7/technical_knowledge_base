"""model held nearly always, by computing (Python) or by sleeping; how many steps does the saver wait? argv: mode(sleep|py|torch) saves limit"""
import sys,threading,time,os
model=threading.Lock(); log=threading.Lock(); step=0; w=[]; mode=sys.argv[1]; S=int(sys.argv[2]); LIM=float(sys.argv[3]); out=open('/dev/null','w'); done=False; since=None
if mode=='torch':
    import torch; torch.set_num_threads(2); a=torch.randn(700,700)
def saver():
    global done,since
    for i in range(S):
        time.sleep(0.05+0.0013*(i%7)); a0=time.monotonic(); s0=step; since=a0,s0
        with model:
            w.append((time.monotonic()-a0,step-s0)); since=None
            with log: time.sleep(0.02)
    done=True
threading.Thread(target=saver,daemon=True).start(); T=time.monotonic()
while not done and time.monotonic()-T<LIM:
    with model:
        if mode=='sleep': time.sleep(0.005)
        elif mode=='py': sum(range(200000))
        else: a@a
        step+=1
        with log: print("step",step,file=out,flush=True)
q=sorted(x for x,_ in w); n=sorted(k for _,k in w)
print(mode,'cpus',len(os.sched_getaffinity(0)),'saves',len(q),*(['wait ms median %.1f p90 %.1f max %.1f'%(q[len(q)//2]*1e3,q[len(q)*9//10]*1e3,q[-1]*1e3),'steps median',n[len(n)//2],'p90',n[len(n)*9//10],'max',n[-1],'hist>1:',sum(k>1 for k in n)] if q else []),'steps',step,'still waiting %.1fs %d steps'%(time.monotonic()-since[0],step-since[1]) if since else '',flush=True); os._exit(0)
