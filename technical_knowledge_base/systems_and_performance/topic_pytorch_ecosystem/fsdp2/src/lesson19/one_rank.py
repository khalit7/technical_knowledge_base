"""One card, own script: do blocks move, the update's peak, types under autocast on CUDA. A mesh of one rank sends nothing."""
import os, sys, torch, torch.distributed as dist
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../src/model'))); sys.dont_write_bytecode = True
os.environ.update(MASTER_ADDR='127.0.0.1', MASTER_PORT='29547', RANK='0', WORLD_SIZE='1', LOCAL_RANK='0')
from torch.distributed.fsdp import fully_shard, MixedPrecisionPolicy
from torch.distributed.device_mesh import init_device_mesh
from model import *
torch.cuda.set_device(0); dist.init_process_group('nccl'); mesh = init_device_mesh('cuda', (1,)); A = torch.cuda.memory_allocated; mb = lambda v: round(v / 1e6, 1)
for kw in ({}, {'fused': True}):
    cfg = GPTConfig(d_model=512, n_layer=8, batch_size=2); m = make_model(cfg); print('built on', m.tok.weight.device, mb(A()))
    for b in m.blocks: fully_shard(b, mesh=mesh); print(mb(A()), end=' ')
    fully_shard(m, mesh=mesh); print(mb(A())); o = torch.optim.AdamW(m.parameters(), lr=6e-4, **kw)
    for s in range(3):
        torch.cuda.reset_peak_memory_stats(); rest = A(); l = m(*get_batch(cfg, s, 'cuda'))[1]; l.backward(); a = torch.cuda.max_memory_allocated(); torch.cuda.reset_peak_memory_stats(); o.step(); u = torch.cuda.max_memory_allocated(); o.zero_grad(); del l
    print(kw, 'rest', mb(rest), 'forward and backward', mb(a), 'update', mb(u)); del m, o; torch.cuda.empty_cache()
x = torch.randn(4, 8, device='cuda', dtype=torch.bfloat16)
with torch.autocast('cuda', dtype=torch.bfloat16): print('autocast cuda: softmax', x.softmax(-1).dtype, 'layer_norm', F.layer_norm(x, (8,)).dtype)
dist.destroy_process_group()
