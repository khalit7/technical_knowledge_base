import sys
import torch
from model import GPTConfig, get_batch, make_model

width, layers, windows = map(int, sys.argv[1:])
cfg = GPTConfig(d_model=width, n_layer=layers, batch_size=windows)
model = make_model(cfg)
mine = {p.untyped_storage().data_ptr() for p in model.parameters()}
kept = {}                                 # address: bytes

def note(t):                              # called for every tensor kept
    s = t.untyped_storage()
    if s.data_ptr() not in mine:          # the model's own do not count
        kept[s.data_ptr()] = s.nbytes()
    return t

with torch.autograd.graph.saved_tensors_hooks(note, lambda t: t):
    loss = model(*get_batch(cfg, 0))[1]
print(f"{layers} blocks, {windows} window(s): "
      f"{sum(kept.values()) / 1e6:.1f} MB kept")
