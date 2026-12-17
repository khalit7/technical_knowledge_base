# Does Adam's first step at lr 5e-6 make a 3,072-wide model's loss jump without any sharding? CPU, fp32, real windows, the big run's schedule.
# usage: python spike_cpu.py <d_model> <n_layer> <peak lr> <warmup> <steps>   (out/spike_cpu.txt: 3072 16 1e-4 20 10, and 1024 16 1e-4 20 3)
# Adapted from the lesson-5 expert review's script; no GPU.
import sys, time, torch, numpy as np
import os; W=os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../src/world")
sys.path.insert(0,W); import common as C
from pretrain import lr_at, param_groups
torch.set_num_threads(16)
d,L,peak,warm=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4])
tr=C.load_bin("train"); perm=np.random.default_rng(0).permutation((len(tr)-1)//C.CTX)
def win(k): ix=perm[k*64:k*64+8]; return torch.from_numpy(np.stack([tr[i*C.CTX:i*C.CTX+C.CTX+1].astype(np.int64) for i in ix]))
torch.manual_seed(0)
m=C.GPT(C.GPTConfig(vocab_size=C.VOCAB,ctx=C.CTX,d_model=d,n_layer=L,n_head=d//128))
opt=torch.optim.AdamW(param_groups(m,0.1),lr=peak,betas=(0.9,0.95),eps=1e-8)
for k in range(int(sys.argv[5])):
    lr=lr_at(k,300,peak,warm,"cosine")
    for g in opt.param_groups: g["lr"]=lr
    xy=win(k); l=m(xy[:,:-1],xy[:,1:])[1]; l.backward()
    gn=torch.nn.utils.clip_grad_norm_(m.parameters(),1.0); opt.step(); opt.zero_grad(set_to_none=True)
    with torch.no_grad(): lnext=float(m(xy[:,:-1],xy[:,1:])[1])
    print(f"d={d} L={L} step {k+1} lr {lr:.2e} loss {float(l):.3f} gradnorm {float(gn):.2f}  same-batch loss after update {lnext:.3f}",flush=True)
