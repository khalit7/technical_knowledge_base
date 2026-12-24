import torch

p = torch.tensor([0.75, 0.25, 0.], requires_grad=True)
logs = p.log()                              # ln 0 is -inf
safe = torch.where(p > 0, logs, 0.)         # 0 in its place
spread = -(p * safe).sum()
print(spread)

safe.register_hook(lambda slope: print("safe", slope))
logs.register_hook(lambda slope: print("logs", slope))
p.register_hook(lambda slope: print("p   ", slope))
spread.backward()
