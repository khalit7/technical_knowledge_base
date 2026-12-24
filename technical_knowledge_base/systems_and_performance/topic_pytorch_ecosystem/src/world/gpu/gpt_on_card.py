"""The small GPT on card 0: its losses beside the CPU's, and the memory of one step by kind. Under 30 seconds.     sh gpu/run.sh"""
import json, os
import ptw
device = ptw.use_card()
import torch
from model import GPTConfig, get_batch, make_model, make_optimizer, train_step

MiB = 2 ** 20
cfg = GPTConfig()
model = make_model(cfg, device)
opt = make_optimizer(model)
out = {'card': torch.cuda.get_device_name(0), 'torch': torch.__version__, 'cuda': torch.version.cuda}
out['parameters, MiB'] = torch.cuda.memory_allocated() / MiB
x, y = get_batch(cfg, 0, device)
_, loss = model(x, y)
out['after forward, MiB'] = torch.cuda.memory_allocated() / MiB
loss.backward()
del loss, _
out['after backward, MiB'] = torch.cuda.memory_allocated() / MiB
opt.step()
opt.zero_grad()
out['between steps, MiB'] = torch.cuda.memory_allocated() / MiB
torch.cuda.reset_peak_memory_stats()
train_step(model, opt, x, y)
out['peak of one step, MiB'] = torch.cuda.max_memory_allocated() / MiB
out['reserved, MiB'] = torch.cuda.memory_reserved() / MiB
model = make_model(cfg, device)
opt = make_optimizer(model)
losses = [train_step(model, opt, *get_batch(cfg, s, device)).item() for s in range(300)]
out['loss'] = {str(s): round(losses[s], 4) for s in (0, 1, 100, 200, 299)}
out = {k: round(v, 2) if isinstance(v, float) else v for k, v in out.items()}
json.dump(out, open(os.path.join(ptw.HERE, 'runs/gpu_gpt.json'), 'w'), indent=1)
print(json.dumps(out, indent=1))
