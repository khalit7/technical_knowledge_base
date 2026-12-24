import copy
import statistics
import time
import torch
import torch.nn as nn
from torchao.prototype.quantization.int4 import PrototypeInt4WeightOnlyConfig
from torchao.quantization import (Int8DynamicActivationInt8WeightConfig,
                                  Int8WeightOnlyConfig, quantize_)

torch.set_num_threads(4)
torch.set_grad_enabled(False)
layer = nn.Sequential(nn.Linear(4096, 4096, bias=False))
kinds = {"float32": layer}
for name, config in (("8 bits", Int8WeightOnlyConfig()),
                     ("8 bits, input too", Int8DynamicActivationInt8WeightConfig()),
                     ("4 bits", PrototypeInt4WeightOnlyConfig(group_size=32))):
    kinds[name] = copy.deepcopy(layer)
    quantize_(kinds[name], config)

for rows in (1, 64, 512):
    data = torch.randn(rows, 4096)
    for name, kind in kinds.items():
        times = []
        for _ in range(9):
            start = time.perf_counter()
            kind(data)
            times.append(1000 * (time.perf_counter() - start))
        middle = statistics.median(times)
        print(f"{rows:4} rows, {name:18}{middle:8.1f} ms",
              f"({min(times):.1f} to {max(times):.1f})")
