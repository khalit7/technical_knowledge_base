import sys
import torch
from torch.utils._python_dispatch import TorchDispatchMode
from model import GPTConfig, get_batch, make_model

SHORT = {torch.float32: "32", torch.bfloat16: "16"}
# these only make a new view: not printed
QUIET = ("view", "transpose", "split", "aten.t.", "detach")

class ShowTypes(TorchDispatchMode):
    def __torch_dispatch__(self, func, types, args=(), kwargs=None):
        out = func(*args, **(kwargs or {}))
        many = isinstance(out, (tuple, list))
        first = out[0] if many else out
        if not any(word in str(func) for word in QUIET):
            given = [SHORT[a.dtype] for a in args if torch.is_tensor(a)]
            name = str(func).removeprefix("aten.").removesuffix(".default")
            print(f"{name:45}{' '.join(given):9}-> {SHORT[first.dtype]}")
        return out

device = sys.argv[1]
config = GPTConfig()
model = make_model(config, device)
h = torch.randn(8, 64, 256, device=device)      # what a block receives
with torch.autocast(device, dtype=torch.bfloat16), ShowTypes():
    model.blocks[0](h)
