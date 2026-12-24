import torch
import torch.nn.functional as F
from alice import TableModel, batch
from evaluate import evaluate

def train(stored, computed):
    model = TableModel().to(stored)        # the dtype of the parameters
    optimiser = torch.optim.AdamW(model.parameters(), lr=0.003,
                                  weight_decay=0.0)
    gen = torch.Generator().manual_seed(0)
    for step in range(1000):
        x, y = batch(gen)
        copy = model.table.to(computed)    # the dtype of the calculation
        scores = copy[x].float()           # the loss itself in 32 bits
        loss = F.cross_entropy(scores.reshape(-1, 65), y.reshape(-1))
        loss.backward()
        optimiser.step()
        optimiser.zero_grad()
    return model.float()

full, half = torch.float32, torch.bfloat16
for stored, computed in ((full, full), (full, half), (half, half)):
    model = train(stored, computed)
    print(f"{str(stored)[6:]:9}{str(computed)[6:]:9}",
          f"loss {evaluate(model):.4f} ",
          f"largest score {model.table.max().item():.4f}")
