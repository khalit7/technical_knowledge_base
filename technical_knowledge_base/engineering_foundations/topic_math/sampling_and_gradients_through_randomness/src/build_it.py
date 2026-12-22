# --- 1
import numpy as np

rng = np.random.default_rng(0)
def softmax(z):
    e = np.exp(z - z.max())
    return e / e.sum()

def draw(q, n):                                 # n words by stacking
    return np.searchsorted(q.cumsum()[:-1], rng.random(n), side='right')

n, z = 100_000, np.array([2., 1., 0.])          # scores of cat, dog, sat
q, p = softmax(z), np.array([1/4, 1/4, 1/2])    # the model, the toddler
stacked = draw(q, n)
noise = -np.log(-np.log(rng.random((n, 3))))    # Gumbel noise, one per score
largest = (z + noise).argmax(axis=1)
print("model   ", q.round(4))
print("stacked ", (np.bincount(stacked) / n).round(4))
print("Gumbel  ", (np.bincount(largest) / n).round(4))
print("sat, reweighted to the toddler:", ((p / q)[stacked] * (stacked == 2)).mean().round(3))
# --- 2
def slope_from_draws(z, reward, n, baseline=0.):
    q = softmax(z)
    w = draw(q, n)
    r = reward[w] - baseline                    # one number per draw
    y_part = np.bincount(w, weights=r, minlength=len(z)) / n     # average of r times y
    return y_part - r.mean() * q                # minus the average of r times q

def exact(z, reward):                           # the slope of the sum of q times reward
    q = softmax(z)
    return q * (reward - q @ reward)

likes_sat = np.array([0., 0., 1.])
print("exact              ", exact(z, likes_sat).round(4))
print("draws              ", slope_from_draws(z, likes_sat, n).round(4))
print("draws, 10 10 11    ", slope_from_draws(z, likes_sat + 10, n).round(4))
print("the same, baseline ", slope_from_draws(z, likes_sat + 10, n, 10.09).round(4))

for step in range(201):                         # learn from 100 draws at a time
    if step % 50 == 0: print(f"update {step:3d}  q", softmax(z).round(3))
    z = z + 1.0 * slope_from_draws(z, likes_sat, 100)            # plus: uphill
# --- 3
import torch
torch.manual_seed(0)
z = torch.tensor([2., 1., 0.], requires_grad=True)
model = torch.distributions.Categorical(logits=z)
w = model.sample((100_000,))
reward = (w == 2).float()
stand_in = -(reward * model.log_prob(w)).mean()
stand_in.backward()
print("words:  slope of the average reward", (-z.grad).numpy().round(4))

mean = torch.tensor(1., requires_grad=True)
bell = torch.distributions.Normal(mean, 1.)
print("sample  keeps the way back:", bell.sample().requires_grad)
print("rsample keeps the way back:", bell.rsample().requires_grad)
(bell.rsample((100_000,)) ** 2).mean().backward()
print("number: slope of the average square", round(mean.grad.item(), 3))
# --- 4
from grown import scores_after, words
big = scores_after("lily was very")
r = np.zeros(2000); r[words.index("happy")] = 1.
found, truth = slope_from_draws(big, r, 1_000_000), exact(big, r)
for w in ("happy", "excited", "sad", "proud"):
    i = words.index(w)
    print(f"{w:8s} q {softmax(big)[i]:.3f}   exact {truth[i]:8.4f}   draws {found[i]:8.4f}")
