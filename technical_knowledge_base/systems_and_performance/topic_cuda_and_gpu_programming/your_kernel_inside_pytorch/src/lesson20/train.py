import torch
from page import batch, loss_of, optimiser_for
from small import small_gpt, with_our_softmax, with_pytorch

models = [small_gpt(with_pytorch), small_gpt(with_our_softmax)]
optimisers = [optimiser_for(m) for m in models]
print("step   PyTorch      ours")
for step in range(301):
    x, y = [t.cuda() for t in batch(step)]
    losses = []
    for model, optimiser in zip(models, optimisers):
        loss = loss_of(model, x, y)
        loss.backward()
        optimiser.step()
        optimiser.zero_grad()
        losses.append(loss.item())
    if step in (0, 1, 10, 100, 200, 300):
        print(f"{step:4d}   {losses[0]:.4f}    {losses[1]:.4f}")
torch.save(models[1].state_dict(), "ours.pt")   # overwrites ours.pt
