# --- 1
import numpy as np

counts = np.array([1, 1, 2])                    # cat, dog, sat among "cat dog sat sat"
fractions = counts / counts.sum()
z = np.array([2., 1., 0.])                      # the scores of lesson 0's model
for step in range(21):
    q = np.exp(z) / np.exp(z).sum()             # softmax
    loss = -(counts * np.log(q)).sum() / counts.sum()    # average minus ln
    if step in (0, 1, 2, 5, 10):
        print(f"{step:2d}  loss {loss:.3f}  q", q.round(3), " slopes", (q - fractions).round(3))
    z = z - 1.0 * (q - fractions)               # step size 1
print("after 20: q", q.round(3), " likelihood", np.prod(q ** counts).round(4))
# --- 2
import torch
import torch.nn.functional as F

words = torch.tensor([0, 1, 2, 2])              # cat dog sat sat
z = torch.tensor([2., 1., 0.], requires_grad=True)
opt = torch.optim.SGD([z], lr=1.0)
for step in range(20):
    opt.zero_grad()
    loss = F.cross_entropy(z.expand(4, 3), words)    # one row of scores per word; averages
    loss.backward()
    opt.step()
print("q", torch.softmax(z, 0).detach().numpy().round(3))
w, x, y = torch.tensor(1.5), torch.tensor([1., 2., 3.]), torch.tensor([2., 3., 7.])
nll = -torch.distributions.Normal(w * x, 1.0).log_prob(y).sum()
half = ((w * x - y) ** 2).sum() / 2
print("minus ln of the densities", round(nll.item(), 3), " half the squared errors", round(half.item(), 3),
      " difference", round((nll - half).item(), 3))
# --- 3
from grown import batches, fit_half, report_half

def measure(half, T):                           # average loss, claimed, came true
    loss = claimed = right = 0.
    for z, came in batches(half):               # scores (places, 2000), the words that came
        z = z / T
        q = np.exp(z - z.max(axis=1, keepdims=True))         # minus the largest: no overflow
        q /= q.sum(axis=1, keepdims=True)
        loss -= np.log(q[np.arange(len(came)), came]).sum()
        claimed += q.max(axis=1).sum()
        right += (q.argmax(axis=1) == came).sum()
    return [round(float(v) / len(half), 3) for v in (loss, claimed, right)]

k = 1.0                                         # k = 1 / T, so that scores are multiplied by it
for step in range(25):
    slope = 0.
    for z, came in batches(fit_half):
        z = z / 0.7                             # the overconfident model's scores
        q = np.exp(k * (z - z.max(axis=1, keepdims=True)))
        q /= q.sum(axis=1, keepdims=True)
        slope += ((q * z).sum(axis=1) - z[np.arange(len(came)), came]).sum()
    k -= 0.05 * float(slope) / len(fit_half)    # expected score minus the score that came
T = 1 / k
print("fitted T", round(T, 3))
print("overconfident", measure(report_half, 0.7))
print("repaired     ", measure(report_half, 0.7 * T))
print("the original ", measure(report_half, 1.0))
