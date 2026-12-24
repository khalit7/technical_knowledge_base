# From the expert review of lesson 14 (round 1); needs src/model on PYTHONPATH and one card; writes its JSON into the current folder. Results: ../why.json
# who moves and how much: sizes of AdamW moves in the float16 run, by group and by what the slope of that step is
import sys, json, torch
from model import *
seed=0; f16=torch.float16; D='cuda'; torch.set_num_threads(4)
cfg=GPTConfig(d_model=1024,n_head=16,batch_size=64,seed=seed)
def fwd(m,x,y,dt):
    with torch.autocast('cuda',dtype=dt or f16,enabled=dt is not None): return m(x,y)[1]
def grp(n): return ('emb' if n.startswith(('tok','pos')) else 'ln_f' if n.startswith('ln_f') else 'qkv' if 'qkv' in n else 'aproj' if 'attn.proj' in n else 'mlp' if 'mlp' in n else 'ln')
def cat(d,g,sl=None):
    v=[]
    for n,t in d.items():
        if g in('qk','v'):
            if 'qkv.weight' in n: v.append((t[:2048] if g=='qk' else t[2048:]).flatten())
        elif grp(n)==g: v.append(t.flatten())
    return torch.cat(v)
def G(m,x,y,d):
    m.zero_grad(); fwd(m,x,y,d).backward(); r={n:p.grad.clone() for n,p in m.named_parameters()}; m.zero_grad(); return r
which=sys.argv[1]; dt={'f16':f16,'f32':None,'b16':torch.bfloat16}[which]
m=make_model(cfg,D); opt=make_optimizer(m); out={}
for s in range(300):
    x,y=get_batch(cfg,s,D)
    if s in (50,75,100,110,125,150,200,299):
        g32=G(m,x,y,None)
        b={n:p.detach().clone() for n,p in m.named_parameters()}
    fwd(m,x,y,dt).backward()
    if s in (50,75,100,110,125,150,200,299): g={n:p.grad.clone() for n,p in m.named_parameters()}
    opt.step(); opt.zero_grad()
    if s in (50,75,100,110,125,150,200,299):
        a={n:p.detach() for n,p in m.named_parameters()}
        wd={n:b[n]*(6e-4*.1 if b[n].dim()>1 else 0) for n in b}
        dl={n:a[n]-b[n]+wd[n] for n in b}      # the move without weight decay
        out[s]={}
        for k in ('emb','ln_f','ln','qk','v','aproj','mlp'):
            q,r,d,w,p=(cat(z,k) for z in (g,g32,dl,wd,b)); z=q==0; lr=6e-4
            f=lambda t:float(f'{t.item():.3g}') if t.numel() else None
            out[s][k]=dict(share0=f(z.float().mean()),cos=f(torch.dot(q,r)/(q.norm()*r.norm()+1e-30)),sign_ok=f((q.sign()==r.sign())[~z].float().mean()),ratio_norm=f(q.norm()/r.norm()),g32_med=f(r.abs().median()),
              move_over_lr_all=f(d.abs().mean()/lr),move_if_slope0=f(d[z].abs().mean()/lr),move_if_not0=f(d[~z].abs().mean()/lr),share_move_gt_half_lr=f((d.abs()>.5*lr).float().mean()),wd_over_lr=f(w.abs().mean()/lr),p_rms=f(p.pow(2).mean().sqrt()),move_dot_g32=f(torch.dot(d,r)))
        print(s,json.dumps(out[s]),flush=True)
json.dump(out,open(f'signs_{which}.json','w'),indent=1)
