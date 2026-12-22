# --- 1
import numpy as np

prior = np.array([1/2, 1/2])                    # playful, sleepy
says_sat = np.array([1/4, 3/4])                 # p(sat | mood)
joint = prior * says_sat                        # p(sat, mood)
evidence = joint.sum()                          # p(sat): add up over the moods
posterior = joint / evidence

def bound(guess):
    return guess @ (np.log(joint) - np.log(guess))

print("ln evidence  ", np.log(evidence).round(3), "  posterior", posterior)
for guess in ([0.5, 0.5], [0.3, 0.7], posterior, [0.1, 0.9]):
    guess = np.array(guess)
    gap = guess @ np.log(guess / posterior)     # KL, the guess first
    print(guess, "bound", bound(guess).round(3), "gap", gap.round(3),
          "sum", (bound(guess) + gap).round(3))
# --- 2
def em_round(counts, tables, share, tiny=0.):
    # ln of a product of word probabilities is a sum: how often each word came, times ln of its probability
    joint = np.log(share) + counts @ np.log(tables).T            # ln p(session, mood), one column per mood
    evidence = np.logaddexp.reduce(joint, axis=1)                # ln of the sum over the moods
    guess = np.exp(joint - evidence[:, None])                    # 1. guess the moods: the posterior
    tables = guess.T @ counts + tiny                             # 2. refit the tables: weighted counts (a tiny above 0 prevents zeros)
    return evidence.sum(), guess, tables / tables.sum(1, keepdims=True), guess.mean(0)

sessions = np.array([[1., 1., 6.], [1., 1., 6.], [3., 3., 2.], [3., 3., 2.]])      # cat, dog, sat
tables = np.array([[.3, .3, .4], [.2, .2, .6]])                                    # playful, sleepy
share = np.array([.5, .5])
for r in range(11):
    evidence, guess, new_tables, share = em_round(sessions, tables, share)
    if r in (0, 1, 2, 3, 10):
        print(f"{r:2d}  ln p {evidence:.3f}  sleepy? {guess[:, 1].round(3)}  p(sat) {tables[:, 2].round(3)}")
    tables = new_tables
# --- 3
from stories import story_counts, words
counts, unseen = story_counts("train"), story_counts("held")
common = counts.sum(0) + 0.1
common /= common.sum()                                           # one table for all stories
print(f"one table    {-(unseen @ np.log(common)).sum() / unseen.sum():.3f} nats per word")

rng = np.random.default_rng(0)
tables = common * np.exp(0.1 * rng.standard_normal((2, 2000)))   # two tables, a little different by chance
tables /= tables.sum(1, keepdims=True)
share = np.array([.5, .5])
for r in range(40):
    _, guess, tables, share = em_round(counts, tables, share, tiny=0.1)
evidence = em_round(unseen, tables, share)[0]
print(f"two tables   {-evidence / unseen.sum():.3f} nats per word, shares {share.round(3)}")
often = common > 0.0002                                          # leave the rare words out of the list
for k in (0, 1):
    order = np.argsort(-np.where(often, tables[k] / common, 0))
    print(f"kind {k}: ", *[words[i] for i in order[:10]])
# --- 4
import torch
from torch.distributions import Normal, kl_divergence
torch.manual_seed(0)
x = torch.tensor(1.5)                                    # what we see
prior = Normal(0., 1.)                                   # p(z)
mean = torch.tensor(0.9, requires_grad=True)             # the guess q(z), two numbers to learn
ln_var = torch.tensor(0.3).log().requires_grad_()        # its ln variance: any number is allowed
opt = torch.optim.SGD([mean, ln_var], lr=0.01)
best = Normal(1.2, 0.2 ** 0.5)                           # the true posterior, only to check
evidence = Normal(0., 1.25 ** 0.5).log_prob(x)           # the true ln evidence, only to check

for step in range(1001):
    guess = Normal(mean, (ln_var / 2).exp())             # Normal wants the standard deviation
    z = guess.rsample((100,))                            # mean + sd * noise: the road back stays open
    rebuild = Normal(z, 0.5).log_prob(x).mean()          # average ln p(x | z) over the draws
    bound = rebuild - kl_divergence(guess, prior)
    if step in (0, 10, 100, 1000):
        with torch.no_grad():
            exact = evidence - kl_divergence(guess, best)
            print(f"{step:4d}  mean {mean:.3f}  variance {ln_var.exp():.3f}"
                  f"  bound from draws {bound:.3f}  exact {exact:.3f}")
    opt.zero_grad()
    (-bound).backward()                                  # minus: we climb
    opt.step()
print(f"evidence {evidence:.3f}")
