"""Where the 250,000 comparisons go: reads the TRACE files of walk.cpp (topic_other, topic_own, inside, ef 40), counts the paragraphs nearer to the question than the worst result, and lists cases. Also: gaps between neighbours in the true ten. Writes out/trace.json.  usage: python -B trace.py [question row]"""
import json, os, sys, numpy as np, faiss, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); L5 = os.path.expanduser(os.environ.get('L5', '~/kb_data/rag/l5')); L6 = os.path.expanduser(os.environ.get('L6', '~/kb_data/rag/l6'))
N, D = 1_000_000, 384; faiss.omp_set_num_threads(4); X = np.memmap(f'{L5}/docs.f32', np.float32, 'r', shape=(N, D)); Q = np.fromfile(f'{L5}/queries.f32', np.float32, 1000 * D).reshape(-1, D); out = {}
nearer = np.zeros((2, 1000)); tr = [np.loadtxt(f'{L6}/trace_topic_{k}.txt') for k in ('other', 'own')]
for a in range(0, N, 100_000):
    C = np.asarray(X[a:a + 100_000]) @ Q.T
    for j in (0, 1): nearer[j] += (C > tr[j][:, 4]).sum(0)
for j, k in enumerate(('other', 'own')):
    t = tr[j]; out[k] = {n: dict(mean=round(float(v.mean()), 1), median=float(np.median(v))) for n, v in (('until the first allowed', t[:, 0]), ('until ef results', t[:, 1]), ('in all', t[:, 2]), ('opened', t[:, 3]), ('paragraphs nearer than the worst result', nearer[j]))}
T = np.fromfile(f'{L6}/truth10.i32', np.int32).reshape(-1, 10); g = np.array([-np.diff(np.sort(np.asarray(X[T[i]]) @ Q[i])[::-1]) for i in range(1000)]); out['gaps in the true ten'] = dict(median=round(float(np.median(g)), 4), mean=round(float(g.mean()), 4), share_below_001=round(float((g < .01).mean()), 3))
print(json.dumps(out, indent=1))
attr = np.fromfile(f'{L6}/f_topic_other_attr.i32', np.int32); want = np.fromfile(f'{L6}/f_topic_other_want.i32', np.int32); own = np.fromfile(f'{L6}/f_topic_own_want.i32', np.int32)
P = pd.read_parquet(f'{L5}/sample.parquet'); print(P.columns.tolist()); q = pd.read_json(f'{L5}/queries.jsonl', lines=True) if os.path.exists(f'{L5}/queries.jsonl') else None
title = P['title'].to_numpy()
def names(c, n=8): ids = np.where(attr == c)[0]; m = np.asarray(X[ids]).mean(0); return [title[i] for i in ids[(np.asarray(X[ids]) @ m).argsort()[::-1][:n]]]
rows = [int(sys.argv[1])] if len(sys.argv) > 1 else [i for i in np.abs(tr[0][:, 2] - tr[0][:, 2].mean()).argsort()[:25]]
for i in rows: print(i, tr[0][i].tolist(), int(nearer[0][i]), 'own:', names(own[i], 5), 'asked for:', names(want[i], 5))
if len(sys.argv) > 1: i = rows[0]; out['case'] = dict(row=i, first=tr[0][i][0], filled=tr[0][i][1], all=tr[0][i][2], opened=tr[0][i][3], worst=tr[0][i][4], nearer=int(nearer[0][i]), own_subject=names(own[i]), owner=names(want[i]))
json.dump(out, open(f'{HERE}/out/trace.json', 'w'), indent=1, ensure_ascii=False)
