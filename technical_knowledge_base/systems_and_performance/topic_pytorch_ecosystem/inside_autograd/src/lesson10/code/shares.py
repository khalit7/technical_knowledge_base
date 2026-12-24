import torch

a = torch.ones(3)
row, same = a[:2], a.detach()
other, copy = a.data, a.clone()
a += 1                                  # one write, into a
a += 1                                  # and another
for name, t in (("a", a), ("a[:2]", row), ("a.detach()", same),
                ("a.data", other), ("a.clone()", copy)):
    print(f"{name:11} counter {t._version}   first {t[0].item()}")
