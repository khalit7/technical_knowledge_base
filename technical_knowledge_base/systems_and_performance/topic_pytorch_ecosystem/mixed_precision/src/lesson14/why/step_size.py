# From the expert review of lesson 14 (round 1); needs src/model on PYTHONPATH and one card; writes its JSON into the current folder. Results: ../why.json
# puzzle with scores.float() before the loss; and scaler without clipping
import torch, torch.nn.functional as F, json
from model import *
D='cuda'; f16=torch.float16; out={}
for seed in (0,1):
  cfg=GPTConfig(d_model=1024,n_head=16,batch_size=64,seed=seed); B=[get_batch(cfg,s,D) for s in range(300)]
  for name in ('f16 as is','f16 scores.float()','f16 lr 6e-5','f16 no autocast in head+loss'):
    m=make_model(cfg,D);o=make_optimizer(m,lr=6e-5 if '6e-5' in name else 6e-4);L=[]
    if 'head' in name:
        h=m.head.forward; m.head.forward=lambda x,h=h:(torch.autocast('cuda',enabled=False)(h))(x.float())
    for x,y in B:
        with torch.autocast('cuda',dtype=f16):
            s=m(x)[0]; l=F.cross_entropy((s.float() if 'float()' in name else s).view(-1,43),y.view(-1))
        l.backward();o.step();o.zero_grad();L.append(l.detach())
    v=[round(torch.stack(L[i:i+10]).mean().item(),3) for i in range(0,300,20)]; out[f'{name} {seed}']=v+[round(torch.stack(L[-50:]).mean().item(),4)]; print(name,seed,out[f'{name} {seed}'],flush=True)
json.dump(out,open(f'step_size.json','w'))
