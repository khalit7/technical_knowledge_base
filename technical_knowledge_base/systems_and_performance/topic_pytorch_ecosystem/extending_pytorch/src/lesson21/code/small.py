import torch
import torch.nn as nn
import torch.nn.functional as F
from gpt import GPT                            # lesson 7's file


class Squared(nn.Module):
    """The feed-forward part, with square(relu(...)) in place of gelu."""

    def __init__(self, mlp, square):
        super().__init__()
        self.fc, self.proj, self.square = mlp.fc, mlp.proj, square

    def forward(self, x):
        return self.proj(self.square(F.relu(self.fc(x))))


def small_gpt(square, V=43, seed=0):
    torch.manual_seed(seed)
    model = GPT(V)
    for block in model.blocks:                 # the same numbers inside
        block.mlp = Squared(block.mlp, square)
    return model
