import torch

a = torch.full((1000,), 2., requires_grad=True)     # 4,000 bytes
b = torch.full((1000,), 5., requires_grad=True)     # 4,000 bytes
c = torch.full((1000,), 5.)                         # not marked

def kept(operation):
    sizes = []
    def note(t):                    # called for every tensor kept
        sizes.append(t.nbytes)
        return t
    with torch.autograd.graph.saved_tensors_hooks(note, lambda t: t):
        operation()
    return sizes

print("a + b  ", kept(lambda: a + b))
print("a * b  ", kept(lambda: a * b))
print("a * c  ", kept(lambda: a * c))
print("a.log()", kept(lambda: a.log()))
print("a.exp()", kept(lambda: a.exp()))
