import torch
from torch.utils.data import DataLoader, Dataset
from model import CHARS, TEXT, GPTConfig, make_model

device = "cuda" if torch.cuda.is_available() else "cpu"

class Windows(Dataset):
    def __len__(self):
        return len(TEXT) - 64
    def __getitem__(self, i):
        page = torch.tensor([CHARS.index(c) for c in TEXT])
        return page[i:i + 64], page[i + 1:i + 65]

loader = DataLoader(Windows(), batch_size=64, shuffle=True, drop_last=True)
model = make_model(GPTConfig(d_model=512, n_head=8), device)
opt = torch.optim.AdamW(model.parameters(), lr=6e-4, foreach=False)
losses, hits = [], []

def load(batches):
    x, y = next(batches)
    return x.to(device), y.to(device)

def forward(x, y):
    return model(x, y)          # the scores and the loss

def backward(loss):
    loss.backward()

def update():
    opt.step()
    opt.zero_grad()

def report(scores, loss, y):
    losses.append(loss.item())
    right = scores.cpu().argmax(-1) == y.cpu()
    hits.append(right.float().mean())

def step(batches):
    x, y = load(batches)
    scores, loss = forward(x, y)
    backward(loss)
    update()
    report(scores, loss, y)

def endless():                  # one epoch after the other
    while True:
        yield from loader
