# From the expert review of lesson 14 (round 2); needs src/model on PYTHONPATH and (all but inf_in_adamw.py) one card; writes into the current folder. Results: ../why.json
import torch, json
from model import *
D='cuda'; f=lambda t:float(f'{float(t):.3g}')
# single products and sums
for mode in ('highest','high'):
    torch.set_float32_matmul_precision(mode); torch.manual_seed(0)
    for sc in (1,2.4e-8,1e-20,1e-36,1e-41):
        a=torch.randn(512,512,device=D)*sc; b=torch.randn(512,512,device=D); c=a@b; r=a.double()@b.double()
        print(mode,sc,'zeros',(c==0).sum().item(),'rel err',f((c-r).norm()/r.norm()),flush=True)
f16=torch.float16
# the real model: lost slopes in the state where float16 loses 23% (step 10 and 100 of the float16 run)
cfg=GPTConfig(d_model=1024,n_head=16,batch_size=64); m=make_model(cfg,D); o=make_optimizer(m)
def g(x,y,dt,mode):
    torch.set_float32_matmul_precision(mode); m.zero_grad()
    with torch.autocast('cuda',dtype=dt or f16,enabled=dt is not None): m(x,y)[1].backward()
    r=torch.cat([p.grad.flatten() for p in m.parameters()]); m.zero_grad(); return r
for s in range(101):
    x,y=get_batch(cfg,s,D)
    if s in (10,100):
        a=g(x,y,None,'highest')
        for n,b in (('TF32',g(x,y,None,'high')),('float16',g(x,y,f16,'highest'))):
            z=a!=0; print(s,n,'lost',f(((b==0)&z).sum()/z.sum()),'cos',f(torch.dot(a,b)/a.norm()/b.norm()),'sign ok of the rest',f((a.sign()==b.sign())[(b!=0)&z].float().mean()),flush=True)
    torch.set_float32_matmul_precision('highest')
    with torch.autocast('cuda',dtype=f16): m(x,y)[1].backward()
    o.step(); o.zero_grad()
