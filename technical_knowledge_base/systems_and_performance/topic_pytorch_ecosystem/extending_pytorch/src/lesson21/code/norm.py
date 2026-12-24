import torch
import torch.nn as nn
from gpt import GPT                            # lesson 7's file


class RMSNorm(nn.Module):
    """Divides the numbers of a place by their typical size."""

    def __init__(self, C, square):
        super().__init__()
        self.weight, self.square = nn.Parameter(torch.ones(C)), square

    def forward(self, x):                      # (B, T, C)
        mean = self.square(x).mean(-1, keepdim=True)
        return self.weight * x / (mean + 1e-5).sqrt()


def norm_gpt(square, V=43, seed=0):
    torch.manual_seed(seed)
    model = GPT(V)
    for block in model.blocks:                 # in place of LayerNorm
        block.ln1, block.ln2 = RMSNorm(256, square), RMSNorm(256, square)
    model.ln_f = RMSNorm(256, square)
    return model
