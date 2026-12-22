# The code printed in the section "Build it". Its real output is out/blocks.json; check_numbers.py compares both with the page.
# --- 1
import numpy as np

old = np.array([[9, 2], [7, 1], [5, 3], [4, 0], [2, 2], [1, 1], [3, 1], [8, 1]], float)  # hours, marks
who = np.array("Nadia Omar Lena Victor Rosa Tom Ines Hugo".split())
new = np.array([[6, 3], [2, 0], [4, 1], [3, 2], [10, 0]], float)

def squared(a, b):                               # every row of a against every row of b
    return ((a[:, None] - b[None]) ** 2).sum(axis=2)

for name, row in zip("Maya Paul Elif Jonas Sofia".split(), squared(new, old)):
    print(name, row.min(), who[row == row.min()])          # all of the nearest, so a tie shows

def kmeans(x, centres):
    while True:
        group = squared(x, centres).argmin(axis=1)                                   # assign
        moved = np.array([x[group == g].mean(axis=0) for g in range(len(centres))])  # average
        if np.allclose(moved, centres):
            return group, centres, squared(x, centres).min(axis=1).sum()
        centres = moved

for start in ([0, 5], [2, 7]):                   # Nadia and Tom, then Lena and Hugo
    group, centres, total = kmeans(old, old[start])
    print(who[start], "->", who[group == 0], who[group == 1], "sum", total.round(2))
# --- 2
from inbox import make_inbox, split_by_customer
from sklearn.ensemble import IsolationForest, RandomForestRegressor
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

box = make_inbox(seed=0)
X, y = box["X"], box["urgent"]     # words, hours, marks, account age, order value, earlier messages
train, test = split_by_customer(box, seed=0)
X2 = X.copy()
X2[:, 3] = X[:, 3] < 30                          # account age becomes "new customer?", 1 or 0

raw = KNeighborsClassifier(n_neighbors=25)
scaled = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=25))
runs = [("as they are", X, raw), ("scaled", X, scaled), ("scaled, new customer?", X2, scaled)]
for name, clues, model in runs:
    model.fit(clues[train], y[train])
    print(f"{name:22} right on {model.score(clues[test], y[test]):.3f}")

spam = [[150, 0.1, 8, 0, 3, 14]]                 # the six clues in the order above
forest = IsolationForest(random_state=0).fit(X)  # score_samples: lower is stranger
print("spam", forest.score_samples(spam).round(2))
print("strangest of the 6,000", forest.score_samples(X).min().round(2))
guess = RandomForestRegressor(min_samples_leaf=5, random_state=0).fit(X[:, :5], X[:, 5])
print("odd one: has 12 earlier messages, guessed", guess.predict([[20, 10, 1, 0, 40]]).round(1))
# --- 3
import json
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.feature_extraction.text import TfidfVectorizer

data = json.load(open("texts.json"))             # 800 texts, 16 numbers for each, and its true problem
kind = np.array(data["kind"])                    # 0 to 7, used only to judge the groups
words = TfidfVectorizer(token_pattern=r"\S+")     # weighted word counts: rare words count more
counts = words.fit_transform(data["texts"]).toarray()
embedded = np.array(data["vectors"])             # yours would come from a ready-made embedding model

for name, x in (("word counts", counts), ("embeddings", embedded)):
    group = KMeans(n_clusters=8, n_init=10, random_state=0).fit(x).labels_
    purity = sum(np.bincount(kind[group == g]).max() for g in range(8)) / 800    # most common kind
    kept = PCA(n_components=2).fit(x).explained_variance_ratio_.sum()      # share of the spread kept
    print(f"{name:12} columns {x.shape[1]:3}  purity {purity:.2f}  spread kept in 2-D {kept:.2f}")
