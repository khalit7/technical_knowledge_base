# Build the page's small datasets into inputs/datasets.json.
# Run from src/: uv run --with scikit-learn python data/prep.py
import json, csv, numpy as np
from sklearn.datasets import make_moons, make_circles, load_breast_cancer
from sklearn.model_selection import train_test_split

def split2d(X, y, name, src, kind):
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, stratify=y, random_state=0)
    mu, sd = Xtr.mean(0), Xtr.std(0)
    f = lambda A: np.round((A - mu) / sd, 3).tolist()
    return {"name": name, "src": src, "kind": kind, "Xtr": f(Xtr), "ytr": ytr.astype(int).tolist(), "Xte": f(Xte), "yte": yte.astype(int).tolist()}

D = {}
X, y = make_moons(200, noise=0.25, random_state=0)
D["moons"] = split2d(X, y, "Two moons", "sklearn make_moons(200, noise=0.25, random_state=0)", "synthetic")
X, y = make_circles(200, noise=0.1, factor=0.5, random_state=1)
D["circles"] = split2d(X, y, "Circles", "sklearn make_circles(200, noise=0.1, factor=0.5, random_state=1)", "synthetic")
r = np.random.RandomState(2); c = np.array([[1, 1], [-1, -1], [1, -1], [-1, 1]]); lab = np.array([0, 0, 1, 1])
k = r.randint(0, 4, 200); X = c[k] + 0.5 * r.randn(200, 2); y = lab[k]
D["xor"] = split2d(X, y, "XOR", "four Gaussian blobs at (+-1, +-1), sd 0.5, opposite corners share a class, NumPy seed 2", "synthetic")
r = np.random.RandomState(3); y = r.randint(0, 2, 200); X = np.where(y[:, None] == 1, [1, 0.5], [-1, -0.5]) + r.randn(200, 2)
D["blobs"] = split2d(X, y, "Two blobs", "two Gaussian blobs at (-1, -0.5) and (1, 0.5), sd 1, NumPy seed 3", "synthetic")
bc = load_breast_cancer(); fi = [list(bc.feature_names).index("mean radius"), list(bc.feature_names).index("mean texture")]
D["cancer"] = split2d(bc.data[:, fi], (bc.target == 0).astype(int), "Breast cancer (2 features)",
                      "Wisconsin diagnostic breast cancer (UCI, via sklearn load_breast_cancer): mean radius, mean texture; class 1 = malignant", "real")
D["cancer"]["axes"] = ["mean radius (standardised)", "mean texture (standardised)"]

rows = list(csv.DictReader(open("inputs/mcycle.csv")))
mc = {"x": [float(r["times"]) for r in rows], "y": [float(r["accel"]) for r in rows],
      "src": "MASS::mcycle (Silverman 1985): head acceleration (g) against time after impact (ms) in simulated motorcycle crashes, 133 readings"}
json.dump({"lab": D, "mcycle": mc}, open("inputs/datasets.json", "w"))
print({k: len(v["ytr"]) + len(v["yte"]) for k, v in D.items()})
