# From the expert review of lesson 14 (round 2); needs src/model on PYTHONPATH and (all but inf_in_adamw.py) one card; writes into the current folder. Results: ../why.json
# why does storing in bfloat16 hurt at 6e-5 and not at 2e-4? where is the rounding, and how much of the intended update arrives
import sys, json, torch
from model import *
lr=float(sys.argv[1]); D='cuda'; b16=torch.bfloat16; torch.set_num_threads(4); out={}; f=lambda t:float(f'{float(t):.3g}')
cfg=GPTConfig(d_model=1024,n_head=16,batch_size=64)
def rnd(ps):
    for p in ps: p.copy_(p.to(b16).float())
for name in ('float32','stored b16','only parameters rounded','b16 calculation, float32 master'):
    v=[];
    for seed in (0,1):
        cfg.seed=seed; m=make_model(cfg,D); L=[]; info={}
        if name=='stored b16': m=m.to(b16)
        ps=list(m.parameters()); master=None
        if name.startswith('b16'):
            master=[p.detach().clone().requires_grad_() for p in ps]; m=m.to(b16); ps=list(m.parameters())
            dec=[p for p in master if p.dim()>=2]; nd=[p for p in master if p.dim()<2]
            o=torch.optim.AdamW([{'params':dec,'weight_decay':.1},{'params':nd,'weight_decay':0.}],lr=lr,betas=(.9,.95))
        else: o=make_optimizer(m,lr=lr)
        if name=='only parameters rounded':
            with torch.no_grad(): rnd(ps)
        P0=[p.detach().float().clone() for p in ps]; I=None
        for s in range(300):
            x,y=get_batch(cfg,s,D); l=m(x,y)[1]; l.backward()
            if master:
                for a,p in zip(master,ps): a.grad=p.grad.float()
                o.step(); o.zero_grad()
                with torch.no_grad():
                    for a,p in zip(master,ps): p.copy_(a); p.grad=None
            else:
                look=name in('stored b16','only parameters rounded') and seed==0 and s in (10,50,100,200,299)
                if look: b=[p.detach().float().clone() for p in ps]
                o.step()
                if name=='only parameters rounded':
                    if look: raw=[p.detach().clone() for p in ps]
                    with torch.no_grad(): rnd(ps)
                if look:
                    t=s+1; q=[]
                    B=torch.cat([z.flatten() for z in b]); N=torch.cat([p.detach().float().flatten() for p in ps])
                    U=torch.cat([(-lr*(o.state[p]['exp_avg'].float()/(1-.9**t))/((o.state[p]['exp_avg_sq'].float()/(1-.95**t)).sqrt()+1e-8)).flatten() for p in ps])
                    gap=2.**(torch.floor(torch.log2(B.abs().clamp_min(1e-30)))-7); r=U.abs()/(gap/2); i=torch.randint(B.numel(),(1000000,),device=D)
                    A=N-B
                    info[s]=dict(median_param=f(B.abs()[i].median()),median_half_gap=f((gap/2)[i].median()),median_update_over_lr=f(U.abs()[i].median()/lr),median_update=f(U.abs()[i].median()),ratio_q10_50_90=[f(z) for z in torch.quantile(r[i],torch.tensor([.1,.5,.9],device=D))],
                      share_moved=f((A!=0).float().mean()),arrives_along_update=f((A*U).sum()/(U*U).sum()),lost_part_of_sum_abs=f(U.abs()[A==0].sum()/U.abs().sum()))
            o.zero_grad(); L.append(l.detach().float())
        v.append(round(torch.stack(L[-50:]).mean().item(),4)); 
        if info: [print('  ',lr,name,s,json.dumps(z),flush=True) for s,z in info.items()]; out[f'{name} info']=info
        del m,o,ps,master
    out[name]=v; print(lr,name,v,flush=True); json.dump(out,open(f'stored_dropped_{lr}.json','w'),indent=1)
