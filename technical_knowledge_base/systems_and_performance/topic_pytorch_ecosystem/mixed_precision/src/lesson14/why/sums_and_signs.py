# From the expert review of lesson 14 (round 2); needs src/model on PYTHONPATH and (all but inf_in_adamw.py) one card; writes into the current folder. Results: ../why.json
# why are fewer than half of the surviving signs right? seeds 0..2; float16 run, and the same test on a model trained in float32
import sys, json, torch
from model import *
f16=torch.float16; D='cuda'; torch.set_num_threads(4); T=2.**-25; f=lambda t:float(f'{float(t):.3g}'); out={}
def fwd(m,x,y,dt):
    with torch.autocast('cuda',dtype=dt or f16,enabled=dt is not None): return m(x,y)[1]
for train in ('f16','f32'):
  for seed in (0,1,2):
    cfg=GPTConfig(d_model=1024,n_head=16,batch_size=64,seed=seed); m=make_model(cfg,D); o=make_optimizer(m)
    mods={n:z for n,z in m.named_modules() if isinstance(z,torch.nn.Linear) and '.mlp.' in n}
    def G(x,y,dt):
        d={};h=[z.register_forward_hook(lambda mo,a,ou,n=n:(ou.register_hook(lambda g:d.__setitem__(n,g.detach().float())),None)[1]) for n,z in mods.items()]
        m.zero_grad(); fwd(m,x,y,dt).backward(); [z.remove() for z in h]; g={n:z.weight.grad.clone() for n,z in mods.items()}; m.zero_grad(); return g,d
    for s in range(201):
        x,y=get_batch(cfg,s,D)
        if s in (50,80,90,100,110,150,200):
            a,da=G(x,y,None); b,db=G(x,y,f16); ok=n=0; per={}; rank=[]
            for k in a:
                z=b[k]!=0; c=((a[k].sign()==b[k].sign())&z).sum().item(); ok+=c; n+=z.sum().item()
                per[k[7:]]=round(c/max(1,z.sum().item()),2)
            w=torch.cat([(a[k]*b[k]).flatten() for k in a]).sum()/(torch.cat([a[k].flatten() for k in a]).norm()*torch.cat([b[k].flatten() for k in a]).norm())
            k='blocks.3.mlp.proj'; d=da[k].reshape(-1,1024); keep=d.abs()>=T; K=(d*keep).sum(0); Lo=(d*~keep).sum(0)
            sv=torch.linalg.svdvals(a[k][:, ::4]); r=dict(sign_ok=round(ok/n,3),share0=round(1-n/sum(z.numel() for z in a.values()),3),cos=f(w),per=per,energy_first_direction=f(sv[0]**2/(sv**2).sum()),
              pieces=dict(kept=f(keep.float().mean()),kept_med=f(d[keep].abs().median()),lost_med=f(d[~keep].abs().median()),kept_and_lost_sum_opposite=f((K*Lo<0).float().mean()),lost_sum_larger=f((Lo.abs()>K.abs()).float().mean()),sum_flips=f(((K+Lo)*K<0).float().mean()),abs_true_over_abs_kept=f((K+Lo).abs().median()/K.abs().median())))
            out[f'{train} {seed} {s}']=r; print(train,seed,s,json.dumps(r),flush=True)
        fwd(m,x,y,f16 if train=='f16' else None).backward(); o.step(); o.zero_grad()
json.dump(out,open('sums_and_signs.json','w'),indent=1)
