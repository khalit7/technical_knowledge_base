from itertools import islice
import torch
import torch.nn.functional as F
from accelerate import Accelerator
from accelerate.utils import GradientAccumulationPlugin
from torch.utils.data import DataLoader
from gpt import GPT
from page import chars, optimiser_for
from unequal import away, unequal_windows

N = 2                                       # pieces per process
accelerator = Accelerator(
    cpu=True, gradient_accumulation_plugin=GradientAccumulationPlugin(
        num_steps=N, sync_with_dataloader=False))
torch.manual_seed(0)
model = GPT(len(chars))
optimiser = optimiser_for(model)
optimiser.register_step_pre_hook(       # before each real update
    lambda *args: accelerator.print(away(model)))
loader = DataLoader(unequal_windows(), batch_size=2)
model, optimiser, loader = accelerator.prepare(
    model, optimiser, loader)

stream = iter(loader)
while pieces := list(islice(stream, N)):    # all pieces of one step
    if len(pieces) < N:
        break                               # too few for a step
    count = sum((p["labels"] != -100).sum() for p in pieces)
    count = accelerator.reduce(count, "sum")          # all processes
    for p in pieces:
        with accelerator.accumulate(model):
            scores = model(p["input_ids"]).flatten(0, 1)
            total = F.cross_entropy(scores, p["labels"].flatten(),
                                    reduction="sum")
            factor = N * accelerator.num_processes
            accelerator.backward(total * factor / count)
            optimiser.step()            # both act only
            optimiser.zero_grad()       # at the N-th piece
