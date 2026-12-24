import torch
import torch.distributed as dist
import torch.nn.functional as F
from torch.distributed.device_mesh import init_device_mesh
from torch.distributed.fsdp import MixedPrecisionPolicy, fully_shard
from model import GPTConfig, get_batch, make_model

dist.init_process_group("gloo")
rank = dist.get_rank()
cfg = GPTConfig()
model = make_model(cfg)
mesh = init_device_mesh("cpu", (2,))
policy = MixedPrecisionPolicy(param_dtype=torch.bfloat16)
for block in model.blocks:
    fully_shard(block, mesh=mesh, mp_policy=policy)
fully_shard(model, mesh=mesh, mp_policy=policy)

x, y = get_batch(cfg, 0)
x, y = x.chunk(2)[rank], y.chunk(2)[rank]
scores, inside = model(x, y)                    # loss in the model
loss = F.cross_entropy(scores.float().flatten(0, 1), y.flatten())
loss.backward()
if rank == 0:
    weight = model.blocks[0].mlp.fc.weight
    print("stored ", weight.to_local().dtype)
    print("scores ", scores.dtype)
    print("slopes ", weight.grad.to_local().dtype)
    print(f"loss in the model {inside.item():.6f}, "
          f"outside {loss.item():.6f}")

dist.destroy_process_group()
