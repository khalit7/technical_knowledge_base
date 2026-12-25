"""Called by on_cpu.py: where the first call of the small GPT spends its time, in seconds. PyTorch's clock is read after the forward pass and again after backward(), so that each number holds one part only. Prints one JSON line."""
import json, time, torch
from model import GPTConfig, get_batch, make_model
from torch._dynamo.utils import calculate_time_spent as spent
torch.set_num_threads(4); x, y = get_batch(GPTConfig(), 0); f = torch.compile(make_model())
a = time.perf_counter(); s, l = f(x, y); b = time.perf_counter(); F = dict(spent()); l.backward(); c = time.perf_counter(); B = dict(spent())
print(json.dumps({'first forward': b - a, 'first backward': c - b, 'reading': F['entire_frame_compile'] - F['backend_compile'], 'forward': F['backend_compile'], 'of it Inductor': F.get('inductor_compile', 0), 'back': B.get('entire_backward_compile', 0)}))
