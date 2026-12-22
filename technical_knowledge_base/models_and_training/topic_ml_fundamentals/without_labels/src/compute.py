"""Every number of lesson 6 that is not worked by hand, and the points of its figures.
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 python -B src/compute.py        (CPU, about a minute)
Runs build_it.py block by block (out/blocks.json), writes out/numbers.json and parts/22_js_wl_data.js.
Inboxes and message texts come from the course's world (../../src/world); seeds as in the world's own experiments."""
import contextlib, io, itertools, json, os, re, sys, warnings
os.environ.setdefault('CUDA_VISIBLE_DEVICES', ''); os.environ.setdefault('OMP_NUM_THREADS', '4'); sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '../../src/world')]
import numpy as np, torch
from exp_words_photos import PROBLEMS, STRANGE, D, bag, contrast, encode, problem_set, tfidf
from scipy.spatial import ConvexHull
from umap import UMAP
from inbox import CLUES, best_possible, make_inbox, split_by_customer
from sklearn.cluster import DBSCAN, AgglomerativeClustering, KMeans, SpectralClustering
from sklearn.decomposition import PCA
from sklearn.ensemble import IsolationForest, RandomForestRegressor
from sklearn.manifold import TSNE
from sklearn.mixture import GaussianMixture
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor, NearestNeighbors
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings('ignore', message='n_jobs value')          # umap says so when a seed is given
R, F = {}, {}
ms = lambda v: dict(mean=np.mean(v, 0).round(6).tolist(), sd=np.std(v, 0).round(4).tolist(), runs=len(v))
r3 = lambda a, d=3: np.round(a, d).tolist()
purity = lambda c, y: sum(np.bincount(y[c == j]).max() for j in set(c)) / len(y)


def eight():
    E = np.array([[9, 2], [7, 1], [5, 3], [4, 0], [2, 2], [1, 1], [3, 1], [8, 1]], float); W = np.array([[6, 3], [2, 0], [4, 1], [3, 2], [10, 0]], float); sd = E.std(0); o = {}
    o['sd'] = sd.tolist()
    for k, f in (('as they are', [1, 1]), ('hours as minutes', [60, 1]), ('scaled', 1 / sd)): o['squared distances, ' + k] = ((((W[:, None] - E[None]) * f) ** 2).sum(2)).round(3).tolist()

    def km(C, E=E):
        n = 0
        while True:
            l = ((E[:, None] - C[None]) ** 2).sum(2).argmin(1); N = np.array([E[l == j].mean(0) for j in range(len(C))]); n += 1
            if np.allclose(N, C): return ((E - C[l]) ** 2).sum(), l, C, n
            C = N
    ends = [km(E[list(s)])[0] for s in itertools.combinations(range(8), 2)]; v = sorted(set(np.round(ends, 3))); o['two groups: where the 28 starts end'] = {str(x): int(np.isclose(ends, x, atol=1e-3).sum()) for x in v}
    best = {}
    for k in range(1, 6):
        for l in itertools.product(range(k), repeat=8):
            l = np.array(l)
            if len(set(l)) == k: best[k] = min(best.get(k, 1e9), sum(((E[l == j] - E[l == j].mean(0)) ** 2).sum() for j in range(k)))
    o['lowest sum for k'] = best; C = np.cov(E.T, bias=True) * 8; w, U = np.linalg.eigh(C); o['spread'] = dict(hours=C[0, 0], marks=C[1, 1], total=C[0, 0] + C[1, 1], direction=U[:, 1].tolist(), kept=w[1] / w.sum()); Z = (E - E.mean(0)) / sd; o['kept if scaled'] = PCA(1).fit(Z).explained_variance_ratio_[0]
    ends = {}
    for q in itertools.combinations(range(8), 2):
        v, l, _, _ = km(Z[list(q)], Z); ends.setdefault(f'{v:.3f}', []).append(sorted(sorted(np.array('Nadia Omar Lena Victor Rosa Tom Ines Hugo'.split())[l == j].tolist()) for j in (0, 1)))
    o['scaled, two groups: sum, starts, groups'] = [[k, len(v), v[0]] for k, v in sorted(ends.items(), key=lambda t: float(t[0]))]
    T = E - E.mean(0); o['cross'] = float((T[:, 0] * T[:, 1]).sum()); o['correlation'] = float(np.corrcoef(E.T)[0, 1]); h = .5 ** .5
    o['spread along (weights), as they are and scaled'] = [[*u, *(float(((A @ np.array(u)) ** 2).sum()) for A in (T, Z))] for u in ((1, 0), (.8, .6), (h, h), (0, 1))]; o['best direction if scaled'] = PCA(1).fit(Z).components_[0].tolist(); o['Nadia along (0.8, 0.6)'] = float(T[0] @ [.8, .6])
    R['eight'] = o


def neighbours():
    K = [1, 3, 5, 9, 15, 25, 51, 101, 201, 401, 1001]; sweep, rows, share, new, sdv, crowd, two, words_off = [], {}, {'as they are': [], 'scaled': []}, [], [], [], [], []
    for s in range(6):
        b = make_inbox(seed=s); X, y, e = b['X'], b['urgent'], b['minutes_expected']; tr, te = split_by_customer(b, seed=s); S = StandardScaler().fit(X[tr]); Z = S.transform(X); isnew = (X[:, 3] < 30).astype(float)
        zn = StandardScaler().fit(isnew[tr, None]).transform(isnew[:, None]); one = []
        for k in K: m = KNeighborsClassifier(k).fit(X[tr], y[tr]); one.append([1 - m.score(X[tr], y[tr]), 1 - m.score(X[te], y[te])])
        sweep.append(one)

        def go(name, A):
            c = KNeighborsClassifier(25).fit(A[tr], y[tr]); g = KNeighborsRegressor(25).fit(A[tr], b['minutes'][tr]); rows.setdefault(name, []).append([c.score(A[te], y[te]), *(float(np.sqrt(((g.predict(A[te]) - t[te]) ** 2).mean())) for t in (e, b['minutes']))])
        go('six clues as they are', X); go('six clues, scaled', Z); go('scaled, with "new customer?" in place of account age', np.c_[Z[:, [0, 1, 2, 4, 5]], zn]); go('hours, marks, order value, "new customer?", scaled', np.c_[Z[:, [1, 2, 4]], zn]); go('five clues as they are, without length', X[:, 1:]); go('account age alone', X[:, 3:4]); go('account age and length', X[:, [0, 3]]); go('length alone', X[:, :1]); go('scaled, without length and earlier messages', Z[:, 1:5])
        rows.setdefault('no neighbours', []).append([1 - y[te].mean(), float(e[te].std()), float(b['minutes'][te].std())]); rows.setdefault('best possible', []).append([best_possible(b['p'][te])['accuracy'], 0, float(np.sqrt(((e - b['minutes'])[te] ** 2).mean()))])
        c = y[tr][NearestNeighbors(n_neighbors=1001).fit(X[tr]).kneighbors(X[te])[1]].mean(1); crowd.append([y[tr].mean(), c[y[te] == 1].mean(), c.max()]); A = np.c_[X[:, 0], b['characters']]; two.append([np.corrcoef(A.T)[0, 1], PCA(1).fit(StandardScaler().fit_transform(A)).explained_variance_ratio_[0]])
        q = np.random.default_rng(s); words_off.append([np.abs(X[tr][i, 0] - X[te, 0][:, None]).mean() for i in (*(NearestNeighbors(n_neighbors=25).fit(A[tr]).kneighbors(A[te])[1] for A in (X, Z)), q.integers(0, len(tr), (len(te), 25)))])
        for nm, A in (('as they are', X), ('scaled', Z)): v = A[tr].var(0); share[nm].append(v / v.sum())
        q = te[isnew[te] == 1]; new.append([isnew[tr][NearestNeighbors(n_neighbors=25).fit(A[tr]).kneighbors(A[q])[1]].mean() for A in (X, Z)] + [isnew[tr].mean()]); sdv.append(S.scale_)
    R['urgent: share of all; among the 1,001 nearest of an urgent message, mean; most for any message'] = dict(**ms(crowd), highest=np.max(crowd, 0).tolist()); R['words and characters: correlation, spread kept by one direction'] = ms(two)
    R['words apart from the new message: 25 neighbours as they are, scaled, 25 random'] = ms(words_off)
    R['k'] = dict(K=K, **ms(sweep)); R['clue sets: right on urgent, minutes off'] = {k: ms(v) for k, v in rows.items()}; R['share of the squared distance'] = {k: ms(v) for k, v in share.items()}; R['new customers among the 25 neighbours of a new customer: as they are, scaled; share of all'] = ms(new); R['clue sd'] = ms(sdv)
    a = np.array(rows['hours, marks, order value, "new customer?", scaled']) - np.array(rows['scaled, with "new customer?" in place of account age']); R['four clues minus six with new customer, per inbox'] = a.round(6).tolist()
    a = np.array(rows['six clues as they are']) - np.array(rows['six clues, scaled']); R['as they are minus scaled, per inbox'] = a.round(6).tolist(); F['K'] = K; F['k'] = r3(np.mean(sweep, 0).T, 4); F['share'] = [r3(100 * np.mean(share[k], 0), 1) for k in share]


def fails():
    long, uneven, other = [], [], []
    for s in range(20):
        r = np.random.default_rng([61, s]); X = np.r_[r.normal(size=(150, 2)) * [4, .5], r.normal(size=(150, 2)) * [4, .5] + [0, 4]]; y = np.repeat([0, 1], 150); k = KMeans(2, n_init=10, random_state=s).fit(X).labels_; d = DBSCAN(eps=1, min_samples=5).fit(X).labels_
        wrong = sum((d >= 0) & (y != np.array([np.bincount(y[d == j]).argmax() if j >= 0 else -1 for j in d]))); long.append([1 - purity(k, y), (d < 0).mean(), wrong / 300, d.max() + 1, d.max() > 1])
        far = [(lambda d: sum((d >= 0) & (y != np.array([np.bincount(y[d == j]).argmax() if j >= 0 else -1 for j in d]))) / 300)(DBSCAN(eps=ep, min_samples=5).fit(X).labels_) for ep in (1.5, 2)]; gm = [1 - purity(GaussianMixture(2, n_init=10, random_state=s, **q).fit_predict(X), y) for q in ({}, dict(init_params='k-means++'))]
        if s == 0: F['long'] = [r3(X, 2), k.tolist()]
        r = np.random.default_rng([62, s]); X = np.r_[r.normal(size=(360, 2)) * 1.8, r.normal(size=(40, 2)) * .4 + [5, 0]]; k = KMeans(2, n_init=10, random_state=s).fit(X).labels_; j = np.bincount(k[360:]).argmax(); uneven.append([(k[:360] == j).sum(), (k[360:] == j).sum()])
        g = GaussianMixture(2, n_init=10, random_state=s).fit_predict(X); q = np.bincount(g[360:]).argmax(); other.append([*far, *gm, (g[:360] == q).sum(), (g[360:] == q).sum()])
        if s == 0: F['uneven'] = [r3(X, 2), (k == j).astype(int).tolist()]
    R['two long groups: wrong with k-means; DBSCAN: left out, wrong, groups found, more than two'] = ms(long); R['360 wide and 40 tight: taken from the wide one, own'] = ms(uneven)
    R['long pair, wrong: DBSCAN radius 1.5, 2; mixture as it comes, with k-means++ starts; uneven pair, mixture: taken, own'] = ms(other)
    R['drawn'] = dict(long_wrong=float(1 - purity(np.array(F['long'][1]), np.repeat([0, 1], 150))), uneven_taken=int(np.sum(F['uneven'][1][:360])))


def words():
    names = sorted({p for d in PROBLEMS.values() for p in d}); P_ = {k: [] for k in ('counts', 'learned', 'chance', 'pairs by luck: share a group again, share a problem', 'pairs counts', 'pairs learned', 'one start, counts: worst, mean, best', 'again counts', 'again learned', 'flat counts', 'flat learned', 'texts', 'different words', 'wording kept out of training: nearest known text is the same problem; embeddings, counts', 'other methods, counts: average linkage, Ward, spectral', 'other methods, learned')}; el = {'counts': [], 'learned': []}; KK = [2, 4, 6, 8, 10, 14, 20]
    same = lambda c, y: ((c[:, None] == c) & (y[:, None] == y))[np.triu_indices(len(y), 1)].sum() / (c[:, None] == c)[np.triu_indices(len(y), 1)].sum()
    for s in range(5):
        P, y = problem_set(800, s); T = [p['a'] for p in P]; B = bag(encode(T), D); Z = tfidf(B)(B); T2, _ = problem_set(2000, 50 + s); torch.manual_seed(s); m = contrast(*(torch.as_tensor(encode([p[k] for p in T2])) for k in 'ab')); V = m(torch.as_tensor(encode(T))).detach().numpy().astype(float); r = np.random.default_rng(s); P_['texts'].append(len(set(T)))
        P_['pairs by luck: share a group again, share a problem'].append([same(r.integers(0, 8, 800), r.integers(0, 8, 800)), (np.bincount(y) * (np.bincount(y) - 1)).sum() / 800 / 799])
        P_['chance'].append(np.mean([purity(r.integers(0, 8, 800), y) for _ in range(20)]))
        for nm, U in (('counts', Z), ('learned', V)):
            fit = [KMeans(k, n_init=10, random_state=s).fit(U) for k in KK]; el[nm].append([[purity(f.labels_, y), f.inertia_ / 800] for f in fit]); c = fit[3].labels_; P_[nm].append(purity(c, y)); P_['pairs ' + nm].append(same(c, y)); P_['again ' + nm].append(np.mean([same(KMeans(8, n_init=10, random_state=100 + i).fit(U).labels_, c) for i in range(4)])); p = PCA(2).fit(U); P_['flat ' + nm].append(p.explained_variance_ratio_.sum())
            P_['other methods, counts: average linkage, Ward, spectral' if nm == 'counts' else 'other methods, learned'].append([purity(q.fit_predict(U), y) for q in (AgglomerativeClustering(8, linkage='average'), AgglomerativeClustering(8), SpectralClustering(8, random_state=s, assign_labels='kmeans'))])
            if nm == 'counts': o = [purity(KMeans(8, n_init=1, random_state=i).fit(U).labels_, y) for i in range(20)]; P_['one start, counts: worst, mean, best'].append([min(o), np.mean(o), max(o)])
            if s == 0:
                Q = p.transform(U); u, ix, ct = np.unique(T, return_index=True, return_counts=True); F['flat ' + nm] = [[*r3(Q[i], 3), int(y[i]), int(n)] for i, n in zip(ix, ct)]
                R['groups at seed 0, ' + nm] = [{names[k]: int(n) for k, n in enumerate(np.bincount(y[c == j], minlength=8)) if n} for j in range(8)]; R['flat view at seed 0, ' + nm] = p.explained_variance_ratio_.tolist()
        for h in range(4):                                  # one of the four wordings of every problem kept out of the encoder's training
            ok = [(i, j) for i in range(4) for j in range(4) if i != j and h not in (i, j)]; T3, _ = problem_set(2000, 50 + s, ok); torch.manual_seed(s); n = contrast(*(torch.as_tensor(encode([p[k] for p in T3])) for k in 'ab')); (Q, yq), (K, yk) = problem_set(800, s, [(h, h)]), problem_set(800, s, ok); q, k_ = (encode([p['a'] for p in A]) for A in (Q, K)); t = tfidf(bag(k_, D))
            P_['wording kept out of training: nearest known text is the same problem; embeddings, counts'].append([(yk[NearestNeighbors(n_neighbors=1).fit(b).kneighbors(a)[1][:, 0]] == yq).mean() for a, b in ([n(torch.as_tensor(v)).detach().numpy() for v in (q, k_)], [t(bag(v, D)) for v in (q, k_)])])
        P_['different words'].append(len(set(' '.join(T).split())))
        if s == 0:
            json.dump(dict(texts=T, kind=y.tolist(), vectors=np.round(V, 3).tolist()), open(os.path.join(H, 'data/texts.json'), 'w'), separators=(',', ':'))
            tx = [(t.replace('{x}', 'lamp'), p) for d in PROBLEMS.values() for p, w in d.items() for t in w]; A = bag(encode([t for t, _ in tx]), D); E = m(torch.as_tensor(encode([t for t, _ in tx]))).detach().numpy().astype(float); hit = [0, 0]; out = {}
            for i, (t, p) in enumerate(tx):
                for w, U in enumerate((A, E)): d = ((U - U[i]) ** 2).sum(1); d[i] = 1e9; n = np.flatnonzero(d < d.min() + 1e-6); hit[w] += np.mean([tx[j][1] == p for j in n]); out.setdefault(t, []).append([[tx[j][0] for j in n], round(float(d.min()), 3)])
            R['32 wordings: nearest is the same problem (ties shared)'] = hit; R['nearest text: counts, learned'] = out; ix = {t: i for i, (t, _) in enumerate(tx)}; d = lambda U, a, b: float(((U[ix[a]] - U[ix[b]]) ** 2).sum()); R['i paid twice'] = {b: [d(A, 'i paid twice', b), round(d(E, 'i paid twice', b), 3)] for b in ('you took the money two times', 'i cannot log in')}
    R['words'] = {k: ms(v) for k, v in P_.items()}; R['words, by k'] = dict(k=KK, **{n: ms(v) for n, v in el.items()}); F['kinds'] = names; F['wordings'] = [[p, w] for d in PROBLEMS.values() for p, w in d.items()]; F['KK'] = KK; F['elbow'] = {n: r3(np.mean(v, 0)[:, 1], 4) for n, v in el.items()}


def maps():
    kept = lambda A, M, k=10: np.mean([len(set(p) & set(q)) / k for p, q in zip(*(NearestNeighbors(n_neighbors=k).fit(U).kneighbors(None, return_distance=False) for U in (A, M)))]); sp = lambda P: float(np.sqrt(((P - P.mean(0)) ** 2).sum(1).mean())); O = {k: [] for k in ('size: true, t-SNE, UMAP', 'distance: true, t-SNE, UMAP', 'kept noise: flat, t-SNE, UMAP', 'kept inbox: flat, t-SNE, UMAP', 'noise, how clumped (1 = scattered at random): t-SNE 5, 30, UMAP 5, 15')}; sc = lambda M: float(NearestNeighbors(n_neighbors=1).fit(M).kneighbors(None)[0].mean() / (.5 * np.sqrt(ConvexHull(M).volume / len(M))))
    for s in range(10):
        r = np.random.default_rng([6, s]); n = lambda k: r.normal(size=(k, 20)); fit = lambda X, p=30: TSNE(2, perplexity=p, random_state=s).fit_transform(X); um = lambda X, k=15: UMAP(n_neighbors=k, random_state=s, n_jobs=1).fit_transform(X)
        B = n(100) * 10; B[:, 0] += 100; X = np.r_[n(100), B]; M = fit(X); O['size: true, t-SNE, UMAP'].append([sp(P[100:]) / sp(P[:100]) for P in (X, M, um(X))]); a = (X, M)
        X = n(300); X[100:200, 0] += 15; X[200:, 0] += 90; M = fit(X); c = lambda P: [P[i * 100:i * 100 + 100].mean(0) for i in range(3)]; g = lambda P: float(np.linalg.norm(c(P)[2] - c(P)[1]) / np.linalg.norm(c(P)[1] - c(P)[0])); O['distance: true, t-SNE, UMAP'].append([g(X), g(M), g(um(X))]); b = (X, M)
        X = n(300); M = fit(X, 5); O['kept noise: flat, t-SNE, UMAP'].append([kept(X, PCA(2).fit_transform(X)), kept(X, M), kept(X, um(X, 5))]); q = (X, M); O['noise, how clumped (1 = scattered at random): t-SNE 5, 30, UMAP 5, 15'].append([sc(P) for P in (M, fit(X), um(X, 5), um(X))])
        Z = StandardScaler().fit_transform(make_inbox(1000, seed=s)['X']); O['kept inbox: flat, t-SNE, UMAP'].append([kept(Z, PCA(2).fit_transform(Z)), kept(Z, fit(Z)), kept(Z, um(Z))])
        if s == 0: F['maps'] = {k: [r3(PCA(2).fit_transform(X), 1), r3(M, 1)] for k, (X, M) in (('size', a), ('dist', b), ('noise', q))}; R['maps drawn'] = {'spread': [sp(a[0][:100]), sp(a[0][100:]), sp(a[1][:100]), sp(a[1][100:])], 'gap ratio': [g(b[0]), g(b[1])], 'gaps in the map': [float(np.linalg.norm(c(b[1])[i] - c(b[1])[j])) for i, j in ((0, 1), (1, 2), (0, 2))]}
    R['maps'] = {k: dict(**ms(v), lowest=np.min(v, 0).tolist(), highest=np.max(v, 0).tolist()) for k, v in O.items()}


def cuts_by_hand():
    def need(P, x):
        if len(P) == 1: return 0
        return 1 + sum((P[i + 1] - P[i]) / (P[-1] - P[0]) * need(P[:i + 1] if x <= P[i] else P[i + 1:], x) for i in range(len(P) - 1))
    R['five lengths: average number of random cuts until alone'] = {str(x): need((10, 12, 14, 15, 150), x) for x in (10, 12, 14, 15, 150)}
    W = [w for d in PROBLEMS.values() for w in d.values()]; bare = lambda t: t.replace('{x}', '').split(); o = []
    for h in range(4): known = {a for w in W for i, t in enumerate(w) if i != h for a in bare(t)}; left = [a for w in W for a in bare(w[h])]; o.append(np.mean([a not in known for a in left]))
    R['share of words in the wordings left out that the other three never use'] = o


def many():
    o = {}
    for d in (2, 16, 1000): r = np.random.default_rng([63, d]); X, q = r.normal(size=(6000, d)), r.normal(size=(200, d)); v = np.sqrt((q ** 2).sum(1)[:, None] + (X ** 2).sum(1) - 2 * q @ X.T); o[str(d)] = float(np.median(v.max(1) / v.min(1)))
    R['6,000 random points: farthest over nearest, by number of clues'] = o


def strange():
    S = np.array(list(STRANGE.values()), float); c = 2 * (np.log(255) + .5772156649) - 2 * 255 / 256; cuts = lambda f, A: -np.log2(-f.score_samples(A)) * c; O = {k: [] for k in ('distance to the 5th nearest: median, largest, spam, odd', 'cuts: median, fewest, spam, odd', 'share farther than odd', 'share with fewer cuts than odd', 'share cut off sooner than the odd one: six clues, six with log of age, age and earlier, the same with log of age; largest age', 'guessing earlier messages: spam off, odd off, largest of all', 'opened today, 12 or more earlier, both, day 0 or 1 and 10 or more', 'odd one: error in guessing each clue from the other five, over the largest ordinary error')}
    for s in range(5):
        X = make_inbox(seed=s)['X']; Z = StandardScaler().fit(X); nn = NearestNeighbors(n_neighbors=5).fit(Z.transform(X)); d = nn.kneighbors(None)[0][:, 4]; q = nn.kneighbors(Z.transform(S))[0][:, 4]; O['distance to the 5th nearest: median, largest, spam, odd'].append([np.median(d), d.max(), *q]); O['share farther than odd'].append((d > q[1]).mean())
        f = IsolationForest(random_state=s).fit(X); a, b = cuts(f, X), cuts(f, S); O['cuts: median, fewest, spam, odd'].append([np.median(a), a.min(), *b]); O['share with fewer cuts than odd'].append((a < b[1]).mean())
        L = X.copy(); T = S.copy(); L[:, 3], T[:, 3] = np.log1p(X[:, 3]), np.log1p(S[:, 3]); v = []
        for A, B in ((X, S), (L, T), (X[:, [3, 5]], S[:, [3, 5]]), (L[:, [3, 5]], T[:, [3, 5]])): w = IsolationForest(random_state=s).fit(A); v.append((w.score_samples(A) < w.score_samples(B[1:])).mean())
        O['share cut off sooner than the odd one: six clues, six with log of age, age and earlier, the same with log of age; largest age'].append([*v, X[:, 3].max()])
        g = RandomForestRegressor(100, min_samples_leaf=5, oob_score=True, random_state=0, n_jobs=4).fit(X[:, :5], X[:, 5]); O['guessing earlier messages: spam off, odd off, largest of all'].append([*np.abs(S[:, 5] - g.predict(S[:, :5])), np.abs(X[:, 5] - g.oob_prediction_).max()])
        v = []
        for j in range(6): k = [i for i in range(6) if i != j]; g = RandomForestRegressor(100, min_samples_leaf=5, oob_score=True, random_state=0, n_jobs=4).fit(X[:, k], X[:, j]); v.append(float(abs(S[1, j] - g.predict(S[1:, k])[0]) / np.abs(X[:, j] - g.oob_prediction_).max()))
        O['odd one: error in guessing each clue from the other five, over the largest ordinary error'].append(v)
        if s == 0: R['nearest five of the odd one: account days, earlier'] = X[nn.kneighbors(Z.transform(S[1:]))[1][0]][:, [3, 5]].tolist()
        O['opened today, 12 or more earlier, both, day 0 or 1 and 10 or more'].append([(X[:, 3] < 1).sum(), (X[:, 5] >= 12).sum(), ((X[:, 3] < 1) & (X[:, 5] >= 12)).sum(), ((X[:, 3] < 2) & (X[:, 5] >= 10)).sum()])
        if s == 0: h, e = np.histogram(d, np.arange(0, 9.01, .25)); F['far'] = dict(h=h.tolist(), spam=round(float(q[0]), 2), odd=round(float(q[1]), 2), step=.25); R['strange at seed 0'] = [float(np.median(d)), float(d.max()), *map(float, q)]
    R['strange'] = {k: ms(v) for k, v in O.items()}


def blocks():
    src = open(os.path.join(H, 'build_it.py')).read(); env = {'__name__': 'build_it'}; B = {}
    for k, code in re.findall(r'# --- (\d)\n(.*?)(?=# --- |\Z)', src, flags=re.S):
        out = io.StringIO()
        with contextlib.chdir(os.path.join(H, 'data')), contextlib.redirect_stdout(out): exec(compile(code, 'block ' + k, 'exec'), env)
        B['b' + k] = dict(code=code, out=out.getvalue()); print(out.getvalue())
    json.dump(B, open(os.path.join(H, 'out/blocks.json'), 'w'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    os.makedirs(os.path.join(H, 'out'), exist_ok=True)
    for f in (eight, neighbours, fails, words, maps, cuts_by_hand, many, strange): f()
    if os.path.exists(os.path.join(H, 'build_it.py')): blocks()
    F.update(best=round(100 - 100 * R['clue sets: right on urgent, minutes off']['best possible']['mean'][0], 2), dir=[abs(round(v, 4)) for v in R['eight']['spread']['direction']])
    json.dump(R, open(os.path.join(H, 'out/numbers.json'), 'w'), indent=1, ensure_ascii=False, default=float)
    open(os.path.join(H, 'parts/22_js_wl_data.js'), 'w').write('// written by src/compute.py; do not edit by hand. Curves, shares and points of the Reading tab\'s figures.\nwindow.WLD=' + json.dumps(F, separators=(',', ':')) + ';\n')
