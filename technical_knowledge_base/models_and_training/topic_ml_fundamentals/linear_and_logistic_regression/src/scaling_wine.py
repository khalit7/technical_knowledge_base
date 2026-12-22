"""Feature scaling on a real table (UCI wine, bundled with scikit-learn), for the Advanced tab. From the Normalisation page's src/scaling.py, its parts 1 and 4,
with scikit-learn 1.10's arguments (alphas, not Cs).    CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/mlf/venv/bin/python -B scaling_wine.py   -> out/wine.json"""
import json, os
import numpy as np, sklearn
from sklearn.datasets import load_wine
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegressionCV
from sklearn.metrics import accuracy_score, log_loss
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
X, y = load_wine(return_X_y=True, as_frame=True); Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.30, random_state=42); out = {'sklearn': sklearn.__version__}
A = np.logspace(-5, 5, 20)
for shared in (True, False):          # the published example passes one PCA object to both pipelines
    pca = PCA(n_components=2); cv = lambda: LogisticRegressionCV(alphas=A, scoring='neg_log_loss', l1_ratios=(0,))
    u = make_pipeline(pca if shared else PCA(n_components=2), cv()).fit(Xtr, ytr); s = make_pipeline(StandardScaler(), pca, cv()).fit(Xtr, ytr)
    out['shared' if shared else 'separate'] = {k: [accuracy_score(yte, m.predict(Xte)), log_loss(yte, m.predict_proba(Xte))] for k, m in (('raw', u), ('standardised', s))}
M = X.drop(columns=['alcohol']).values
def cond(M):
    M = np.c_[np.ones(len(M)), M]; ev = np.linalg.eigvalsh(M.T @ M / len(M)); return float(ev[-1] / ev[0])
out['condition'] = dict(raw=cond(M), standardised=cond((M - M.mean(0)) / M.std(0)), minmax=cond((M - M.min(0)) / np.ptp(M, axis=0)))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out/wine.json'), 'w'), indent=1); print(out)
