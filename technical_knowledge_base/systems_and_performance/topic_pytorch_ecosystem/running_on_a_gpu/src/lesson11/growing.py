"""Advanced: batches that grow a little. Each step keeps results and makes a larger temporary one, as a forward pass does; the limit in MB comes from LIMIT."""
import os
import torch
total = torch.cuda.get_device_properties(0).total_memory
torch.cuda.set_per_process_memory_fraction(float(os.environ["LIMIT"]) * 1e6 / total)
MB = 250_000
weights = torch.zeros(900 * MB, device="cuda")
for batch in (8, 9, 10):
    kept = []
    for layer in range(8):
        kept.append(torch.zeros(12 * batch * MB, device="cuda"))
        work = torch.zeros(30 * batch * MB, device="cuda")
        del work
    print(f"batch {batch}: allocated {torch.cuda.memory_allocated() / 1e6:.0f}, reserved {torch.cuda.memory_reserved() / 1e6:.0f}, peak {torch.cuda.max_memory_allocated() / 1e6:.0f} MB", flush=True)
    del kept
