import torch
from gpt import GPT
from page import batch


@torch.no_grad()
def places_that_move(model, x, place):
    z = x.clone()
    z[0, place] = (z[0, place] + 1) % 43       # another character there
    change = (model(x) - model(z)).abs()       # (1, 64, 43)
    return (change.amax(dim=2)[0] > 1e-5).nonzero()[:, 0].tolist()


torch.manual_seed(0)
model = GPT(V=43)
x = batch(0)[0][:1]                            # one window, (1, 64)
print(places_that_move(model, x, 63))
print(places_that_move(model, x, 60))
for place in range(64):
    assert min(places_that_move(model, x, place)) == place
