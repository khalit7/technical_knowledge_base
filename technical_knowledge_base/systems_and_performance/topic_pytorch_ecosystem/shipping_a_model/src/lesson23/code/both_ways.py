import torch


class Recorded(torch.nn.Module):
    def forward(self, x):
        return torch.cond(x.sum() > 0,
                          lambda x: x * 10, lambda x: x - 1, (x,))


up, down = torch.tensor([1., 2.]), torch.tensor([-1., -2.])
run = torch.export.export(Recorded(), (up,)).module()
print(run(up).tolist(), run(down).tolist())
