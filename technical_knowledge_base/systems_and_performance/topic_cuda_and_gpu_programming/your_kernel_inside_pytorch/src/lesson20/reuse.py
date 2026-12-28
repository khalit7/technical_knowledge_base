"""Does the next y get memory that the search y[y != k * k] has just given back? Read from the pool's own history (the safe variant, with a wait after the search)."""
import torch
from build import load_mine
load_mine('first', 'first.cu'); square = torch.ops.first.square; hits = 0
with torch.cuda.stream(torch.cuda.Stream()):
    x = torch.zeros(1000, device='cuda')
    for k in range(1, 21):
        x.fill_(k); y = square(x); torch.cuda.synchronize(); torch.cuda.memory._record_memory_history(max_entries=1000); bad = y[y != k * k]; torch.cuda.synchronize()
        freed = [t['addr'] for t in torch.cuda.memory._snapshot()['device_traces'][0] if t['action'] == 'free_completed']; torch.cuda.memory._record_memory_history(enabled=None)
        y2 = square(x); hits += y2.data_ptr() in freed; del y2; torch.cuda.synchronize()
print(f'the next y lay in memory that the search had just freed: {hits} of 20 rounds')
