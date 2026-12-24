import os
import sys
import torch
from alice import TableModel, batch, loss_of
from evaluate import evaluate

steps, path = int(sys.argv[1]), sys.argv[2]               # python train.py 1000 run.pt

torch.use_deterministic_algorithms(True)                  # section 6: equal to the last bit
torch.manual_seed(0)                                      # section 6: PyTorch's own generator
gen = torch.Generator().manual_seed(0)                    # section 6: ours, for the batches
model = TableModel()
optimiser = torch.optim.AdamW(model.parameters(), lr=0.03, weight_decay=0.0)  # section 2


def write_checkpoint(step):                               # section 7: all that the next step reads
    state = {"model": model.state_dict(), "optimiser": optimiser.state_dict(),
             "gen": gen.get_state(), "torch": torch.get_rng_state(), "step": step}
    torch.save(state, path + ".new")                      # section 7: a crash here harms nothing
    os.replace(path + ".new", path)


first = 0
if os.path.exists(path):                                  # section 7: go on from the file
    saved = torch.load(path)
    model.load_state_dict(saved["model"])
    optimiser.load_state_dict(saved["optimiser"])
    gen.set_state(saved["gen"])
    torch.set_rng_state(saved["torch"])
    first = saved["step"]
    print("goes on at step", first)

losses = []
for step in range(first, steps):
    x, y = batch(gen)                                     # section 1: the five lines
    loss = loss_of(model, x, y)
    loss.backward()
    optimiser.step()
    optimiser.zero_grad()                                 # section 3: after the update
    losses.append(loss.item())                            # section 4: a number, not a tensor
    if (step + 1) % 250 == 0:
        mean = sum(losses) / len(losses)
        print(f"{step + 1:4d} steps  training {mean:.4f}  validation {evaluate(model):.4f}"  # section 5
              f"  last loss {loss.item()}")
        losses.clear()
        write_checkpoint(step + 1)
