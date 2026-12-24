"""Run 3: which tables go into the prompt, when 75 tables of 11 databases lie in one pool. 'prep' (CPU): the ranking; 'run' (server): the answers."""
from common import *
import sqlglot
from sqlglot import exp
def used(x):
    """The tables that the reference reads (names of WITH steps left out)."""
    T = {t.lower(): t for t in tables(x['db'])}; e = sqlglot.parse_one(x['sql'], read='sqlite'); s = {T[t.name.lower()] for t in e.find_all(exp.Table) if t.name.lower() in T}; assert s, x; return sorted(s)
def pool(): return [(d, t) for d in DBS for t in tables(d)]
def text(d, t): return f"{t} in {d}: {', '.join(c for c, _, _ in tables(d)[t]['cols'])}".replace('_', ' ')
KS = (3, 5, 10, 20); PRE = 'Represent this sentence for searching relevant passages: '
def prep():
    import ragw as W
    B = bird(); P = pool(); D = [text(d, t) for d, t in P]; m = W.encoder('bge'); X = W.encode(m, D); Q = W.encode(m, [x['question'] for x in B], W.prefix('bge')); bm = W.BM25(dict(enumerate(D)))
    out = {}
    for x, v in zip(B, Q @ X.T):
        need = [P.index((x['db'], t)) for t in used(x)]; o = [int(i) for i in np.argsort(-v)]; b = [int(i) for i, _ in bm.search(x['question'], 75)]; out[x['id']] = {'need': need, 'bge': o, 'bm25': b}
    json.dump({'pool': P, 'texts': D, 'rank': out}, open(OUT + '/tables_rank.json', 'w'))
    for r in ('bge', 'bm25'):
        for k in (1, 3, 5, 10, 20, 30): print(r, k, sum(set(v['need']) <= set(v[r][:k]) for v in out.values()), 'of', len(out))
    print('needed tables', collections.Counter(len(v['need']) for v in out.values()))
def shown(ids, P):
    g = collections.OrderedDict()
    for i in ids: g.setdefault(P[i][0], []).append(P[i][1])
    return '\n'.join(schema(d, only=t, name_db=True) for d, t in g.items())
def run():
    R = json.load(open(OUT + '/tables_rank.json')); P = [tuple(p) for p in R['pool']]; B = bird(); out = {}
    arms = {'needed': lambda r, d: r['need'], 'own': lambda r, d: [i for i, p in enumerate(P) if p[0] == d], **{f'top{k}': (lambda r, d, k=k: r['bge'][:k]) for k in KS}, 'all': lambda r, d: range(75)}
    ONE = 'The tables belong to different databases. Use tables of one database only.\n\n'
    for a, f in arms.items():
        t = time.time(); r = ask_all([ONE + sql_prompt(x['question'], shown(f(R['rank'][str(x['id'])], x['db']), P), x['note']) for x in B], workers=16 if a == 'all' else 32); out[a] = {x['id']: y for x, y in zip(B, r)}
        print(a, round(time.time() - t), 's; read', np.mean([y['read'] for y in r]).round(), flush=True)
    save('tables', out)
if __name__ == '__main__': {'prep': prep, 'run': run}[sys.argv[1]]()
