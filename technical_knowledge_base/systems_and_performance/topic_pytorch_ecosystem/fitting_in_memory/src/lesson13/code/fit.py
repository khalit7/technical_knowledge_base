import torch
from model import GPTConfig, get_batch, make_model

def build(**changes):    # the small GPT, with some settings changed
    cfg = GPTConfig(**changes)
    model = make_model(cfg, "cuda")
    opt = torch.optim.AdamW(model.parameters(), lr=6e-4)
    x, y = get_batch(cfg, 0, "cuda")
    return model, opt, x, y

def step(model, opt, x, y):
    scores, loss = model(x, y)
    loss.backward()
    opt.step()
    opt.zero_grad()

def peak_mb(fn):    # the most that is allocated while fn runs
    torch.cuda.reset_peak_memory_stats()
    fn()
    return torch.cuda.max_memory_allocated() / 1e6
