import torch
from torch.utils._python_dispatch import TorchDispatchMode
from torch.utils.flop_counter import FlopCounterMode
from model import GPTConfig, get_batch, make_model


class NoFormula(TorchDispatchMode):
    def __init__(self, formulas):
        super().__init__()
        self.formulas, self.names = formulas, set()

    def __torch_dispatch__(self, func, types, args=(), kwargs=None):
        if func._overloadpacket not in self.formulas:
            self.names.add(func._overloadpacket.__name__)
        return func(*args, **(kwargs or {}))


config = GPTConfig()
model = make_model(config)
x, y = get_batch(config, step=0)
counter = FlopCounterMode(display=False)
missing = NoFormula(counter.flop_registry)
with missing, counter:
    model(x, y)[1].backward()
print(f"{counter.get_total_flops():,} FLOPs;",
      len(missing.names), "names without a formula")
print(*sorted(missing.names))
