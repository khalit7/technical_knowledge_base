"""Lesson 8, selector 1, step 2: the student. A small head on frozen page vectors learns to predict the labeller's grades,
then scores every pool page. Vectors: the [CLS] vector of Snowflake-arctic-embed-m's last layer (out/edu_emb.npy, first 512
tokens), as FineWeb-Edu's classifier uses them. Head: Linear(768, 768) + tanh + Linear(768, 1), the shape of FineWeb-Edu's
trained part (BERT pooler + regression layer), mean squared error, AdamW lr 3e-4, batch 256, 20 epochs, on the CPU.
Graded pages (score 0..5; replies without a score dropped) split at random (seed 0): 16,000 train, 2,000 to pick the epoch
(lowest squared error), the rest to report. Writes out/student.parquet (doc, edu_student) and out/student_meta.json."""
import os, glob, json, numpy as np, pandas as pd, torch
OUT = os.path.expanduser("~/kb_data/data/l8/out"); torch.manual_seed(0); torch.set_num_threads(int(os.environ.get("DC_THREADS", "4")))
pool = pd.read_parquet(os.path.join(OUT, "pool.parquet"), columns=["doc"])
emb = np.load(os.path.join(OUT, "edu_emb.npy")).astype(np.float32); assert len(emb) == len(pool)
row = pd.Series(np.arange(len(pool)), index=pool.doc.values)
g = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(os.path.join(OUT, "grades", "*.parquet")))])
n_all = len(g); g = g[g.score >= 0].reset_index(drop=True)
perm = np.random.default_rng(0).permutation(len(g)); tr, va, te = perm[:16000], perm[16000:18000], perm[18000:]
X = torch.from_numpy(emb[row[g.doc].values]); y = torch.tensor(g.score.values, dtype=torch.float32)
head = torch.nn.Sequential(torch.nn.Linear(768, 768), torch.nn.Tanh(), torch.nn.Linear(768, 1))
opt = torch.optim.AdamW(head.parameters(), lr=3e-4)
def pred(idx):
    with torch.no_grad(): return head(X[idx])[:, 0].numpy()
def f1(p, t):        # positive class: score >= 3 (rounded prediction, clipped to 0..5)
    pp = np.clip(np.round(p), 0, 5) >= 3; tt = t >= 3
    tp = (pp & tt).sum(); prec = tp / max(pp.sum(), 1); rec = tp / max(tt.sum(), 1)
    f_pos = 2 * prec * rec / max(prec + rec, 1e-9)
    tn = (~pp & ~tt).sum(); pn = tn / max((~pp).sum(), 1); rn = tn / max((~tt).sum(), 1); f_neg = 2 * pn * rn / max(pn + rn, 1e-9)
    return float(f_pos), float((f_pos + f_neg) / 2), float(prec), float(rec)
best, hist, state = 1e9, [], None
for ep in range(20):
    for b in torch.randperm(len(tr)).split(256):
        i = tr[b.numpy()]; loss = torch.nn.functional.mse_loss(head(X[i])[:, 0], y[i]); opt.zero_grad(); loss.backward(); opt.step()
    mv = float(np.mean((pred(va) - g.score.values[va]) ** 2)); hist.append(round(mv, 4))
    if mv < best: best, state, best_ep = mv, {k: v.clone() for k, v in head.state_dict().items()}, ep + 1
head.load_state_dict(state)
pt = pred(te); tt = g.score.values[te]
f_pos, f_macro, prec, rec = f1(pt, tt)
with torch.no_grad():
    allp = torch.cat([head(torch.from_numpy(emb[i:i + 65536]))[:, 0] for i in range(0, len(emb), 65536)]).numpy()
pd.DataFrame({"doc": pool.doc.values, "edu_student": allp}).to_parquet(os.path.join(OUT, "student.parquet"))
from scipy.stats import spearmanr
fw = pd.read_parquet(os.path.join(OUT, "edu_scores.parquet"))
meta = dict(graded=n_all, parsed=len(g), train=len(tr), val=len(va), test=len(te), best_epoch=best_ep, val_mse=hist,
            test_mse=float(np.mean((pt - tt) ** 2)), test_f1_pos=f_pos, test_f1_macro=f_macro, test_precision=prec, test_recall=rec,
            test_spearman=float(spearmanr(pt, tt)[0]), test_exact=float(np.mean(np.clip(np.round(pt), 0, 5) == tt)),
            test_within1=float(np.mean(np.abs(np.clip(np.round(pt), 0, 5) - tt) <= 1)),
            spearman_student_fineweb_edu_pool=float(spearmanr(allp, fw.edu_fw.values)[0]),
            labeller_vs_fineweb_edu_spearman=float(spearmanr(g.score.values, fw.edu_fw.values[row[g.doc].values])[0]),
            score_counts={str(k): int((g.score == k).sum()) for k in range(6)},
            test_conf=[[int(((tt == a) & (np.clip(np.round(pt), 0, 5) == b)).sum()) for b in range(6)] for a in range(6)])
json.dump(meta, open(os.path.join(OUT, "student_meta.json"), "w"), indent=1); print(json.dumps(meta, indent=1))
