# --- 1
import numpy as np
rng = np.random.default_rng(0)

P = np.array([[1/4, 1/4, 1/2],                          # the toddler's next word after "cat dog cat"
              [1/2, 1/4, 1/4]])                         # and after "dog": cat, dog, sat
n = 800_000
phrase = rng.integers(0, 2, n)                          # 0 or 1, half each
u = rng.random(n)                                       # between 0 and 1
# how many running totals has u passed? (explained below)
word = (u[:, None] >= P[phrase].cumsum(axis=1)).sum(axis=1)

z = np.array([2., 1., 0.])                              # the model's scores after "cat dog cat"
q = np.exp(z) / np.exp(z).sum()
after = word[phrase == 0]
loss = -np.log(q)[after]
print("fractions", (np.bincount(after) / len(after)).round(3), " the model said", q.round(3))
print("mean", loss.mean().round(3), " variance", loss.var().round(3), " sd", loss.std().round(3))
# --- 2
joint = np.array([[np.mean((phrase == i) & (word == j)) for j in range(3)] for i in range(2)])
print(joint.round(3))
print("p(sat | cat dog cat)", (joint[0, 2] / joint[0].sum()).round(3))
print("p(cat dog cat | sat)", (joint[0, 2] / joint[:, 2].sum()).round(3))
# --- 3
half = len(loss) // 2
one, other = loss[:half], loss[half:2 * half]           # pairs of losses from different moments
print("two moments", (one + other).var().round(3), " the same one twice", (one + one).var().round(3))

rows = loss[:len(loss) // 30 * 30].reshape(-1, 30)      # 30 moments in each row
mean = rows.mean(axis=1)
print(len(mean), "averages of 30: sd", mean.std().round(3), " within two sd", np.mean(abs(mean - 1.658) < 2 * 0.151).round(3))
# --- 4
M = np.array([[0.375, 0.375, 0.25],                     # after "cat dog cat": playful
              [0.125, 0.125, 0.75]])                    # and sleepy
for prior in (0.5, 0.1):
    sleepy = (rng.random(n) < prior).astype(int)
    said = (rng.random(n)[:, None] >= M[sleepy].cumsum(axis=1)).sum(axis=1)
    rule = prior * M[1, 2] / (prior * M[1, 2] + (1 - prior) * M[0, 2])
    print("prior", prior, " counted", sleepy[said == 2].mean().round(3), " Bayes' rule", round(rule, 3))
# --- 5
import torch
from torch.distributions import Categorical, Normal

x = np.arange(-10, 10, 0.001) + 0.0005                  # the middles of thin strips
for power, name in ((x**2 / 2, "with the half"), (x**2, "without it")):
    height = np.exp(-power)
    # variance: squared distance x**2 from the mean 0; dividing by the sum makes the area 1
    print(name, " area", (height * 0.001).sum().round(4), " variance", ((x**2 * height).sum() / height.sum()).round(3))

def density(x, mu, sd):
    return np.exp(-(x - mu)**2 / (2 * sd**2)) / (sd * np.sqrt(2 * np.pi))

def area(a, b, strips):
    width = (b - a) / strips
    middles = a + width * (np.arange(strips) + 0.5)
    return (density(middles, 0, 0.02) * width).sum()

theirs = Normal(0., 0.02)
print("five strips", area(0.01, 0.02, 5).round(4), " torch", round((theirs.cdf(torch.tensor(0.02)) - theirs.cdf(torch.tensor(0.01))).item(), 4))
for k in (1, 2, 3):
    print("within", k, "sd", area(-0.02 * k, 0.02 * k, 1000).round(3))
print("height at 0", density(0, 0, 0.02).round(2), " torch", round(theirs.log_prob(torch.tensor(0.)).exp().item(), 2))
print("loss of sat", round(-Categorical(logits=torch.tensor(z)).log_prob(torch.tensor(2)).item(), 3))
# --- 6
from grown import favourite, came_true

for low in (0.2, 0.4, 0.6, 0.8):
    same = (favourite >= low) & (favourite < low + 0.1)
    print(same.sum(), " claimed", favourite[same].mean().round(3), " came true", came_true[same].mean().round(3))
