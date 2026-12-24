import torch
from gpt import GPT
from trained import x


class CarefulGPT(GPT):
    def forward(self, x):
        if x.max() >= 65:
            raise ValueError("no such character")
        return super().forward(x)


model = CarefulGPT(V=65).eval()
print(model(x).shape)
torch.export.export(model, (x,))
