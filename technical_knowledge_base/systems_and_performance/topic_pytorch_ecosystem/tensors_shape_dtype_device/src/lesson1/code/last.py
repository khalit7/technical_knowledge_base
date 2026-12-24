import torch
import torch.nn.functional as F

device = "cuda" if torch.cuda.is_available() else "cpu"
x = torch.tensor([[2, 0, 0, 1], [0, 2, 0, 0]]).to(device)
y = torch.tensor([[0, 0, 1, 0], [2, 0, 0, 2]]).to(device)
table = torch.tensor([[0., 2., 1.], [1., 0., 1.], [2., 3., 0.]]).to(device)
scores = table[x]

def look(name, t):
    print(name, tuple(t.shape), t.dtype, t.device)

look("x", x)
look("scores", scores)
look("y", y)
B, T, V = scores.shape
print(F.cross_entropy(scores.reshape(B * T, V), y.reshape(B * T)))
