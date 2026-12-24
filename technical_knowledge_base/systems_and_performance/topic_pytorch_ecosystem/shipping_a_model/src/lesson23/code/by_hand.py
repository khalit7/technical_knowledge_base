import torch
import torch.nn as nn
from torchao.quantization import Int8WeightOnlyConfig, quantize_

row = torch.tensor([[0.318, -2.55, 1.034, 0.046]])
scale = row.abs().max() / 127.5
stored = (row / scale).round().clamp(-128, 127)
back = stored * scale
print(round(scale.item(), 4), stored.tolist())
print([round(v, 4) for v in back[0].tolist()])

layer = nn.Linear(4, 1, bias=False)
layer.weight = nn.Parameter(row)
quantize_(layer, Int8WeightOnlyConfig())
print(round(layer.weight.scale.item(), 4), layer.weight.qdata.tolist())
