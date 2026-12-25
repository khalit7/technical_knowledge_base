"""torchtitan 0.5.0's own debug program on one card: python titan.py <param_dtype>, with a folder repo/ beside it that holds tests/assets of the v0.5.0 source (tokenizer and test text). flex attention, because its default needs FlashAttention 4, which is not installed. Prints the losses and the dtype that the first linear layer's weight has while forward runs."""
import os, sys, json, torch
os.environ.update(RANK='0', LOCAL_RANK='0', WORLD_SIZE='1', MASTER_ADDR='127.0.0.1', MASTER_PORT='29571', WANDB_MODE='disabled')
H=os.path.dirname(os.path.abspath(__file__)); os.chdir(H+'/repo')
# torchao 0.18.0 names an argument that its kernel does not have, and triton 3.9.0 refuses that at import; this run does not use the kernel
import triton, triton.runtime.autotuner as at
old=at.Autotuner.__init__
def init(self,fn,arg_names,configs,key,*a,**k): return old(self,fn,arg_names,configs,[x for x in key if x in arg_names],*a,**k)
at.Autotuner.__init__=init
from torchtitan.observability.logging import init_logger
init_logger()
from torchtitan_recipes.tests.models.llama3 import llama3_debugmodel
c=llama3_debugmodel(seq_len=512, attn_backend='flex')
kind=sys.argv[1]; c.precision.param_dtype=kind; c.debug.seed=0; c.dump_folder=H+'/out'
if 'nograph' in sys.argv: c.training.disable_accelerator_graphs=True
if 'noremat' in sys.argv: c.activation_remat=None
if 'noclip' in sys.argv: c.optim.max_norm=1e9
t=c.build()
m=t.engine.model_parts[0]; seen={}
from torchtitan.models.common import Linear
for n,k in m.named_modules():
    if isinstance(k,Linear): k.register_forward_pre_hook(lambda mod,a,n=n: (seen.setdefault(n,(str(mod.weight.dtype),str(a[0].dtype),torch.is_autocast_enabled('cuda'))),None)[1])
print('stored', {str(p.dtype) for p in m.parameters()}, 'numbers', sum(p.numel() for p in m.parameters()), type(next(m.parameters())).__name__)
L=[]; f=t.metrics_processor.log_async
def rec(step,avg,mx,gn,**k): L.append((step,avg.clone(),gn.clone() if torch.is_tensor(gn) else gn,{a:b for a,b in (k.get('extra_metrics') or {}).items() if 'lr' in a})); return f(step,avg,mx,gn,**k)
t.metrics_processor.log_async=rec
t.train(); t.close()
print('in forward', list(seen.items())[:2]); print('FSDP modules', sum(1 for x in m.modules() if type(x).__name__.startswith('FSDP')))
for s,l,g,k in L: print('RESULT',kind,s,round(float(l),5),round(float(g),3),k)
torch.distributed.destroy_process_group()
