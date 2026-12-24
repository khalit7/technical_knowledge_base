import torch

a = torch.tensor([1., 2.])
whole = torch.tensor([1, 2])
w = torch.tensor([1., 2.], requires_grad=True)
sparse = a.to_sparse()
with torch.inference_mode():
    made_inside = torch.tensor([1., 2.])

print("a          ", torch._C._dispatch_keys(a))
print("whole      ", torch._C._dispatch_keys(whole))
print("w, marked  ", torch._C._dispatch_keys(w))
print("sparse     ", torch._C._dispatch_keys(sparse))
print("made_inside", torch._C._dispatch_keys(made_inside))
