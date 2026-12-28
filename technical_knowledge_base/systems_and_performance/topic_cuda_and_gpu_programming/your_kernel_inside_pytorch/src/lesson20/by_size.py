"""mine.cu over sizes around the thread block, against PyTorch; run by the memory checker too."""
import math, torch, mine
later = torch.ones(64, 64, dtype=torch.bool, device='cuda').triu(1); torch.manual_seed(0); bad = 0; most = [0, 0, 0]
for n in (0, 1, 255, 256, 257, 512, 1000):
    x = torch.randn(n, device='cuda'); bad += not torch.equal(mine.square(x), x * x)
for shape in ((0, 64, 64), (64, 64), (1, 64, 64), (3, 64, 64), (8, 4, 64, 64)):
    x, g, k = [torch.randn(shape, device='cuda') * a for a in (20, 1, 1)]; ref = (x.double() * .125).masked_fill(later, -math.inf).softmax(-1); p = mine.softmax(x, .125)
    s = (g.double() * ref).sum(-1, keepdim=True); far = lambda a, b: (a - b).abs().max().item() if a.numel() else 0
    most = [max(a, b) for a, b in zip(most, (far(p, ref), far(mine.softmax_back(g, p, .125), ref * (g.double() - s) * .125), far(mine.attention(x / 20, k, g), ((x.double() / 20) @ k.double().transpose(-2, -1) * .125).masked_fill(later, -math.inf).softmax(-1) @ g.double())))]
print('square, sizes with an error:', bad); print('softmax, way back, attention: largest difference', ', '.join(f'{m:.1e}' for m in most))
