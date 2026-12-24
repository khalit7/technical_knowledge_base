"""Questions about the whole library. whole.py makeclusters | <graph|clusters|search> | claims | show <n>.   (server of gpu.sh; makeclusters: k-means on the computer, then its reports)
graph and clusters: map (8 reports a call), then one call for the answer. search: the merged list of lesson 7 with the question."""
import json, os, re, sys, time, collections, numpy as np
import graph as G, groups as Q; from graph import W, BIG
CAP = 6000; BATCH = 8
MAP = """Here are {k} short reports on parts of a library of biomedical abstracts.

{reports}

Question about the whole library: {question}

Write down what these reports contribute to an answer: at most 5 points. Write one point on each line, in this form:
score | point | numbers of the reports it rests on
The score is from 0 to 100: how much the point helps to answer the question. If the reports contribute nothing, write only: 0 | nothing"""
LAST = 'Answer the question in at most 250 words. Use only {what}. Write for somebody who does not know the library.'
REDUCE = 'These are points from reports on all parts of a library of biomedical abstracts, the most helpful first.\n\n{points}\n\nQuestion about the whole library: {question}\n\n' + LAST.format(what='these points')
SEARCH = 'These are abstracts that a search in a library of biomedical abstracts returned.\n\n{points}\n\nQuestion about the whole library: {question}\n\n' + LAST.format(what='these abstracts')
def reports(arm): return [r['text'].strip() for r in json.load(open(f'{BIG}/gen/reports.{arm}.json'))]
def batches(R): return [list(range(i, min(i + BATCH, len(R)))) for i in range(0, len(R), BATCH)]
def shown(R, b): return '\n\n'.join(f'Report {n + 1}\n{R[n]}' for n in b)
def points(text, b):
    out = []
    for l in text.split('\n'):
        p = [x.strip(' .*') for x in re.sub(r'^\s*[-*]\s+', '', l).split('|')]
        m = re.search(r'\d+', p[0]) if len(p) >= 2 else None
        if m and int(m[0]) <= 100 and p[1].lower() != 'nothing': out.append((int(m[0]), p[1], sorted({int(x) for x in re.findall(r'\d+', ' '.join(p[2:]))} & {n + 1 for n in b})))
    return out
def merged(texts):
    """lesson 7's list for new questions: BM25 and MiniLM, RRF with k = 60"""
    s = W.scifact(); bm = W.BM25(s.texts); ids, X = W.vectors('scifact', 'minilm', 'docs'); import torch; torch.set_num_threads(4); V = W.encode(W.encoder('minilm'), texts)
    return [[d for d, _ in W.rrf([[d for d, _ in bm.search(t, 1000)], [d for d, _ in l]], depth=200)] for t, l in zip(texts, W.search(V, X, ids))]
def run(arm, questions):
    t0 = time.time(); bill = collections.Counter()
    def add(rs, k):
        for r in rs: bill[k + ' calls'] += 1; bill[k + ' read'] += r['read']; bill[k + ' written'] += r['written']; bill[k + ' cut'] += r['finish'] == 'length'
    if arm == 'search':
        s = W.scifact(); T = [f"{d['title'].rstrip('.')}. {d['text']}" for d in s.docs.values()]; ix = dict(zip(s.docs, T)); top = merged(questions); kept = [Q.fill([f'Abstract {n}: {ix[d]}' for n, d in enumerate(l, 1)], CAP) for l in top]; P = [SEARCH.format(points='\n\n'.join(k), question=q) for k, q in zip(kept, questions)]; side = [{'ids': l[:len(k)]} for l, k in zip(top, kept)]
    else:
        R = reports(arm); B = batches(R); m = G.many([((i, j), MAP.format(k=len(b), reports=shown(R, b), question=q)) for j, b in enumerate(B) for i, q in enumerate(questions)], 400); add(m.values(), 'map'); P, side = [], []
        for i, q in enumerate(questions):
            pts = sorted((p for j, b in enumerate(B) for p in points(m[i, j]['text'], b)), key=lambda p: -p[0]); good = [p for p in pts if p[0] > 0]; lines = Q.fill([f'({s}) {t}' for s, t, _ in good], CAP); P.append(REDUCE.format(points='\n'.join(lines), question=q)); side.append({'points': len(pts), 'above 0': len(good), 'at 80 or more': sum(p[0] >= 80 for p in pts), 'used': len(lines), 'top': good[:len(lines)], 'reports used': len({n for p in good[:len(lines)] for n in p[2]}), 'map': [m[i, j]['text'] for j in range(len(B))]})
    a = G.many(list(enumerate(P)), 500); add(a.values(), 'answer'); out = [{'question': q, **side[i], 'answer': a[i]['text'].strip(), 'read': a[i]['read'], 'finish': a[i]['finish']} for i, q in enumerate(questions)]
    return out, {'arm': arm, 'questions': len(questions), 'seconds': round(time.time() - t0, 1), **bill}
def clusters():
    """as many groups of abstracts as the graph has reports; each report from the abstracts nearest to the centre"""
    from sklearn.cluster import KMeans
    n = len(reports('graph')); ids, X = W.vectors('scifact', 'minilm', 'docs'); s = W.scifact(); t = time.time(); k = KMeans(n, n_init=1, random_state=17).fit(X); s1 = time.time() - t; jobs, used, size = [], [], []
    for c in range(n):
        m = np.flatnonzero(k.labels_ == c); m = m[np.argsort(-(X[m] @ k.cluster_centers_[c]))]; l = Q.fill([f"{s.docs[ids[j]]['title'].rstrip('.')}. {s.docs[ids[j]]['text']}" for j in m], Q.CAP); used.append([ids[j] for j in m[:len(l)]]); size.append(len(m)); jobs.append((c, Q.REPORT.format(what='abstracts', lines='\n\n'.join(l))))
    t = time.time(); r = G.many(jobs, 600); o = {'reports': n, 'k-means seconds': round(s1, 1), 'seconds': round(time.time() - t, 1), 'read': sum(x['read'] for x in r.values()), 'written': sum(x['written'] for x in r.values()), 'abstracts in a group, median': int(np.median(size)), 'abstracts read': sum(map(len, used))}
    json.dump([{'n': c, 'used': used[c], **r[c]} for c in range(n)], open(f'{BIG}/gen/reports.clusters.json', 'w'), ensure_ascii=False); json.dump(o, open('out/reports_clusters.json', 'w'), indent=1); print(o)
CLAIM = "Is this scientific claim supported or contradicted by scientific evidence? Base your answer strictly on these {what}.\nEnd your last message with one word inside <answer> and </answer>: supported, contradicted, or unable (if the {what} do not settle it).\n\n{points}\n\nClaim: {claim}"
def claims():
    """the 188 claims with a verdict: global search over the graph's reports against one search with 3 abstracts; the last call has the same words"""
    s = W.scifact(); ids = s.answerable; R = reports('graph'); B = batches(R); q = lambda i: 'Is this claim supported or contradicted: ' + s.claims[i]; bill = collections.Counter(); out = {}
    m = G.many([((i, j), MAP.format(k=len(b), reports=shown(R, b), question=q(i))) for j, b in enumerate(B) for i in ids], 400); top = dict(zip(ids, merged([s.claims[i] for i in ids]))); P = []
    for i in ids:
        good = sorted((p for j, b in enumerate(B) for p in points(m[i, j]['text'], b) if p[0] > 0), key=lambda p: -p[0]); P.append((('graph', i), CLAIM.format(what='points', points='\n'.join(Q.fill([t for _, t, _ in good], CAP)), claim=s.claims[i]))); P.append((('search', i), CLAIM.format(what='abstracts', points='\n\n'.join(f"[{n}] {s.docs[d]['title']}: {s.docs[d]['text']}" for n, d in enumerate(top[i][:3], 1)), claim=s.claims[i])))
    a = G.many(P, 900)
    def verdict(t): w = re.findall('supported|contradicted|unable', (re.findall(r'<answer>(.*?)</answer>', t, re.S) or [t.strip().split('\n')[-1]])[-1].lower()); return {'supported': 'SUPPORT', 'contradicted': 'CONTRADICT', 'unable': 'NEI'}[w[-1]] if w else 'OTHER'
    o = [{'id': i, 'label': s.label(i), **{k: {'verdict': verdict(a[k, i]['text']), 'text': a[k, i]['text'], 'read': a[k, i]['read'], 'finish': a[k, i]['finish']} for k in ('graph', 'search')}, 'map read': sum(m[i, j]['read'] for j in range(len(B)))} for i in ids]; json.dump(o, open(f'{BIG}/gen/claims.json', 'w'), ensure_ascii=False)
    print({k: [sum(x[k]['verdict'] == x['label'] for x in o), dict(collections.Counter(x[k]['verdict'] for x in o))] for k in ('graph', 'search')})
if __name__ == '__main__':
    qs = json.load(open('out/questions.json'))['questions']
    if sys.argv[1] == 'makeclusters': clusters()
    elif sys.argv[1] == 'claims': claims()
    else: out, bill = run(sys.argv[1], qs); json.dump(out, open(f'{BIG}/gen/whole.{sys.argv[1]}.json', 'w'), ensure_ascii=False); f = 'out/whole_bill.json'; o = json.load(open(f)) if os.path.exists(f) else {}; o[sys.argv[1]] = bill; json.dump(o, open(f, 'w'), indent=1); print(bill)
