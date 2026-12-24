import torch
import torch.nn as nn
from int8weight import Int8Weight, to_int8

layer = nn.Linear(4, 2)
to_int8(layer)
torch.save(layer.state_dict(), "layer.pt")   # overwrites layer.pt

try:
    torch.load("layer.pt")
except Exception as err:
    print(type(err).__name__)

with torch.serialization.safe_globals([Int8Weight]):
    state = torch.load("layer.pt")
other = nn.Linear(4, 2)
other.load_state_dict(state, assign=True)
print(type(other.weight).__name__,
      torch.equal(other.weight.small, layer.weight.small))
