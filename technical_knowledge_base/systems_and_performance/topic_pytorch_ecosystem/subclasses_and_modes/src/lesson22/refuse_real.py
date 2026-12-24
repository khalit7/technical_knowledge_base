"""How two real subclasses treat an operator that they have no code for, and what torchao stores for the lesson's weight. torch 2.16.0, torchao 0.18.0, one CPU process.
usage: python -B lesson22/refuse_real.py > lesson22/refuse_real.txt"""
import os, warnings; warnings.filterwarnings('ignore'); os.environ.update(CUDA_VISIBLE_DEVICES='', MASTER_ADDR='127.0.0.1', MASTER_PORT='29622')
import torch, torch.nn as nn, torchao, torch.distributed as dist
from torchao.quantization import quantize_, Int8WeightOnlyConfig
print('torch', torch.__version__, 'torchao', torchao.__version__)
layer = nn.Linear(4, 2); layer.weight = nn.Parameter(torch.tensor([[0.624, -1.27, 0.307, 0.052], [0.0513, 0.1, -0.254, 0.0]])); quantize_(layer, Int8WeightOnlyConfig()); w = layer.weight
print(type(w).__name__, w.qdata.tolist(), [round(float(s), 6) for s in w.scale.flatten()])
print('answers for F.linear:', any('linear' in getattr(f, '__name__', '') for f in type(w)._TORCH_FN_TABLE[type(w)]) if hasattr(type(w), '_TORCH_FN_TABLE') else '?')
try: w.cumsum(0); print('torchao: no error')
except Exception as e: print('torchao:', type(e).__name__, str(e).split(', types')[0][:160])
from torch.distributed.tensor import DTensor, init_device_mesh, Shard
dist.init_process_group('gloo', rank=0, world_size=1)
d = DTensor.from_local(torch.ones(2, 4), init_device_mesh('cpu', (1,)), [Shard(0)])
try: d.unfold(0, 1, 1); print('DTensor: no error')
except Exception as e: print('DTensor:', type(e).__name__, str(e).split('\n')[0][:160])
print('DTensor and a plain tensor:', end=' ')
try: torch.mm(d, torch.ones(4, 2)); print('ok')
except Exception as e: print(type(e).__name__, str(e)[:160])
dist.destroy_process_group()
