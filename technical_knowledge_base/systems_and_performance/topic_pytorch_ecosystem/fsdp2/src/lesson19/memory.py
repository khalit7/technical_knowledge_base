"""Live bytes on rank 0 over one step (the fourth), from PyTorch's CPU memory profile. usage: memory.py ddp|view|blocks|root WIDTH LAYERS WINDOWS      Prints one line of JSON."""
from tools import *
from torch.nn.parallel import DistributedDataParallel as DDP
how, width, layers, B = sys.argv[1], *map(int, sys.argv[2:5]); cfg = GPTConfig(d_model=width, n_layer=layers, batch_size=B); m = make_model(cfg); N = sum(p.numel() for p in m.parameters()); block = sum(p.numel() for p in m.blocks[0].parameters())
net = DDP(m, gradient_as_bucket_view=how == 'view') if how in ('ddp', 'view') else split(m) if how == 'blocks' else fully_shard(m, mesh=mesh); o = make_optimizer(m)
def step(s): l = net(*get_batch(cfg, s * w + r))[1]; mark('forward done'); l.backward(); mark('backward done'); o.step(); o.zero_grad()
for s in range(3): step(s)
_, q = profile_memory(lambda: step(3)); c, t = q['curve_ms_bytes'], q['marks_ms']; rest = q['start_live']; top = lambda a, b: rest + max([v for x, v in c if a <= x <= b] or [0])
done({'how': how, 'ranks': w, 'width': width, 'layers': layers, 'windows': B, 'numbers': N, 'numbers in a block': block, 'between steps': rest, 'highest': rest + q['peak_delta'], 'kept after forward': min(c, key=lambda p: abs(p[0] - t['forward done']))[1], 'highest in forward': top(0, t['forward done']), 'highest in backward': top(t['forward done'], t['backward done']), 'highest in the update': top(t['backward done'], 9e9)})
