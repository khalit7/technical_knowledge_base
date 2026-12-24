import torch.distributed as dist
from torch.distributed.tensor import DTensor
from split import build                    # split.py: section 6
from model import get_batch

dist.init_process_group("gloo")
rank = dist.get_rank()
cfg, model, optimiser = build()

probe = {"outer part": lambda: model.tok.weight}
for i, block in enumerate(model.blocks):
    probe[f"block {i}"] = lambda block=block: block.ln1.weight


def look(when):                            # a split part is a DTensor
    whole = [name for name, first in probe.items()
             if not isinstance(first(), DTensor)]
    if rank == 0:
        print(f"{when:20} whole: {', '.join(whole) or 'nothing'}",
              flush=True)


for i, block in enumerate(model.blocks):   # called while a block runs
    block.attn.register_forward_pre_hook(
        lambda *_, i=i: look(f"forward, block {i}"))
    block.attn.register_full_backward_hook(
        lambda *_, i=i: look(f"backward, block {i}"))

look("before the step")
x, y = get_batch(cfg, rank)
scores, loss = model(x, y)
look("between the two")
loss.backward()
look("after backward")
optimiser.step()

dist.destroy_process_group()
