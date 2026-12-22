# The code printed in the section "Build it". Its real output is out/blocks.json; check_numbers.py compares both with the page.
# --- 1
import numpy as np

X = np.array([[9, 2], [7, 1], [5, 3], [4, 0], [2, 2], [1, 1], [3, 1], [8, 1]])   # hours, marks
y = np.array([1, 1, 1, 0, 0, 0, 0, 0])                                            # 1 = urgent

def gini(y):
    q = y.mean()                             # share of urgent messages in the group
    return 1 - q**2 - (1 - q)**2

def best_question(X, y):
    best = (gini(y), None, None)             # asking nothing
    for clue in range(X.shape[1]):
        for t in np.unique(X[:, clue])[1:]:  # "is the clue t or more?"
            yes = X[:, clue] >= t
            after = yes.mean() * gini(y[yes]) + (1 - yes.mean()) * gini(y[~yes])
            if after < best[0]:
                best = (after, clue, t)
    return best

after, clue, t = best_question(X, y)
print(f"{['hours', 'marks'][clue]} {t} or more?  impurity {gini(y)} to {after}")
# --- 2
words, minutes = np.array([10, 20, 30, 40]), np.array([24, 22, 54, 60])
guess = np.full(4, minutes.mean())
step = 1.0                                               # libraries use 0.1 or 0.3
for r in range(2):
    error = minutes - guess
    def left(t):                                         # squared error left after "more than t words?"
        yes = words > t
        return ((error[yes] - error[yes].mean())**2).sum() \
             + ((error[~yes] - error[~yes].mean())**2).sum()
    t = min(words[:-1], key=left)
    yes = words > t
    guess = guess + step * np.where(yes, error[yes].mean(), error[~yes].mean())
    print(f"round {r + 1}: more than {t} words?  guesses {guess}  "
          f"squared error {((minutes - guess)**2).sum()}")
# --- 3
import lightgbm as lgb
from inbox import make_inbox, CLUES
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

box = make_inbox(6000, seed=1)
X, y, who = box["X"], box["urgent"], box["customer"]

def split(rows, share, seed):                            # lesson 2: whole customers on one side
    a, b = next(GroupShuffleSplit(1, test_size=share, random_state=seed).split(rows, groups=who[rows]))
    return rows[a], rows[b]

rest, test = split(np.arange(6000), 0.25, seed=0)
train, val = split(rest, 0.2, seed=1)

boosted = lgb.LGBMClassifier(n_estimators=2000, learning_rate=0.05, num_leaves=8,
                             min_child_samples=30, verbose=-1)
boosted.fit(X[train], y[train], eval_X=X[val], eval_y=y[val],
            callbacks=[lgb.early_stopping(50, verbose=False)])
print("rounds kept:", boosted.best_iteration_)

models = {
    "the line": make_pipeline(StandardScaler(), LogisticRegression()).fit(X[train], y[train]),
    "random forest": RandomForestClassifier(300, min_samples_leaf=5, random_state=0)
                         .fit(X[train], y[train]),
    "boosted trees": boosted}
for name, m in models.items():
    q = m.predict_proba(X[test])[:, 1]
    print(f"{name:14} right {((q > 0.5) == y[test]).mean():.3f}   loss {log_loss(y[test], q):.3f}")
# --- 4
from sklearn.inspection import permutation_importance

rise = permutation_importance(boosted, X[test], y[test], scoring="neg_log_loss",
                              n_repeats=10, random_state=0)
for j in np.argsort(-rise.importances_mean):
    print(f"{CLUES[j]:13} loss rises by {rise.importances_mean[j]:6.3f}")
