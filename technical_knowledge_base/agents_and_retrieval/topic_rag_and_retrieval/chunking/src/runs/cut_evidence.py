"""Section 4: how can cuts every 50 tokens find more questions than keep their evidence whole, and do small chunks find precisely?
Report half, 1,000 tokens read. First, for each blind cut: the questions found among those whose evidence stands whole in its chunks, and among the others.
Then the same questions under two cuts: those whose evidence is whole with cuts every 50 (it is whole with every 200 for all of them too), and all others; 95% range, papers drawn.
Not planned, added after the third review: whole evidence at 50 is shorter evidence, so the two groups are compared only with themselves. Run: python -B cut_evidence.py > cut_evidence.out"""
from chunks import *
P, Q, half, _ = load(); qs = [q for q in Q if q['paper'] in half['report']]
size = [min(sum(P[q['paper']].tokens(a, b) for a, b in s) for s in q['sheets']) for q in qs]
for m in ('bge', 'minilm'):
    W_, F = {}, {}
    for n in (50, 100, 200, 400):
        r = json.load(open(f'{BIG}/rank/{m}/windows-{n}.json'))['rank']; W_[n] = [whole(r[q['id']], q) for q in qs]; F[n] = [bool(found(read(P[q['paper']], r[q['id']], 1000)[0], q)) for q in qs]
        c = lambda v: (sum(f for f, w in zip(F[n], W_[n]) if w == v), sum(w == v for w in W_[n])); print(f'{m:7s} every {n:3d}: evidence whole, found %d of %d; evidence cut, found %d of %d' % (*c(True), *c(False)))
    for name, v in (('whole at 50', True), ('cut at 50', False)):
        i = [k for k, w in enumerate(W_[50]) if w == v]; g = lambda n: [F[n][k] for k in i]
        print(f'{m:7s} the {len(i)} questions with evidence {name}: found {sum(g(50))} with cuts every 50, {sum(g(200))} with every 200; 50 minus 200, per hundred: {paired([qs[k]["paper"] for k in i], g(200), g(50))}; whole at 200 too: {sum(W_[200][k] for k in i)}; evidence, tokens in the middle: {np.median([size[k] for k in i]):.0f}')
