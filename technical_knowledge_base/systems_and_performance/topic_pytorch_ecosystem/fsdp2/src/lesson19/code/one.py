import torch
from model import GPTConfig, get_batch, make_model, make_optimizer

cfg = GPTConfig()
model = make_model(cfg)
optimiser = make_optimizer(model)

for step in range(100):
    x, y = get_batch(cfg, step)                    # all 8 windows
    scores, loss = model(x, y)
    loss.backward()
    norm = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
    optimiser.step()
    optimiser.zero_grad()
    if step in (0, 1, 99):
        print(f"step {step}: loss {loss.item():.4f}, "
              f"norm {norm.item():.4f}")
