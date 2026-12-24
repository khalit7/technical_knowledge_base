# From the expert review of lesson 14 (round 1); needs src/model on PYTHONPATH and one card; writes its JSON into the current folder. Results: ../why.json
import json, torch, time, statistics as st, subprocess
from collections import defaultdict
from torch.profiler import profile, ProfilerActivity
from model import *
D='cuda'; b16=torch.bfloat16; torch.set_num_threads(4); out={}
cfg=GPTConfig(d_model=1024,n_head=16,batch_size=64); B=[get_batch(cfg,s,D) for s in range(10)]
for name,(dt,p) in {'float32':(None,'highest'),'TF32':(None,'high'),'bfloat16':(b16,'highest'),'bfloat16+TF32':(b16,'high')}.items():
    torch.set_float32_matmul_precision(p); print(name,'allow_tf32',torch.backends.cuda.matmul.allow_tf32)
    m=make_model(cfg,D); o=make_optimizer(m)
    def step(x,y):
        with torch.autocast('cuda',dtype=dt or b16,enabled=dt is not None): l=m(x,y)[1]
        l.backward(); o.step(); o.zero_grad()
    for x,y in B[:5]: step(x,y)
    with profile(activities=[ProfilerActivity.CUDA,ProfilerActivity.CPU]) as pr:
        for x,y in B[5:]: step(x,y)
        torch.cuda.synchronize()
    r={}
    for e in pr.key_averages():
        t=e.self_device_time_total
        if t>0: r[e.key]=(round(t/5000,3),e.count/5)
    top=sorted(r.items(),key=lambda z:-z[1][0])[:22]; out[name]=dict(sum_ms=round(sum(v[0] for v in r.values()),2),top=top); print(name,out[name]['sum_ms']); [print('   ',k[:110],v) for k,v in top]
    del m,o
# the matmul alone
x=torch.randn(4096,1024,device=D); w=torch.randn(1024,1024,device=D); w4=torch.randn(1024,4096,device=D)
for nm,a,b in (('4096x1024 @ 1024x1024',x,w),('4096x1024 @ 1024x4096',x,w4),('8192^2',torch.randn(8192,8192,device=D),torch.randn(8192,8192,device=D))):
    for name,(d,p) in {'float32':(torch.float32,'highest'),'TF32':(torch.float32,'high'),'bfloat16':(b16,'high')}.items():
        torch.set_float32_matmul_precision(p); A,C=a.to(d),b.to(d); T=[]
        n=3 if a.shape[0]==8192 else 100
        for _ in range(7):
            torch.cuda.synchronize(); t=time.perf_counter()
            for _ in range(n): A@C
            torch.cuda.synchronize(); T.append((time.perf_counter()-t)/n*1000)
        out[nm+' '+name]=round(st.median(T),4); print(nm,name,out[nm+' '+name],'ms',round(2*a.shape[0]*a.shape[1]*b.shape[1]/st.median(T)/1e9,1),'TFLOP/s',flush=True)
json.dump(out,open(f'matmul_kernels.json','w'),indent=1)
