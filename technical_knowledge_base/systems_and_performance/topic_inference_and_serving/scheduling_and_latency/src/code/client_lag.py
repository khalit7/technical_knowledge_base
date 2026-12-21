"""(From the round 1 expert review.) Client lag: regenerate each open-loop run's intended Poisson schedule (serve_lib._drive: Random(seed).expovariate(rate),
seed = seed_for('l5_open', rate, rep)) and compare with the recorded send stamps."""
import json, random, hashlib, numpy as np
import os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'runs') + '/'
def seed_for(*parts): return int(hashlib.sha256("/".join(map(str, parts)).encode()).hexdigest()[:8], 16)
def sched(seed,rate,n):
    rng=random.Random(seed); t=0; out=[]
    for _ in range(n): t+=rng.expovariate(rate); out.append(t)
    return np.array(out)
for rate in (2,8,12,14,15,16,18):
    d=json.load(open(R+f'l5_open_r{rate}.json'))
    for rep,r in enumerate(d['repeats']):
        s=np.array([x[0] for x in r['requests']],dtype=float); n=len(s)
        plan=sched(seed_for('l5_open',rate,rep),rate,n)
        lag=(s-plan)*1e3; lag-=np.min(lag)   # remove the constant offset between t0 and task creation
        print(rate,rep,'lag ms: median %.2f p99 %.1f max %.1f'%(np.median(lag),np.percentile(lag,99),lag.max()), 'corr check first5', np.round(s[:3]-plan[:3],4))
co=json.load(open(R+'l5_co.json'))
for rep,r in enumerate(co['repeats']):
    o=r['open']; s=np.array([x[0] if x[0] is not None else np.nan for x in o['requests']]); plan=sched(seed_for('l5_co_open',rep),o['rate'],len(s))
    lag=(s-plan)*1e3; lag-=np.nanmin(lag); a,b=o['stall_s']
    print('co open',rep,'lag median %.2f max %.1f; sent in stall %d planned in stall %d'%(np.nanmedian(lag),np.nanmax(lag),np.sum((s>=a)&(s<b)),np.sum((plan>=a)&(plan<b))))
