"""Lesson 11. GPU. A timer that does not wait measures how long Python needs to hand over the work."""
import ptw
device = ptw.use_card()
import torch
from model import GPTConfig, get_batch, make_model, make_optimizer, train_step

print(torch.cuda.get_device_name(0), 'torch', torch.__version__)
big = torch.randn(8192, 8192, device=device)
print(f"one matmul, 8192 x 8192: without waiting {ptw.time_ms(lambda: big @ big, device, 10, waiting=False):.3f} ms, with waiting {ptw.time_ms(lambda: big @ big, device, 10):.3f} ms")
cfg = GPTConfig(batch_size=64, d_model=512, n_head=8)
model = make_model(cfg, device)
opt = make_optimizer(model)
x, y = get_batch(cfg, 0, device)
step = lambda: train_step(model, opt, x, y)
print(f'one training step, batch 64, width 512: without waiting {ptw.time_ms(step, device, waiting=False):.2f} ms, with waiting {ptw.time_ms(step, device):.2f} ms')
