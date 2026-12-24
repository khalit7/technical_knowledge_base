import torch
from book import chars, val_ids
from trained import model

x = val_ids[:512].view(8, 64)                # without .clone()
torch.export.save(torch.export.export(model, (x,)), "leak.pt2")

example = torch.export.load("leak.pt2").example_inputs[0][0]
print("the example:", tuple(example.shape))
block = torch.empty(0, dtype=torch.int64).set_(example.untyped_storage())
print(f"in the file: {len(block):,} characters")
print("".join(chars[i] for i in block[:46]))
