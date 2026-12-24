import torch
from alice import TableModel, batch, loss_of
from evaluate import evaluate

gen = torch.Generator().manual_seed(0)
model = TableModel()
optimiser = torch.optim.AdamW(model.parameters(), lr=0.03,
                              weight_decay=0.0)

for step in range(1000):
    x, y = batch(gen)                              # 8 windows
    loss = loss_of(model, x, y)
    loss.backward()
    optimiser.step()
    optimiser.zero_grad()
    if (step + 1) % 500 == 0:
        print(f"step {step}: loss {loss.item():.4f}")
        print(f"validation {evaluate(model):.4f}")
        torch.save(model.state_dict(), "table.pt")
