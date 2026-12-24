import copy
import torch
import torch.nn as nn
from book import evaluate
from torchao.prototype.quantization.int4 import PrototypeInt4WeightOnlyConfig
from torchao.quantization import Int8WeightOnlyConfig, quantize_
from trained import apart, model, x


def in_blocks(module, name):                  # not the tied last layer
    return isinstance(module, nn.Linear) and name != "head"


def real_bytes(model):
    total = 0
    for p in model.parameters():              # a tied tensor comes once
        parts = [p]
        if hasattr(p, "tensor_data_names"):   # torchao's weights: look inside
            parts = [getattr(p, n) for n in p.__tensor_flatten__()[0]]
        total += sum(t.nbytes for t in parts)
    return total


eight, four = copy.deepcopy(model), copy.deepcopy(model)
quantize_(eight, Int8WeightOnlyConfig(), in_blocks)
quantize_(four, PrototypeInt4WeightOnlyConfig(group_size=32), in_blocks)

if __name__ == "__main__":
    for name, m in (("float32", model), ("8 bits", eight), ("4 bits", four)):
        print(f"{name:8}{real_bytes(m):>11,} bytes, loss {evaluate(m):.4f},",
              f"scores {apart(m(x), model(x)):.2f} apart")
