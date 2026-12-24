"""Questions of the first review. Writes out/round2.json.  usage: python -B round2.py   (then: walk filter ... share_y inside, see PLAN.md)
errors: PQ estimate minus cosine, 200 questions: over all paragraphs, over the true ten, and by the size of the true cosine. range: vectors with a number outside the int8 range. year7: a random filter with as many allowed as the year filter.
sixes: the forty points with 20,000 random choices of six allowed: how often filter after returns nothing, and filter inside is right."""
import json, os, random, numpy as np, faiss, sheet_rule as sh
HERE = os.path.dirname(os.path.abspath(__file__)); L5 = os.path.expanduser(os.environ.get('L5', '~/kb_data/rag/l5')); L6 = os.path.expanduser(os.environ.get('L6', '~/kb_data/rag/l6'))
N, D = 1_000_000, 384; faiss.omp_set_num_threads(3); X = np.memmap(f'{L5}/docs.f32', np.float32, 'r', shape=(N, D)); Q = np.fromfile(f'{L5}/queries.f32', np.float32, 1000 * D).reshape(-1, D); T = np.fromfile(f'{L6}/truth10.i32', np.int32).reshape(-1, 10); out = {}
random_six = [set(random.Random(s).sample(range(1, 41), 6)) for s in range(20_000)]; near = set(sorted(sh.d, key=sh.d.get)[:3]); nothing = right = 0
for ok in random_six:
    nothing += not (ok & near); right += set(sh.inside(ok, 3)[1]) == set(sorted(ok, key=sh.d.get)[:3])
out['sixes'] = dict(n=20_000, after_nothing=nothing / 20_000, inside_right=right / 20_000); print(out, flush=True)
B = np.load(f'{L6}/pq48_books.npy'); C = np.load(f'{L6}/pq48_codes.npy', mmap_mode='r'); nq = 200; sub = np.random.default_rng(1).choice(N, 100_000, replace=False); sub.sort(); XS = np.asarray(X[sub]); CS = np.asarray(C[sub]).astype(int); tab = np.einsum('mkd,qmd->qmk', B, Q[:nq].reshape(nq, 48, 8))
def est(codes, i): return tab[i][np.arange(48), codes].sum(1)
cos = XS @ Q[:nq].T; e = np.stack([est(CS, i) for i in range(nq)], 1); err = e - cos; top = np.stack([est(np.asarray(C[T[i]]).astype(int), i) - X[T[i]] @ Q[i] for i in range(nq)])
edges = [-1, 0, .1, .2, .3, .4, .5, 1]; out['errors'] = dict(all_mean=float(err.mean()), all_sd=float(err.std()), top_mean=float(top.mean()), top_sd=float(top.std()), top_sd_inside_a_question=float(top.std(1).mean()), top_gap_1_10=float(np.mean([(X[T[i][0]] - X[T[i][9]]) @ Q[i] for i in range(nq)])), top_too_low=float((top < 0).mean()),
    by_cosine=[dict(low=a, high=b, n=int(((cos >= a) & (cos < b)).sum()), mean=float(err[(cos >= a) & (cos < b)].mean()), sd=float(err[(cos >= a) & (cos < b)].std())) for a, b in zip(edges, edges[1:]) if ((cos >= a) & (cos < b)).any()]); print(json.dumps(out['errors'], indent=0), flush=True)
z = np.load(f'{L6}/int8.npz'); print({k: z[k].shape for k in z.files}); lo, hi = z[z.files[0]], z[z.files[1]]; st = np.where(hi > lo, (hi - lo) / 255, 1 / 255); bad = 0; worst = 0
for a in range(0, N, 100_000):
    x = np.asarray(X[a:a + 100_000]); o = np.maximum(lo - x, x - hi) / st; bad += int((o > 0).any(1).sum()); worst = max(worst, float(o.max()))
out['range'] = dict(vectors_outside=bad, worst_steps=worst); print(out['range'], flush=True)
n7 = json.load(open(f'{HERE}/out/filters.json'))['year']['allowed_mean']; at = np.zeros(N, np.int32); at[np.random.default_rng(11).permutation(N)[:int(n7)]] = 1; ids = np.where(at == 1)[0]; f = faiss.IndexFlatIP(D); f.add(np.asarray(X[ids])); I = ids[f.search(Q, 10)[1]].astype(np.int32)
at.tofile(f'{L6}/f_share_y_attr.i32'); np.ones(1000, np.int32).tofile(f'{L6}/f_share_y_want.i32'); I.tofile(f'{L6}/f_share_y_truth.i32'); out['year7'] = int(n7); json.dump(out, open(f'{HERE}/out/round2.json', 'w'), indent=1); print('done')
