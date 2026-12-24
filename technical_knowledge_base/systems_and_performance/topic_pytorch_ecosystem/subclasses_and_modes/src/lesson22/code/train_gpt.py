import torch
from model import (GPTConfig, get_batch, make_model,
                   make_optimizer, train_step)

torch.set_num_threads(4)
config = GPTConfig()
model = make_model(config)
optimiser = make_optimizer(model)
for step in range(300):
    loss = train_step(model, optimiser, *get_batch(config, step))
print(f"loss of step 299: {loss.item():.4f}")
torch.save(model.state_dict(), "gpt.pt")   # overwrites gpt.pt
