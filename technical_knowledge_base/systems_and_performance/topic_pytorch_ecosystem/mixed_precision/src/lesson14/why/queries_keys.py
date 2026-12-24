# From the expert review of lesson 14 (round 1); needs src/model on PYTHONPATH and one card; writes its JSON into the current folder. Results: ../why.json
import json, torch
from model import *
f16=torch.float16; D='cuda'; torch.set_num_threads(4); f=lambda t:float(f'{t.item():.3g}'); out={}
cfg=GPTConfig(d_model=1024,n_head=16,batch_size=64); m=make_model(cfg,D); opt=make_optimizer(m); H={}
def fwd(x,y,dt):
    with torch.autocast('cuda',dtype=dt or f16,enabled=dt is not None): return m(x,y)[1]
for i,b in enumerate(m.blocks):
    b.attn.qkv.register_forward_hook(lambda mo,a,o,i=i:H.__setitem__(i,(a[0].detach(),o.detach())) or None); b.register_forward_hook(lambda mo,a,o,i=i:H.__setitem__(('s',i),o.detach()) or None)
def G(x,y,dt):
    m.zero_grad(); fwd(x,y,dt).backward(); g=[b.attn.qkv.weight.grad.clone() for b in m.blocks]; m.zero_grad(); return g
spread=lambda t:f((t-t.mean(1,keepdim=True)).pow(2).mean().sqrt()/t.pow(2).mean().sqrt())
for s in range(101):
    x,y=get_batch(cfg,s,D)
    if s in (0,5,10,50,100):
        a=G(x,y,None); S={i:(H[i][1].float(),H[('s',i)].float()) for i in range(4)}; b=G(x,y,f16); r=[]
        for i in range(4):
            q,k,v=S[i][0].split(1024,2); L=((b[i]==0)&(a[i]!=0)).float()
            r.append(dict(block=i,lost_q=f(L[:1024].mean()),lost_k=f(L[1024:2048].mean()),lost_v=f(L[2048:].mean()),rms_q=f(q.pow(2).mean().sqrt()),rms_k=f(k.pow(2).mean().sqrt()),rms_v=f(v.pow(2).mean().sqrt()),spread_k_over_places=spread(k),spread_v=spread(v),stream_rms=f(S[i][1].pow(2).mean().sqrt()),spread_stream=spread(S[i][1])))
        out[s]=r; print(s); [print('  ',json.dumps(z)) for z in r]
    fwd(x,y,f16).backward(); opt.step(); opt.zero_grad()
json.dump(out,open(f'queries_keys.json','w'),indent=1)
