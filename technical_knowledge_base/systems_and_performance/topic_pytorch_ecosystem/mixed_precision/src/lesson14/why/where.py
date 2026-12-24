# From the expert review of lesson 14 (round 1); needs src/model on PYTHONPATH and one card; writes its JSON into the current folder. Results: ../why.json
# one-sided? slopes of the scores and at the entry of every matmul, at step 100, 125, 200 of the float16 run
import json, torch
from model import *
f16=torch.float16; D='cuda'; torch.set_num_threads(4); T=2.**-25; f=lambda t:float(f'{t.item():.3g}'); out={}
cfg=GPTConfig(d_model=1024,n_head=16,batch_size=64); m=make_model(cfg,D); opt=make_optimizer(m)
def fwd(m,x,y,dt):
    with torch.autocast('cuda',dtype=dt or f16,enabled=dt is not None): return m(x,y)
def mk(n):
    def h(mo,a,o): o.register_hook(lambda g:G0.__setitem__(n,g.detach().float()))
    return h
def look(x,y,dt):
    global G0
    G=G0={};h=[]
    for n,md in m.named_modules():
        if isinstance(md,torch.nn.Linear): h.append(md.register_forward_hook(mk(n)))
    m.zero_grad(); fwd(m,x,y,dt)[1].backward(); [z.remove() for z in h]; m.zero_grad(); return G
for s in range(201):
    x,y=get_batch(cfg,s,D)
    if s in (0,10,50,100,125,200):
        a,b=look(x,y,None),look(x,y,f16); r={}
        h32,h16=a['head'].view(-1,43),b['head'].view(-1,43); r['scores: sum of all negative, of all positive slopes f32']=[f(h32.clamp(max=0).sum()),f(h32.clamp(min=0).sum())]; r['f16']=[f(h16.clamp(max=0).sum()),f(h16.clamp(min=0).sum())]
        r['scores: share lost']=f(((h16==0)&(h32!=0)).float().mean())
        for n in a: r[n]=dict(med=f(a[n].abs().median()),below=f((a[n].abs()<T).float().mean()),zero16=f((b[n]==0).float().mean()),cos=f(torch.nn.functional.cosine_similarity(a[n].flatten(),b[n].flatten(),0)),norm_ratio=f(b[n].norm()/a[n].norm()),cos_of_sum_over_places=f(torch.nn.functional.cosine_similarity(a[n].reshape(-1,a[n].shape[-1]).sum(0),b[n].reshape(-1,a[n].shape[-1]).sum(0),0)))
        out[s]=r; print(s); [print('  ',k,json.dumps(v)) for k,v in r.items()]
    fwd(m,x,y,f16)[1].backward(); opt.step(); opt.zero_grad()
json.dump(out,open(f'where.json','w'),indent=1)
