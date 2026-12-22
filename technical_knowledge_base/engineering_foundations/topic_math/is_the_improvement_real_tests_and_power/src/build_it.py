# --- 1
import numpy as np, torch
from scipy import stats
rng = np.random.default_rng(0)

heard = np.array([[2., 1.], [0., 1.]])                  # counts after "cat dog cat" and after "dog"
model = np.array([[1., 0.], [0., 1.], [1., -2.]])
rival = np.array([[1., 0.], [0., 1.], [1., -1.]])       # one weight differs: dog's, for sat
test = [(1,0),(1,2),(1,0),(1,1),(0,2),(0,1),(0,1),(0,0),(0,0),(0,2),      # (context, next word),
        (0,0),(0,1),(1,2),(0,0),(1,1),(1,0),(1,0),(1,2),(0,2),(0,1)]      # words: 0 cat, 1 dog, 2 sat
c, word = np.array(test).T

def losses(W):
    z = heard[c] @ W.T                                  # one row of scores per test word
    return np.log(np.exp(z).sum(axis=1)) - z[np.arange(20), word]

gain = losses(model) - losses(rival)                    # above 0: the rival was better
theirs = torch.nn.functional.cross_entropy(
    torch.tensor(heard[c] @ rival.T), torch.tensor(word), reduction="none")
print("average gain", gain.mean().round(4))
print("PyTorch agrees:", np.allclose(losses(rival), theirs.numpy()))

signs = rng.choice([-1, 1], size=(100_000, 20))         # 100,000 rounds of 20 coins
by_luck = (signs * gain).mean(axis=1)
# ties count as "as far"; 1e-9 is there because the computer rounds
print("p-value by flipping", np.mean(np.abs(by_luck) >= gain.mean() - 1e-9).round(3))
# --- 2
def paired(gain):
    n = len(gain)
    se = gain.std(ddof=1) / np.sqrt(n)
    half = stats.t.ppf(0.975, n - 1) * se               # the multiplier of lesson 16
    p_value = 2 * stats.t.sf(abs(gain.mean()) / se, n - 1)      # area beyond, both sides
    return gain.mean() - half, gain.mean() + half, p_value

print("ours ", np.round(paired(gain), 3))
print("scipy p-value", stats.ttest_rel(losses(model), losses(rival)).pvalue.round(3))
# --- 3
def words_needed(sd, gain, power=0.8, level=0.05):
    line = stats.norm.ppf(1 - level / 2)                # 1.96
    beyond = stats.norm.ppf(power)                      # 0.84
    return int(np.ceil(((line + beyond) * sd / gain) ** 2))

print("paired", words_needed(0.475, 0.274), " unpaired, per model", words_needed(1.134, 0.274))

value = np.array([-0.1438, 0.8562, -0.0586, 0.9414])    # the four possible gains
habit = np.array([1/4, 1/4, 3/8, 1/8])                  # how often each comes (section 5)
for n in (20, 24, 40):
    x = rng.choice(value, p=habit, size=(100_000, n))   # 100,000 tests of n words
    t = x.mean(axis=1) / (x.std(axis=1, ddof=1) / np.sqrt(n))
    # found = beyond the upper line only: the rival is better, and the test says so
    print(n, "words: found in", np.mean(t > stats.t.ppf(0.975, n - 1)).round(2))
# --- 4
import grown                                            # both models' losses, and story numbers
def by_story(gain, story):
    _, story = np.unique(story, return_inverse=True)
    total = np.bincount(story, weights=gain - gain.mean())      # add up inside each story
    S = len(total)
    # S / (S - 1): the n - 1 correction of lesson 16, for S stories
    return np.sqrt((total**2).sum() * S / (S - 1)) / len(gain), S

all_gains = grown.model - grown.rival
for keep in (grown.story < 20, grown.story >= 0):       # the first 20 stories, then all of them
    g = all_gains[keep]
    se, S = by_story(g, grown.story[keep])
    half = stats.t.ppf(0.975, S - 1) * se
    print(S, "stories: gain", g.mean().round(4), "+-", half.round(4))

first = grown.story < 20
a, b = grown.model_right[first], grown.rival_right[first]
only_rival, only_model = np.sum(b & ~a), np.sum(a & ~b)
exact = stats.binomtest(int(only_rival), int(only_rival + only_model))
print("only one is right:", only_rival, only_model, " p-value", exact.pvalue.round(2))
# --- 5
def equal_rivals(shape):                                # real gains, random signs: all equal
    return rng.choice(all_gains, shape) * rng.choice([-1, 1], shape)

def t_statistic(x):
    return x.mean(axis=-1) / (x.std(axis=-1, ddof=1) / np.sqrt(x.shape[-1]))

rounds = [np.abs(t_statistic(equal_rivals((20, 400)))) for _ in range(2000)]    # 400 words each
print("at least one false alarm among 20:", np.mean([t.max() > 1.96 for t in rounds]).round(2),
      " at 0.05/20:", np.mean([t.max() > 3.02 for t in rounds]).round(2))

x = equal_rivals((4000, 2000))                          # 4,000 runs of up to 2,000 words
looks = [np.abs(t_statistic(x[:, :n])) > 1.96 for n in range(200, 2001, 200)]
print("one look at the end:", looks[-1].mean().round(2),
      " ten looks:", np.any(looks, axis=0).mean().round(2))
