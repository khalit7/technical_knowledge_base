# From the expert review of lesson 14 (round 1); needs src/model on PYTHONPATH and one card; writes its JSON into the current folder. Results: ../why.json
# from step 100 of the float16 run: which error of the slopes makes the model forget? float32 everywhere, one error put in by hand
import sys, json, copy, torch
from model import *
seed=int(sys.argv[1]); f16=torch.float16; D='cuda'; torch.set_num_threads(4); T=2.**-25
cfg=GPTConfig(d_model=1024,n_head=16,batch_size=64,seed=seed); B=[get_batch(cfg,s,D) for s in range(300)]
def fwd(m,x,y,dt):
    with torch.autocast('cuda',dtype=dt or f16,enabled=dt is not None): return m(x,y)[1]
m=make_model(cfg,D); opt=make_optimizer(m)
for s in range(100): fwd(m,*B[s],f16).backward(); opt.step(); opt.zero_grad()
P0={k:v.clone() for k,v in m.state_dict().items()}; O0=copy.deepcopy(opt.state_dict()); ps=list(m.parameters()); out={}
Q={'full':lambda g:g.to(f16).float(),'zero only':lambda g:g*(g.abs()>=T),'round only':lambda g:torch.where(g.abs()<T,g,g.to(f16).float()),'none':lambda g:g}
st={'q':Q['none'],'where':()}
def hook(kind):
    def f(mod,a,o):
        if kind in st['where']:
            q=st['q']
            if a[0].requires_grad and a[0].grad_fn is not None and kind!='blocks_out':
                pass
            o.register_hook(q)
    return f
def pre(kind):
    def f(mod,a):
        if kind in st['where'] and a[0].requires_grad:
            z=a[0].view_as(a[0]); z.register_hook(lambda g:st['q'](g)); return (z,)
    return f
lin=[(n,x) for n,x in m.named_modules() if isinstance(x,torch.nn.Linear)]
for n,x in lin:
    k='head' if n=='head' else 'blocks'; x.register_forward_hook(hook(k)); x.register_forward_pre_hook(pre(k))
def lingrad():       # finished slopes of the matmuls' parameters pass through the type as well
    for n,x in lin:
        k='head' if n=='head' else 'blocks'
        if k in st['where'] and k!='head':
            for p in x.parameters(): p.grad=st['q'](p.grad)
def run(name,mode,q='none',where=(),sgd=None):
    m.load_state_dict(P0); o=make_optimizer(m); o.load_state_dict(copy.deepcopy(O0)); L=[]; info=[]
    for s in range(100,300):
        x,y=B[s]; st['q'],st['where']=Q[q],where
        if mode=='sim': l=fwd(m,x,y,None); l.backward(); lingrad()
        else:
            st['where']=(); l=fwd(m,x,y,f16); l.backward(); a=[p.grad for p in ps]
            for p in ps:p.grad=None
            fwd(m,x,y,None).backward()
            for p,g in zip(ps,a):
                r=p.grad
                p.grad=r*(g!=0) if mode=='mask' else torch.where(g!=0,g,r) if mode=='fill' else None
            if s in (100,110,150,200,299): info.append((s,round((sum((g==0).sum() for g in a)/50496512).item(),3)))
        o.step(); o.zero_grad(); L.append(l.detach())
    v=[round(torch.stack(L[i:i+5]).mean().item(),3) for i in (0,10,25,50,100,150,195)]; out[name]=dict(loss_at_100_110_125_150_200_250_295=v,share_zero=info); print(name,json.dumps(out[name]),flush=True)
    json.dump(out,open(f'pieces_{seed}.json','w'),indent=1)
run('surviving slopes exact, lost ones 0','mask'); run('surviving slopes as in float16, lost ones exact','fill')
bh=('head','blocks')
run('sim nothing','sim'); run('sim full, all','sim','full',bh); run('sim zero only, all','sim','zero only',bh); run('sim round only, all','sim','round only',bh)
run('sim full, head','sim','full',('head',)); run('sim full, blocks','sim','full',('blocks',)); run('sim zero only, head','sim','zero only',('head',)); run('sim zero only, blocks','sim','zero only',('blocks',))
