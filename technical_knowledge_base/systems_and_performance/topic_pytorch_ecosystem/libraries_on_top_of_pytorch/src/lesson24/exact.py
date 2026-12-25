"""All 150 losses and all final parameters of each version against the own loop, bit for bit; the lengths of the slopes. Prints one line of JSON. Run by measure.py beside code/ (torch 2.16.0, CPU, 4 threads)."""
import contextlib, io, json, logging, torch; logging.disable(logging.WARNING)
from torch.optim.lr_scheduler import LambdaLR
from transformers import Trainer, TrainingArguments
from gpt import GPT; from hf_parts import Windows, WithLoss
from page import *
N=150
def norm(m): return torch.linalg.vector_norm(torch.stack([p.grad.norm() for p in m.parameters()])).item()
def probe(m):
    with torch.no_grad(): return sum(loss_of(m,*batch(10000+i)).item() for i in range(4))/4
def fresh(seed): torch.manual_seed(seed); return GPT(len(chars))
def mine(seed=0, clip=None):
    m=fresh(seed); o=optimiser_for(m); L=[];G=[]
    for s in range(N):
        l=loss_of(m,*batch(s)); l.backward(); G.append(norm(m))
        if clip: torch.nn.utils.clip_grad_norm_(m.parameters(),clip)
        o.step(); o.zero_grad(); L.append(l.item())
    return m,L,G
def hf(seed=0,**kw):
    m=fresh(seed); o=optimiser_for(m)
    a=TrainingArguments(output_dir="out",max_steps=N,use_cpu=True,per_device_train_batch_size=8,save_strategy="no",train_sampling_strategy="sequential",logging_steps=1,disable_tqdm=True,**kw)
    t=Trainer(model=WithLoss(m),args=a,train_dataset=Windows(N),optimizers=(o,LambdaLR(o,lambda s:1.0)))
    with contextlib.redirect_stdout(io.StringIO()): t.train()
    return m,[h['loss'] for h in t.state.log_history[:N]],[h['grad_norm'] for h in t.state.log_history[:N]]
same=lambda a,b: all(torch.equal(p,q) for p,q in zip(a.parameters(),b.parameters()))
def acc():
    from accelerate import Accelerator
    A=Accelerator(cpu=True); m=fresh(0); o=optimiser_for(m); m,o=A.prepare(m,o); L=[]
    for s in range(N): l=loss_of(m,*batch(s)); A.backward(l); o.step(); o.zero_grad(); L.append(l.item())
    return m,L
def lit():
    import lightning as Li
    class Lit(Li.LightningModule):
        def __init__(s): super().__init__(); s.gpt=fresh(0); s.L=[]
        def training_step(s,q,i): l=loss_of(s.gpt,*q); s.L.append(l.item()); return l
        def configure_optimizers(s): return optimiser_for(s.gpt)
    m=Lit(); t=Li.Trainer(max_steps=N,accelerator='cpu',logger=False,enable_checkpointing=False,enable_progress_bar=False,enable_model_summary=False)
    t.fit(m,torch.utils.data.DataLoader([batch(s) for s in range(N)],batch_size=None)); return m.gpt,m.L
m0,L0,G0=mine(); m1,L1,_=mine(); c1,C1,_=mine(clip=1.0); h0,H0,_=hf(max_grad_norm=0.0); h1,H1,g1=hf(); a,A_=acc(); l,L_=lit()
hsteps=lambda a,b: [i for i,(p,q) in enumerate(zip(a,b)) if p!=q][:3]
print(json.dumps({'mine again':[L0==L1,same(m0,m1)],'Trainer, clip 0':[L0==H0,same(m0,h0)],'Trainer, default, against own loop with clip 1.0':[C1==H1,same(c1,h1)],'Accelerate':[L0==A_,same(m0,a)],'Lightning':[L0==L_,same(m0,l)],
 'first three':[L0[:3],H1[:3]],'length':G0,'length before clipping, Trainer':g1,'longer than 1':[sum(g>1 for g in G0),sum(g>1 for g in g1)],'probe':[probe(m0),probe(c1)]}))
