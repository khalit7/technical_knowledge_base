# From the expert review of lesson 14 (round 2); needs src/model on PYTHONPATH and (all but inf_in_adamw.py) one card; writes into the current folder. Results: ../why.json
import torch
for kw in ({'foreach':False},{'foreach':True},{'fused':True}):
    p=torch.nn.Parameter(torch.ones(4)); o=torch.optim.AdamW([p],lr=6e-4,**kw)
    p.grad=torch.tensor([.1,float('inf'),-float('inf'),float('nan')]); o.step(); s=o.state[p]
    print(kw,p.data.tolist(),'m',s['exp_avg'].tolist(),'v',s['exp_avg_sq'].tolist())
    p.grad=torch.full((4,),.1); o.step(); print('  next step, good slopes',p.data.tolist())
p=torch.nn.Parameter(torch.ones(2)); o=torch.optim.SGD([p],lr=.1); p.grad=torch.tensor([.1,float('inf')]); o.step(); print('SGD',p.data.tolist())
p=torch.nn.Parameter(torch.ones(2)); p.grad=torch.tensor([.1,float('inf')]); print('clip',torch.nn.utils.clip_grad_norm_([p],1.),p.grad)
print('gaps', torch.finfo(torch.bfloat16).eps, [ (v, torch.nextafter(torch.tensor(v,dtype=torch.bfloat16),torch.tensor(9.,dtype=torch.bfloat16)).item()-torch.tensor(v,dtype=torch.bfloat16).item()) for v in (.01,.5,1.,2.)])
print('f16 60,-12 billionths',torch.tensor([60e-9,-12e-9,24e-9,30e-9]).to(torch.float16).tolist())
