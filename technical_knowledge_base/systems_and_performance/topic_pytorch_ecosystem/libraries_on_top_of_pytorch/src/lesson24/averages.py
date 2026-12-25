"""Which slopes does each library hand to the update after 4 pieces? against the whole batch and the mean of means."""
import contextlib, io, json, logging, torch, torch.nn.functional as F; logging.disable(logging.WARNING)
from gpt import GPT; from page import *
from torch.optim.lr_scheduler import LambdaLR
X,Y=batch(0)
for r,l in enumerate([64,60,4,6,50,40,8,5]): Y[r,l:]=-100
def fresh(): torch.manual_seed(0); return GPT(len(chars))
def flat(m): return torch.cat([p.grad.detach().flatten() for p in m.parameters()])
def ls(m,x,y,red='mean'): return F.cross_entropy(m(x).flatten(0,1),y.flatten(),reduction=red)
P=[(X[i:i+2],Y[i:i+2]) for i in range(0,8,2)]
m=fresh(); ls(m,X,Y).backward(); W=flat(m)
m=fresh(); [ (ls(m,a,b)/4).backward() for a,b in P]; M=flat(m)
rel=lambda a,b:((a-b).norm()/b.norm()).item()
G={}
def grab(name,m,o): o.register_step_pre_hook(lambda *a: G.setdefault(name,flat(m)) is None or None)
from transformers import Trainer, TrainingArguments
class D(torch.utils.data.Dataset):
    def __len__(s): return 8
    def __getitem__(s,i): return {"input_ids":X[i],"labels":Y[i]}
class A(torch.nn.Module):
    def __init__(s,g): super().__init__(); s.g=g
    def forward(s,input_ids,labels): return {"loss":ls(s.g,input_ids,labels)}
class B(A):
    def forward(s,input_ids,labels,num_items_in_batch=None,**kw):
        if num_items_in_batch is None: return {"loss":ls(s.g,input_ids,labels)}
        return {"loss":ls(s.g,input_ids,labels,'sum')/num_items_in_batch}
def hf(name,cls,extra={}):
    m=fresh(); o=optimiser_for(m); grab(name,m,o)
    a=TrainingArguments(output_dir='out',max_steps=1,use_cpu=True,per_device_train_batch_size=2,gradient_accumulation_steps=4,save_strategy='no',train_sampling_strategy='sequential',max_grad_norm=0.,disable_tqdm=True)
    with contextlib.redirect_stdout(io.StringIO()): t=Trainer(model=cls(m),args=a,train_dataset=D(),optimizers=(o,LambdaLR(o,lambda s:1.)),**extra); t.train()
hf('Trainer, own model',A); hf('Trainer, **kw',B)
def lf(outputs,labels,num_items_in_batch=None): return F.cross_entropy(outputs['scores'].flatten(0,1),labels.flatten(),reduction='sum')/num_items_in_batch
class C(A):
    def forward(s,input_ids,labels=None): return {"scores":s.g(input_ids)}
hf('Trainer, compute_loss_func',C,{'compute_loss_func':lf})
hf('Trainer, compute_loss_func, a mean',C,{'compute_loss_func':lambda o,labels,num_items_in_batch=None: F.cross_entropy(o['scores'].flatten(0,1),labels.flatten())})
from accelerate import Accelerator
acc=Accelerator(cpu=True,gradient_accumulation_steps=4); m=fresh(); o=optimiser_for(m); grab('Accelerate',m,o); pm,po=acc.prepare(m,o)
for a,b in P:
    with acc.accumulate(pm): acc.backward(ls(pm,a,b)); po.step(); po.zero_grad()
m=fresh(); o=optimiser_for(m); grab('Accelerate, sum*4/N',m,o); pm,po=acc.prepare(m,o)
for a,b in P:
    with acc.accumulate(pm): acc.backward(ls(pm,a,b,'sum')*4/237); po.step(); po.zero_grad()
import lightning as L
class Lit(L.LightningModule):
    def __init__(s): super().__init__(); s.g=fresh()
    def training_step(s,p,i): return ls(s.g,*p)
    def configure_optimizers(s): return optimiser_for(s.g)
    def on_before_optimizer_step(s,o): G['Lightning']=flat(s.g)
with contextlib.redirect_stdout(io.StringIO()): L.Trainer(max_steps=1,accelerator='cpu',logger=False,enable_checkpointing=False,enable_progress_bar=False,enable_model_summary=False,accumulate_grad_batches=4).fit(Lit(),torch.utils.data.DataLoader(P,batch_size=None))
R={k:[round(rel(v,W),6),round(rel(v,M),6)] for k,v in G.items()}
R['lengths']={k:round(v.norm().item(),1) for k,v in G.items()}; R['mean of means']=round(rel(M,W),6); print(json.dumps(R))
