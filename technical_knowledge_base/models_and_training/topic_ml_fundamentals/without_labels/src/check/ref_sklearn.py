# Reference outputs from scikit-learn for the Advanced tab's engine (parts/30_js_ml.js); check_ml.mjs compares. Copied from the Trees page, only what this page uses.
# Run from src/: python -B check/ref_sklearn.py   (writes check/ref.json, not committed)
import json, warnings, numpy as np
from sklearn.cluster import KMeans, DBSCAN
from sklearn.mixture import GaussianMixture
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings("ignore")
D = json.load(open("inputs/datasets.json")); R = {}

fa = np.array([D["faithful"]["x"], D["faithful"]["y"]]).T; Z = StandardScaler().fit_transform(fa)
C0 = Z[[0, 1, 2]]
km = KMeans(3, init=C0, n_init=1, algorithm="lloyd", tol=0, max_iter=300).fit(Z)
R["kmeans"] = {"init_idx": [0, 1, 2], "centers": km.cluster_centers_.tolist(), "inertia": float(km.inertia_), "n_iter": int(km.n_iter_)}
R["kmeanspp_sklearn_inertia"] = [float(KMeans(2, init="k-means++", n_init=1, random_state=s).fit(Z).inertia_) for s in range(20)]
gm = {}
for it in [1, 5, 30]:
    w0 = np.array([0.5, 0.5]); mu0 = Z[[0, 1]]; v = Z.var(0); prec0 = np.array([np.diag(1 / v)] * 2)
    g = GaussianMixture(2, covariance_type="full", weights_init=w0, means_init=mu0, precisions_init=prec0, max_iter=it, tol=0, reg_covar=1e-6).fit(Z)
    gm[it] = {"w": g.weights_.tolist(), "mu": g.means_.tolist(), "S": g.covariances_.tolist()}
R["gmm"] = gm
R["dbscan"] = {}
for key, eps, ms in [("cmoons", 0.2, 5), ("cblobs", 0.3, 5), ("cblobs", 0.5, 5)]:
    P2 = np.array([D[key]["x"], D[key]["y"]]).T
    R["dbscan"][f"{key}_{eps}_{ms}"] = DBSCAN(eps=eps, min_samples=ms).fit(P2).labels_.tolist()
Xw = np.array(D["wine"]["X"])
R["pca"] = {}
for nm, A in [("std", StandardScaler().fit_transform(Xw)), ("raw", Xw)]:
    p = PCA().fit(A); comps = p.components_.copy()
    for i in range(len(comps)):
        j = np.argmax(np.abs(comps[i])); comps[i] *= np.sign(comps[i][j])
    R["pca"][nm] = {"ratio": p.explained_variance_ratio_.tolist(), "c0": comps[0].tolist(), "c1": comps[1].tolist()}
json.dump(R, open("check/ref.json", "w"))
print("ok")
