"""circle.py: the embedding of seed 0 at its key frequency k = 25, drawn over training (lesson 9, section 4's figure).
The plane: the two directions of the LAST checkpoint's embedding at k = 25 (its cos and sin components, orthonormalised).
Every checkpoint's 113 number embeddings are projected onto that same fixed plane, so the circle is not imposed by the
projection: at step 0 the points scatter. Also each frame's order score (below). Also: each frame's share of the embedding's squared norm that lies in the plane,
and at the last step the measured angles of 90, 40 and 17 relative to 0. Writes out/circle.json. CPU, seconds."""
import json, math, os, torch
from fourier import *
K0, RUN = 25, 'seed0'
STEPS = [0, 100, 200, 500, 1000, 1500, 2000, 3000, 4000, 5000, 6000, 7000, 8000, 9000, 10000, 12000, 15000, 20000, 40000]
def W(step): return modadd.load(0, step, name=RUN).W_E[:P].detach().double()
Wf = W(40000); c, s = Wf.T @ FB[2 * K0 - 1], Wf.T @ FB[2 * K0]
Q, _ = torch.linalg.qr(torch.stack([c, s], 1))                     # [128, 2]: the fixed plane
frames = []
def order(xy, sgn):
    """how well the points sit at their predicted angles 360*25*a/113, up to one common rotation: the length of the
    average of exp(i(measured - predicted)); 1 = every point exactly at its place, about 0.1 or less = no order (113 random angles)."""
    th = torch.atan2(xy[:, 1], xy[:, 0]); pr = sgn * 2 * math.pi * K0 * torch.arange(P, dtype=torch.float64) / P
    return torch.complex(torch.cos(th - pr), torch.sin(th - pr)).mean().abs().item()
for st in STEPS:
    E = W(st); xy = E @ Q
    frames.append(dict(step=st, xy=[[round(v, 3) for v in p] for p in xy.tolist()],
                       share=round(((xy ** 2).sum() / (E ** 2).sum()).item(), 4)))
xy = torch.tensor(frames[-1]['xy']); ang = torch.rad2deg(torch.atan2(xy[:, 1], xy[:, 0]))
rel = lambda a: round(((ang[a] - ang[0]).item()) % 360, 1)
th = lambda a: round((360 * K0 * a / P) % 360, 1)
# the sign of the rotation is arbitrary (a reflection of the plane): report the measured angles in the direction that matches
sgn = 1 if abs(rel(1) - th(1)) < abs((360 - rel(1)) % 360 - th(1)) else -1
relS = lambda a: round((sgn * (ang[a] - ang[0]).item()) % 360, 1)
radius = xy.norm(dim=1)
for f in frames: f['order'] = round(order(torch.tensor(f['xy'], dtype=torch.float64), sgn), 3)
# control: another seed's untrained embedding in the same plane (no shared start): its order score
# (the better of the two turning directions, since a reflected ring is as good a ring)
ctl_order = {f'seed{s}': round(max(order(modadd.load(0, 0, name=f'seed{s}').W_E[:P].detach().double() @ Q, g) for g in (1, -1)), 3) for s in (1, 2, 3, 4)}
# what 113 independent random angles score (the same better-of-two-directions rule): mean and 95th percentile of 10,000 draws
g_ = torch.Generator().manual_seed(598); rs = []
for _ in range(10000):
    t = torch.rand(P, generator=g_, dtype=torch.float64) * 2 * math.pi
    rs.append(max(order(torch.stack([torch.cos(t), torch.sin(t)], 1), g) for g in (1, -1)))
rs = torch.tensor(rs); random_order = dict(mean=round(rs.mean().item(), 3), p95=round(rs.quantile(0.95).item(), 3))
out = dict(k=K0, control_order=ctl_order, random_order=random_order, run=RUN, frames=frames, measured={a: relS(a) for a in (1, 90, 40, 17)}, predicted={a: th(a) for a in (1, 90, 40, 17)},
           radius_min=round(radius.min().item(), 3), radius_max=round(radius.max().item(), 3))
print({k: v for k, v in out.items() if k != 'frames'}, [(f['step'], f['share'], f['order']) for f in frames])
json.dump(out, open(os.path.join(HERE, 'out', 'circle.json'), 'w'))
