# The code printed in the section "Build it". Its real output is out/blocks.json; check_numbers.py compares both with the page.
# --- 1
import torch

S = np.array([[2., -2.], [-2., 5.]])
values, V = np.linalg.eigh(S)                            # smallest first; eigenvectors in columns
print(values, abs(V @ np.diag(values) @ V.T - S).max() < 1e-12)

theirs = torch.linalg.eigvals(torch.tensor(P))           # P is not symmetric: eigvals, not eigvalsh
print(np.sort(theirs.real.numpy()).round(6))
print(np.linalg.eigvalsh(P).round(3))                    # the wrong function: no error, wrong numbers

X = np.array([[50., 50.], [50., 51.], [51., 50.]])       # lesson 7's three long phrases
print(*np.linalg.eigvalsh(X.T @ X).round(3))
# --- 2
from grown import words, word_pairs

last, came = word_pairs()
counts = np.zeros((2000, 2000))
np.add.at(counts, (last, came), 1)                       # how often each word followed each word
big = (counts / counts.sum(1, keepdims=True)).T          # one column per last word
often = np.bincount(came) / len(came)                    # how often each word is said at all

q = np.zeros(2000)
q[words.index('cat')] = 1
for words_later in range(1, 21):
    q = big @ q
    if words_later in (1, 2, 5, 10, 20):
        top = [words[i] for i in np.argsort(-q)[:4]]
        print(f"{words_later:2}  off by {abs(q - often).sum() / 2:.7f}  {top}")
# --- 3
from grown import E

X = E - E.mean(0)                                        # centre: each column's average becomes 0
C = X.T @ X / len(X)                                     # covariance, 32 x 32
values, V = np.linalg.eigh(C)
values, V = values[::-1], V[:, ::-1]                     # largest first
print((values[:4] / values.sum()).round(3))              # part of the total variance

t_values, t_V = torch.linalg.eigh(torch.tensor(C))
print(abs(t_values.numpy()[::-1] - values).max() < 1e-12)
print(abs(t_V.numpy()[:, -1] @ V[:, 0]).round(6))        # same direction, up to its sign

along = X @ V[:, 0]                                      # one number per word
order = np.argsort(along)
print(*[words[i] for i in order[:6]])
print(*[words[i] for i in order[-6:]])
# --- 4
X_said = E - often @ E                                   # minus the average over the text
C_said = (X_said * often[:, None]).T @ X_said            # each row counts as often as its word is said
part = np.linalg.eigvalsh(C_said)[::-1] / np.trace(C_said)
print(part[:4].round(3), part[:24].sum().round(3))
