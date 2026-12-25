"""One setting of the own loop changed at a time, 5 starts, 150 steps: the loss on four fixed batches after them. python -B defaults.py <folder with gpt.py, page.py, alice.txt> (torch 2.16.0, CPU, 4 threads, about 12 minutes); writes defaults.json."""
import json, os, sys, torch; H = os.path.dirname(os.path.abspath(__file__)); os.chdir(sys.argv[1]); sys.path.insert(0, '.')
from gpt import GPT; from page import *
N=150; ALL=[batch(s) for s in range(N)]; FIX=[batch(10000+i) for i in range(4)]
X=torch.cat([x for x,y in ALL]); Y=torch.cat([y for x,y in ALL])
def run(seed, clip=None, lr=6e-4, betas=(.9,.95), wd=.1, wd_all=False, sched=None, shuffle=False, amp=False):
    torch.manual_seed(seed); m=GPT(len(chars)); o=optimiser_for(m)
    for i,g in enumerate(o.param_groups): g['lr']=lr; g['betas']=betas; g['weight_decay']=wd if (i==0 or wd_all) else 0.
    perm=torch.randperm(8*N,generator=torch.Generator().manual_seed(42)) if shuffle else torch.arange(8*N)
    L=[]
    for s in range(N):
        i=perm[8*s:8*s+8]
        for g in o.param_groups: g['lr']=lr*(sched(s) if sched else 1.)
        with torch.autocast('cpu',torch.bfloat16,enabled=amp): l=loss_of(m,X[i],Y[i])
        l.backward()
        if clip: torch.nn.utils.clip_grad_norm_(m.parameters(),clip)
        o.step(); o.zero_grad(); L.append(l.item())
    with torch.no_grad(): p=sum(loss_of(m,*b).item() for b in FIX)/4
    return p,L
V={'mine':{}, 'clip 1.0':dict(clip=1.), 'step size 5e-5':dict(lr=5e-5), 'linear to 0':dict(sched=lambda s:1-s/N), 'warmup 15':dict(sched=lambda s:min(1,(s+1)/15)), 'betas .999':dict(betas=(.9,.999)),
   'no decay':dict(wd=0.), 'decay on all':dict(wd_all=True), 'shuffled':dict(shuffle=True), 'bfloat16':dict(amp=True), 'all of the Trainer':dict(clip=1.,lr=5e-5,sched=lambda s:1-s/N,betas=(.9,.999),wd=0.,shuffle=True), 'all, lr 6e-4':dict(clip=1.,sched=lambda s:1-s/N,betas=(.9,.999),wd=0.,shuffle=True)}
R={}
for k,v in V.items():
    R[k]=[run(s,**v) for s in range(5)]; p=[r[0] for r in R[k]]; d=[a-b[0] for a,b in zip(p,R['mine'])]
    print(f"{k:20}", [round(x,4) for x in p], 'mean', round(sum(p)/5,3), 'diff', round(sum(d)/5,3), round(min(d),3), round(max(d),3), 'first losses', [round(x,4) for x in R[k][0][1][:3]], flush=True)
json.dump({k: {'loss after': [r[0] for r in v], 'first': v[0][1][:3]} for k, v in R.items()}, open(H + '/defaults.json', 'w'), indent=1)
