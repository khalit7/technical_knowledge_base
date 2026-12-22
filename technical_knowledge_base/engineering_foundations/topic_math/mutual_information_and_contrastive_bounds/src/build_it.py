# --- 1
import numpy as np

table = np.array([[1, 1, 2],                                     # after cat: cat, dog, sat
                  [2, 1, 1]]) / 8                                # after dog
before, after = table.sum(axis=1), table.sum(axis=0)             # the totals of the rows and columns
H = lambda p: -(p * np.log2(p)).sum()                            # entropy in bits; every number above 0

left = sum(before[i] * H(table[i] / before[i]) for i in range(2))
left_back = sum(after[j] * H(table[:, j] / after[j]) for j in range(3))
ratio = table / np.outer(before, after)                          # the real table over the independent one
print(f"next word: {H(after):.3f} - {left:.3f} = {H(after) - left:.3f} bits")
print(f"word before: {H(before):.3f} - {left_back:.3f} = {H(before) - left_back:.3f} bits")
print(f"as a KL: {(table * np.log2(ratio)).sum():.3f} bits, {(table * np.log(ratio)).sum():.4f} nats")
# --- 2
import torch
import torch.nn.functional as F

N, batches = 8, 20000
rng = np.random.default_rng(0)
drawn = rng.choice(6, size=(batches, N), p=table.ravel())        # cells of the table, numbered 0 to 5
given, word = drawn // 3, drawn % 3                              # N pairs in every batch: word before, next word
# all N words before (rows) against all N next words (columns), in every batch:
# the index shapes (batches, N, 1) and (batches, 1, N) stretch to (batches, N, N)
scores = np.log(ratio)[given[:, :, None], word[:, None, :]]

by_hand = np.log(np.exp(scores).sum(axis=2)) - scores[:, range(N), range(N)]    # -ln softmax at the partner
target = torch.arange(N).repeat(batches)                         # the partner of row i stands in column i
torch_loss = F.cross_entropy(torch.tensor(scores).reshape(-1, N), target)
saved = np.log(N) - by_hand.mean(axis=1)                         # one number per batch
print(f"loss: NumPy {by_hand.mean():.4f}, PyTorch {torch_loss.item():.4f}; ln N = {np.log(N):.4f}")
print(f"saved, average of {batches} batches: {saved.mean():.4f} nats")
print("saved, the first six batches:", saved[:6].round(3))
print(f"batches that claim more than the true 0.0425: {(saved > 0.0425).mean():.0%}")
# --- 3
from stories import pairs

def counted(prev, nxt, V=2000):                                  # the plug-in estimate, in nats
    # cell prev * V + nxt of one long row stands for the pair (prev, nxt); count, then fold into a V x V table
    t = np.bincount(prev * V + nxt, minlength=V * V).reshape(V, V) / len(prev)
    r, c = np.nonzero(t)                                         # skip empty cells: they add nothing, and ln 0 does not exist
    return (t[r, c] * np.log(t[r, c] / (t.sum(axis=1)[r] * t.sum(axis=0)[c]))).sum()

for which in ("held", "train"):
    prev, nxt = pairs(which)                                     # word before, next word
    print(f"{len(prev):>7} pairs: counted {counted(prev, nxt):.3f}, shuffled {counted(prev, rng.permutation(nxt)):.3f}")
