# From the expert review of lesson 14 (round 1); needs src/model on PYTHONPATH and one card; writes its JSON into the current folder. Results: ../why.json
# the wide GPT stored in bfloat16: sizes of the parameters, and how many intended moves leave them unchanged
import json, torch, sys
from model import *
D='cuda'; b16=torch.bfloat16; torch.set_num_threads(4); f=lambda t:float(f'{t.item():.3g}'); out={}
part=sys.argv[1]
cfg=GPTConfig(d_model=1024,n_head=16,batch_size=64)
if part=='moves':
    m=make_model(cfg,D).to(b16); opt=make_optimizer(m)
    for s in range(300):
        x,y=get_batch(cfg,s,D); m(x,y)[1].backward()
        if s in (0,10,50,100,200,299):
            b=[p.detach().clone() for p in m.parameters()]; opt.step(); p1=[p.detach() for p in m.parameters()]
            st=[opt.state[p] for p in m.parameters()]; t=s+1; r={}
            P=torch.cat([v.flatten() for v in b]).float(); N=torch.cat([v.flatten() for v in p1]).float()
            U=torch.cat([(6e-4*(z['exp_avg'].float()/(1-.9**t))/((z['exp_avg_sq'].float()/(1-.95**t)).sqrt()+1e-8)).flatten() for z in st]).abs()
            gap=torch.where(P==0,torch.tensor(1e-38,device=D),2.**(torch.floor(torch.log2(P.abs().clamp_min(1e-38)))-7))
            i=torch.randint(P.numel(),(1000000,),device=D)
            r=dict(p_abs_quantiles_50_90_99=[f(v) for v in torch.quantile(P[i].abs(),torch.tensor([.5,.9,.99],device=D))],p_max=f(P.abs().max()),median_gap=f(gap[i].median()),median_move=f(U[i].median()),share_move_below_half_gap=f((U<gap/2).float().mean()),share_unchanged=f((P==N).float().mean()),wd_product_factor=1-6e-5,loss=None)
            out[s]=r; print(s,json.dumps(r),flush=True)
        else: opt.step()
        opt.zero_grad()
else:
    B=[get_batch(cfg,s,D) for s in range(300)]
    for lr in (6e-4,2e-4,6e-5):
        for name in ('float32','autocast b16','stored b16'):
            v=[]
            for seed in (0,1):
                cfg.seed=seed; m=make_model(cfg,D); m=m.to(b16) if name=='stored b16' else m; o=make_optimizer(m,lr=lr); L=[]
                for x,y in B:
                    with torch.autocast('cuda',dtype=b16,enabled=name=='autocast b16'): l=m(x,y)[1]
                    l.backward(); o.step(); o.zero_grad(); L.append(l.detach().float())
                v.append(round(torch.stack(L[-50:]).mean().item(),4)); del m,o
            out[f'{lr} {name}']=v; print(lr,name,v,flush=True)
json.dump(out,open(f'stored_wide_{part}.json','w'),indent=1)
