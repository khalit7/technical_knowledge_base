import torch
from model import GPTConfig, get_batch, make_model, make_optimizer

def slopes(model, x, y, dtype, scale):
    model.zero_grad()
    on = dtype != torch.float32
    with torch.autocast("cuda", dtype=dtype, enabled=on):
        scores, loss = model(x, y)
    (loss * scale).backward()
    return torch.cat([p.grad.flatten() for p in model.parameters()])

def lost(model, x, y, dtype, scale=1):
    # the share of slopes that became 0
    right = slopes(model, x, y, torch.float32, 1)
    ours = slopes(model, x, y, dtype, scale)
    model.zero_grad()
    gone = (ours == 0) & (right != 0)
    return (gone.sum() / (right != 0).sum()).item()

if __name__ == "__main__":
    config = GPTConfig(d_model=1024, n_head=16, batch_size=64)
    model = make_model(config, "cuda")
    optimiser = make_optimizer(model)
    for step in range(300):    # the float16 run of the puzzle
        x, y = get_batch(config, step, "cuda")
        with torch.autocast("cuda", dtype=torch.float16):
            scores, loss = model(x, y)
        loss.backward()
        optimiser.step()
        optimiser.zero_grad()
    for dtype, scale in ((torch.float16, 1), (torch.float16, 65536),
                         (torch.bfloat16, 1)):
        share = lost(model, x, y, dtype, scale)
        print(f"{str(dtype):15} loss x {scale:5}  {share:7.2%} lost")
