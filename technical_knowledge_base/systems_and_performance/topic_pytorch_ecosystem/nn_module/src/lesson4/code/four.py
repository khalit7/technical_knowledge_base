import torch
import torch.nn as nn

torch.manual_seed(0)
net = nn.Sequential(nn.Linear(8, 8), nn.Dropout(0.5))    # one after the other
h = torch.ones(8)
print("mode  inside     same  record")
for mode in ("train", "eval"):
    net.train(mode == "train")                           # net.eval() is net.train(False)
    a, b = net(h), net(h)
    print(f"{mode:5} normal    ", torch.equal(a, b), a.requires_grad)
    with torch.no_grad():
        a, b = net(h), net(h)
    print(f"{mode:5} no_grad() ", torch.equal(a, b), a.requires_grad)
