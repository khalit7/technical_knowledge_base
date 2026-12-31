"""What tracemalloc counts: 100 MB as Python bytes, as a NumPy array, as a PyTorch tensor."""
import tracemalloc, numpy as np, torch
tracemalloc.start()
def seen(name, make):
    before = tracemalloc.get_traced_memory()[0]; x = make(); print(f'{name:14} {(tracemalloc.get_traced_memory()[0] - before) / 1e6:6.1f} MB seen')
seen('Python bytes', lambda: bytes(100_000_000)); seen('NumPy array', lambda: np.ones(100_000_000, dtype=np.uint8)); seen('torch tensor', lambda: torch.ones(100_000_000, dtype=torch.uint8))
