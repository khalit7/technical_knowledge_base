import torch
from model import GPTConfig, get_batch, make_model

config = GPTConfig()

def read(value):                # one kept value, as a number
    try:
        return f"{float(value):.4f}"
    except RuntimeError:
        return "error "

def train(name, keep):          # six steps; keep something of each loss
    model = make_model(config, "cuda")
    opt = torch.optim.AdamW(model.parameters(), lr=6e-4)
    fast = torch.compile(model, mode="reduce-overhead")
    kept = []
    for i in range(6):
        x, y = get_batch(config, i, "cuda")
        loss = fast(x, y)[1]
        loss.backward()
        opt.step()
        opt.zero_grad()
        kept.append(keep(loss))
    print(name, *[read(value) for value in kept])       # after the training

train("loss.item():          ", lambda loss: loss.item())
train("loss.detach().clone():", lambda loss: loss.detach().clone())
train("loss:                 ", lambda loss: loss)
train("loss.detach():        ", lambda loss: loss.detach())
