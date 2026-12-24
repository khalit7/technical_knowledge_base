# From the expert review of lesson 14 (round 1); needs src/model on PYTHONPATH and one card; writes its JSON into the current folder. Results: ../why.json
import json, torch, time, statistics as st
from torch.profiler import profile, ProfilerActivity
from model import *
D='cuda'; b16=torch.bfloat16; torch.set_num_threads(4); out={}; cfg=GPTConfig(); B=[get_batch(cfg,s,D) for s in range(20)]
for name,dt in (('float32',None),('bfloat16',b16)):
    m=make_model(cfg,D); o=make_optimizer(m)
    def step(x,y):
        with torch.autocast('cuda',dtype=dt or b16,enabled=dt is not None): l=m(x,y)[1]
        l.backward(); o.step(); o.zero_grad()
    for x,y in B: step(x,y)
    T=[];H=[]
    for _ in range(7):
        torch.cuda.synchronize(); t=time.perf_counter(); [step(*b) for b in B]; h=time.perf_counter(); torch.cuda.synchronize(); T.append((time.perf_counter()-t)/20*1000); H.append((h-t)/20*1000)
    with profile(activities=[ProfilerActivity.CUDA]) as pr:
        for b in B[:10]: step(*b)
        torch.cuda.synchronize()
    ev=[e for e in pr.events() if e.device_type.name=='CUDA']; K=[e for e in ev if 'Memcpy' not in e.name and 'Memset' not in e.name]
    out[name]=dict(step_ms=round(st.median(T),3),python_done_ms=round(st.median(H),3),kernels_per_step=len(K)/10,gpu_busy_ms=round(sum(e.device_time for e in K)/1e4,3),copies=sum('opy' in e.name for e in K)/10)
    print(name,json.dumps(out[name]),flush=True)
