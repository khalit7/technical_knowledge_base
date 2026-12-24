import torch
from model import GPTConfig, get_batch, make_model

mb = lambda n: f"{n / 1e6:6.1f} MB"
cfg = GPTConfig()                # 4 blocks, width 256, 8 windows of 64
model = make_model(cfg, "cuda")
print("the model      ", mb(torch.cuda.memory_allocated()))

opt = torch.optim.AdamW(model.parameters(), lr=6e-4)
x, y = get_batch(cfg, 0, "cuda")

def step():
    scores, loss = model(x, y)
    loss.backward()
    opt.step()
    opt.zero_grad()

step()             # the first step also makes AdamW's memory
torch.cuda.reset_peak_memory_stats()
step()
print("one step, peak ", mb(torch.cuda.max_memory_allocated()))
