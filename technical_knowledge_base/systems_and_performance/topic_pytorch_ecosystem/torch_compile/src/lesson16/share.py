"""Called by on_cpu.py: the small GPT, eager, on the CPU: which share of the time of whole steps goes into matmuls and attention, forward and backward? One JSON line."""
import json, torch
from torch.profiler import profile
from model import GPTConfig, get_batch, make_model
torch.set_num_threads(4); x, y = get_batch(GPTConfig(), 0); m = make_model(); o = torch.optim.AdamW(m.parameters(), lr=6e-4)
def step(): m(x, y)[1].backward(); o.step(); o.zero_grad()
for _ in range(10): step()
with profile() as p: [step() for _ in range(20)]
K = p.key_averages(); t = sum(e.self_cpu_time_total for e in K)
print(json.dumps(round(sum(e.self_cpu_time_total for e in K if e.key in ('aten::mm', 'aten::addmm') or 'scaled_dot' in e.key) / t, 3)))
