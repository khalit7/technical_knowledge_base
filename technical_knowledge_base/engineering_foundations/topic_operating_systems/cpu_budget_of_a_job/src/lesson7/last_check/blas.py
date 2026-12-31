"""How many of OpenBLAS's threads get work, by matrix size (CPU time of each thread over 1500 multiplications or 1.5 s)."""
import os,time,numpy as np
np.show_config() if os.environ.get('SHOW') else None
cpu=lambda:{t:int(open(f'/proc/self/task/{t}/schedstat').read().split()[0])/1e6 for t in os.listdir('/proc/self/task')}
for n in (50,100,150,200,300,400,600):
    m=np.random.rand(n,n).astype(np.float32); m@m; time.sleep(.3); a=cpu(); t=time.time(); k=0
    while time.time()-t<1.5: m@m; k+=1
    b=cpu(); d=sorted((b[x]-a.get(x,0) for x in b),reverse=True)
    print(n,'x',n,':',sum(x>.2*d[0] for x in d),'of',len(d),'threads busy;',k,'multiplications; CPU ms:',*[round(x) for x in d[:32]],flush=True)
