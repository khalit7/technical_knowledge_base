# The code printed in the section "Build it". Its real output is out/blocks.json; check_numbers.py compares both with the page.
# --- 1
import numpy as np
import torch
import torch.nn.functional as F

photo = np.array([[0, 0, 0, 0, 0, 0],            # 1 is dark, 0 is clean card
                  [0, 1, 0, 0, 0, 0],
                  [0, 0, 1, 0, 0, 0],
                  [0, 0, 0, 1, 0, 0],
                  [0, 0, 0, 0, 0, 0],
                  [1, 1, 1, 1, 1, 1]], dtype=np.float32)
weights = np.array([[2, -1, -1], [-1, 2, -1], [-1, -1, 2]], dtype=np.float32)

def slide(photo, weights):
    k = len(weights)
    answers = np.zeros((photo.shape[0] - k + 1, photo.shape[1] - k + 1), dtype=np.float32)
    for row in range(answers.shape[0]):
        for col in range(answers.shape[1]):
            frame = photo[row:row + k, col:col + k]
            answers[row, col] = (frame * weights).sum()       # the same nine weights at every place
    return answers

print(slide(photo, weights).astype(int))
library = F.conv2d(torch.tensor(photo)[None, None], torch.tensor(weights)[None, None])
print(library.shape, "largest difference", np.abs(library[0, 0].numpy() - slide(photo, weights)).max())
# --- 2
from torch import nn

torch.manual_seed(0)
net = nn.Sequential(                 # the shape after each layer: photos, channels, height, width
    nn.Conv2d(1, 8, 3),              # 64, 8, 14, 14     8 filters of 3 x 3 x 1, a base each
    nn.ReLU(),                       # 64, 8, 14, 14
    nn.Conv2d(8, 16, 3),             # 64, 16, 12, 12    16 filters of 3 x 3 x 8, a base each
    nn.ReLU(),                       # 64, 16, 12, 12
    nn.AdaptiveMaxPool2d(1),         # 64, 16, 1, 1      the largest answer of each map
    nn.Flatten(),                    # 64, 16
    nn.Linear(16, 1),                # 64, 1             one score per photo
)
x = torch.zeros(64, 1, 16, 16)       # 64 grey photos
for layer in net:
    x = layer(x)
    n = sum(p.numel() for p in layer.parameters())
    print(f"{type(layer).__name__:18}{str(tuple(x.shape)):20}{n or ''}")
print("weights and bases:", sum(p.numel() for p in net.parameters()))
# --- 3
from photos import make_photos

def ready(P):                                    # from -0.5 to 0.5, with a channel axis
    return torch.tensor(P, dtype=torch.float32)[:, None] - 0.5

def train(net, x, y, passes=50):
    y = torch.tensor(y, dtype=torch.float32)
    steps = torch.optim.Adam(net.parameters(), lr=0.001)
    for _ in range(passes):
        for i in torch.randperm(len(x)).split(64):
            steps.zero_grad()
            F.binary_cross_entropy_with_logits(net(x[i])[:, 0], y[i]).backward()
            steps.step()

@torch.no_grad()
def right(net, x, y):
    return ((net(x)[:, 0] > 0).numpy() == y).mean().round(3)

P, torn = make_photos(4000, seed=0)
dense = nn.Sequential(nn.Flatten(), nn.Linear(256, 128), nn.ReLU(), nn.Linear(128, 1))
for name, m in [("dense", dense), ("convolutional", net)]:
    train(m, ready(P), torn)
    line = [right(m, ready(P), torn)]
    for k in (0, 3):                             # the parcel k pixels further right
        Q, t = make_photos(1500, seed=1000, shift=(0, k))
        line.append(right(m, ready(Q), t))
    print(name, "| old photos", line[0], "| new", line[1], "| new, moved by 3", line[2])
# --- 4
import copy
from parcels import make_envelopes

def network():                                   # the same layers as in block 2
    return nn.Sequential(nn.Conv2d(1, 8, 3), nn.ReLU(), nn.Conv2d(8, 16, 3), nn.ReLU(),
                         nn.AdaptiveMaxPool2d(1), nn.Flatten(), nn.Linear(16, 1))

E, t = make_envelopes(40, seed=0)                # 40 marked photos from the second shop
Q, u = make_envelopes(3000, seed=1000)           # new ones, to judge
print("the parcel network as it is:", right(net, ready(Q), u))
stretched = np.clip(0.65 + 1.57 * (Q - 0.90), 0, 1)   # card and tear get the parcels' shades
print("the same, contrast stretched:", right(net, ready(stretched), u))

probe = copy.deepcopy(net)
for p in probe.parameters():
    p.requires_grad = False                      # freeze the filters
probe[6] = nn.Linear(16, 1)                      # a new last layer, which may learn
print("numbers to learn:", sum(p.numel() for p in probe.parameters() if p.requires_grad))
train(probe, ready(E), t, passes=3000)
print("new last layer only:", right(probe, ready(Q), u))

whole = copy.deepcopy(net)                       # everything trained on, the old last layer too
train(whole, ready(E), t, passes=1500)
print("everything, old last layer kept:", right(whole, ready(Q), u))

for name in ("everything, new last layer", "from scratch"):
    scores = []
    for start in range(5):                       # five random starts each
        torch.manual_seed(start)
        m = network()
        if name != "from scratch":
            m[0], m[2] = copy.deepcopy(net[0]), copy.deepcopy(net[2])   # the old filters
        train(m, ready(E), t, passes=1500)
        scores.append(float(right(m, ready(Q), u)))
    print(name + ":", scores)
