# --- 1
import numpy as np
rng = np.random.default_rng(0)

z = np.array([2., 1., 0.])                              # the model's scores after "cat dog cat"
L = -np.log(np.exp(z) / np.exp(z).sum())                # the loss if cat, dog or sat comes
p = np.array([1/4, 1/4, 1/2])                           # the toddler's true habit
truth = (p * L).sum()
sd = np.sqrt((p * (L - truth)**2).sum())
print("truth", truth.round(3), " sd of one loss", sd.round(3))

for n in (4, 16, 64, 256):
    tests = rng.choice(L, p=p, size=(20_000, n))        # 20,000 tests of n words, one per row
    found = tests.mean(axis=1).std()
    print(n, "words: sd of the averages", found.round(3), " formula", (sd / np.sqrt(n)).round(3))
# --- 2
import torch
from scipy import stats

def interval(x):                                        # works along the last axis
    n = x.shape[-1]
    mean = x.mean(axis=-1)
    se = x.std(axis=-1, ddof=1) / np.sqrt(n)            # ddof=1: divide by n - 1
    t = stats.t.ppf(0.975, n - 1)                       # 2.131 for 16 numbers
    return mean - t * se, mean + t * se

A = np.repeat(L, [2, 6, 8])                             # test A: 2 cats, 6 dogs, 8 sats
low, high = interval(A)
print("multipliers", stats.norm.ppf(0.975).round(3), stats.t.ppf(0.975, 15).round(3))
print("test A", A.mean().round(3), " interval", low.round(3), high.round(3))
theirs = stats.ttest_1samp(A, 0).confidence_interval(0.95)
print("scipy  interval", theirs.low.round(3), theirs.high.round(3))
print("sd of A: NumPy", A.std().round(3), " with ddof=1", A.std(ddof=1).round(3), end="  ")
print("torch", round(torch.tensor(A).std().item(), 3))

low, high = interval(rng.choice(L, p=p, size=(100_000, 16)))
print("caught the truth", np.mean((low <= truth) & (truth <= high)).round(3))
# --- 3
def bootstrap(x, statistic, times=4000):
    rows = rng.integers(0, len(x), size=(times, len(x)))    # places, drawn with replacement
    return statistic(x[rows], axis=1)

means = bootstrap(A, np.mean)
print("sd", means.std().round(3), " middle 95%", np.quantile(means, [0.025, 0.975]).round(3))
theirs = stats.bootstrap((A,), np.mean, n_resamples=4000, method="percentile", rng=rng)
print("scipy", theirs.standard_error.round(3), " middle 95%", np.round(theirs.confidence_interval, 3))
# --- 4
from grown import loss, story                           # 447,290 losses, and the story number of each

print("mean", loss.mean().round(3), " median", np.median(loss).round(3), " sd", loss.std().round(3))
x = np.random.default_rng(1).choice(loss, 400)          # a small test: 400 words picked at random
fresh = rng.choice(loss, size=(10_000, 400))            # normally out of reach: 10,000 other tests
for name, f in (("mean", np.mean), ("median", np.median), ("largest", np.max)):
    ours, true = bootstrap(x, f).std(), f(fresh, axis=1).std()
    print(f"{name:8}", f(x).round(3), " bootstrap sd", ours.round(3), " true sd", true.round(3))
# --- 5
N = len(loss)
d = loss - loss.mean()                                  # each word's distance from the average
by_word = np.sqrt((d**2).sum()) / N
total = np.bincount(story, weights=d)                   # add up the distances inside each story
by_story = np.sqrt((total**2).sum()) / N
print("by word", by_word.round(4), " by story", by_story.round(4))

S = len(total)
words, sums = np.bincount(story), np.bincount(story, weights=loss)
pick = rng.integers(0, S, size=(4000, S))               # the bootstrap, with whole stories
print("bootstrap by story", (sums[pick].sum(axis=1) / words[pick].sum(axis=1)).std().round(4))
# --- 6
W = torch.tensor([[1., 0.], [0., 1.], [1., -2.]])       # the three-word model
X = torch.tensor([[2., 1.]] * 4 + [[0., 1.]] * 4)       # four times "cat dog cat", four times "dog"
y = torch.tensor([0, 1, 2, 2, 0, 0, 1, 2])              # the word that came: 0 cat, 1 dog, 2 sat

def slope(rows):                                        # sat's dog weight, from one batch
    w = W.clone().requires_grad_()
    torch.nn.functional.cross_entropy(X[rows] @ w.T, y[rows]).backward()
    return w.grad[2, 1].item()

print("all eight", round(slope(list(range(8))), 3))
print("pairs", [round(slope([i, i + 4]), 3) for i in range(4)])
one = np.array([slope([i]) for i in range(8)])          # one slope per example
for size in (2, 8, 32):
    batches = rng.choice(one, size=(20_000, size)).mean(axis=1)
    formula = one.std() / np.sqrt(size)
    print("batch", size, " average", batches.mean().round(3), " sd", batches.std().round(3), " formula", formula.round(3))
