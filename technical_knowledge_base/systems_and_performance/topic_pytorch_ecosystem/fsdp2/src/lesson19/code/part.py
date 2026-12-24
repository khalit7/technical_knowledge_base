import torch.distributed as dist
from split import build

dist.init_process_group("gloo")
cfg, model, optimiser = build()
weight = model.blocks[0].mlp.fc.weight
if dist.get_rank() == 0:
    print(type(weight).__name__, tuple(weight.shape))
    print("my part:", tuple(weight.to_local().shape), weight.placements)
    print("counted:", sum(p.numel() for p in model.parameters()))
    print("held:   ", sum(p.to_local().numel()
                          for p in model.parameters()))

dist.destroy_process_group()
