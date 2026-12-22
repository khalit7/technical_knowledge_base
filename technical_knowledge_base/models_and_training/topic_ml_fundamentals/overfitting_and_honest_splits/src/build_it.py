# The code printed in the section "Build it". Its real output is out/blocks.json; check_numbers.py compares both with the page.
# --- 1
import numpy as np
from inbox import make_inbox
from sklearn.model_selection import GroupShuffleSplit
from sklearn.tree import DecisionTreeClassifier

box = make_inbox(2000, seed=4)
X, y, who = box["X"], box["urgent"], box["customer"]

def split(rows, share, seed):            # put whole customers aside
    cut = GroupShuffleSplit(1, test_size=share, random_state=seed)
    a, b = next(cut.split(rows, groups=who[rows]))
    return rows[a], rows[b]              # a and b are places inside rows; this gives message numbers

rest, test = split(np.arange(2000), 0.20, seed=0)      # the test set: do not touch
train, val = split(rest, 0.25, seed=1)
print("messages:", len(train), "training,", len(val), "validation,", len(test), "test")

def mistakes(depth, fit_on, judge_on):   # max_depth: questions in a row
    tree = DecisionTreeClassifier(max_depth=depth, random_state=0).fit(X[fit_on], y[fit_on])
    return 1 - tree.score(X[judge_on], y[judge_on])

dial = [1, 2, 3, 4, 5, 6, 8, 10, 14]
for d in dial:
    print(f"{d:2} questions  training {mistakes(d, train, train):.3f}  validation {mistakes(d, train, val):.3f}")
best = min(dial, key=lambda d: mistakes(d, train, val))
print("chosen:", best, "questions. Test, opened once:", round(mistakes(best, rest, test), 3))
# --- 2
from sklearn.model_selection import GroupKFold, cross_val_score

folds = GroupKFold(5, shuffle=True, random_state=0)
for d in (2, 3, 4, 14):
    tree = DecisionTreeClassifier(max_depth=d, random_state=0)
    right = cross_val_score(tree, X[rest], y[rest], groups=who[rest], cv=folds)
    print(f"{d:2} questions  mistakes per fold {(1 - right).round(3)}  average {1 - right.mean():.3f}")
# --- 3
from sklearn.feature_selection import SelectKBest
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

noise = np.random.default_rng(4).normal(size=(100, 5000))    # 100 messages, 5,000 clues that mean nothing
label = np.repeat([0, 1], 50)                                # half urgent, half not

chosen = SelectKBest(k=20).fit_transform(noise, label)       # looks at every label, then splits
print("chosen before the split:", cross_val_score(LogisticRegression(), chosen, label, cv=5).mean().round(2))
model = make_pipeline(SelectKBest(k=20), LogisticRegression())
print("chosen inside each fold:", cross_val_score(model, noise, label, cv=5).mean().round(2))
