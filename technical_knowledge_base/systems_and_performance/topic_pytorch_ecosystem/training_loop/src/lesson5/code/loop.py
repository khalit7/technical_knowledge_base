import torch
from alice import TableModel, batch, loss_of


def new_run():
    model = TableModel()
    optimiser = torch.optim.AdamW(model.parameters(), lr=0.03, weight_decay=0.0)
    gen = torch.Generator().manual_seed(0)
    return model, optimiser, gen


def run_steps(model, optimiser, gen, steps):
    losses = []
    for step in range(steps):
        x, y = batch(gen)                 # 1 batch
        loss = loss_of(model, x, y)       # 2 forward pass
        loss.backward()                   # 3 backward pass
        optimiser.step()                  # 4 update
        optimiser.zero_grad()             # 5 clear
        losses.append(loss.item())
    return losses


if __name__ == "__main__":
    losses = run_steps(*new_run(), 1000)
    for step in (0, 1, 499, 500, 999):
        print(f"step {step:3d}  loss {losses[step]:.4f}")
