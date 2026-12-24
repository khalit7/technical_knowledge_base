import torch
from trained import model, x


class Checked(torch.nn.Module):              # goes around any model
    def __init__(self, model):
        super().__init__()
        self.model = model

    def forward(self, x):
        torch._check(x.max().item() < 65)    # there are only 65
        torch._check(x.min().item() >= 0)
        return self.model(x)


if __name__ == "__main__":
    run = torch.export.export(Checked(model), (x,)).module()
    print(tuple(run(x).shape))
    for wrong in (70, -1):
        batch = x.clone()
        batch[0, 0] = wrong
        try:
            run(batch)
        except RuntimeError as e:
            print(e)
