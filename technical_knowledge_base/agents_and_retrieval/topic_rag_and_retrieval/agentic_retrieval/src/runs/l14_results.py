"""All numbers of the lesson from the saved runs: out/results.json. Usage: l14_results.py [reader ...]  (default: what is there). 10,000 redraws, 95%. Questions that share a marked paragraph, and claims that cite the same abstract, are drawn as one group; the questions on code singly (one per file)."""
import json, os, re, sys, string, statistics as st, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.expanduser('~/kb_data/rag/l14'); sys.path.insert(0, H + '/../../../src/world'); sys.dont_write_bytecode = True
import ragw as W
def load(r, t, a):
    f = f'{B}/gen/{r}.{t}.{a}.json'; return json.load(open(f)) if os.path.exists(f) and os.path.getsize(f) else None
Q = json.load(open(B + '/hotpot_questions.json'))['count']; typ = {q['id']: q['type'] for q in Q}; gold = {q['id']: q['answer'] for q in Q}; T = {}
for l in open(B + '/hotpot_library.jsonl'): d = json.loads(l); T[d.get('id', d.get('title'))] = d
norm = lambda s: ' '.join(re.sub(r'\b(a|an|the)\b', ' ', ''.join(c if c not in string.punctuation else ' ' for c in s.lower())).split()); r1 = lambda x: round(float(x), 1)
STOP = set('of in on at to for and or by with from who what when where which is was were are be been did does do his her its their he she it they as that this than also has have had not no one two first name full birth date born year'.split())
def rng(d, groups=None, n=10000):
    d = np.asarray(d, float); g = np.arange(len(d)) if groups is None else np.unique(groups, return_inverse=True)[1]; k = g.max() + 1; s = np.bincount(g, d, k); c = np.bincount(g, minlength=k); R = np.random.default_rng(0); I = R.integers(0, k, (n, k)); m = s[I].sum(1) / c[I].sum(1); return [r1(100 * d.mean()), r1(100 * np.quantile(m, .025)), r1(100 * np.quantile(m, .975))]
def summary(R): n = len(R); return {'n': n, 'right': sum(x['right'] for x in R), 'em': sum(x['em'] for x in R), 'f1': round(100 * st.mean(x['f1'] for x in R), 1), 'both': sum(x['both'] for x in R), 'searches': round(st.mean(len(x['found']) for x in R), 2), 'passages': round(st.mean(sum(len(f['ids']) for f in x['found']) for x in R), 1), 'different passages': round(st.mean(len({i for f in x['found'] for i in f['ids']}) for x in R), 1), 'read': round(st.mean(sum(c['read'] for c in x['calls']) for x in R)), 'written': round(st.mean(sum(c['written'] for c in x['calls']) for x in R)), 'no answer': sum(x['answer'] is None for x in R), 'right, loose': sum(x['loose'] for x in R)}
def paired(a, b, key): a, b = {x['id']: x for x in a}, {x['id']: x for x in b}; d = [int(a[i][key]) - int(b[i][key]) for i in a]; return {'range': rng(d, [LINK.get(i, i) for i in a]), 'won': d.count(1), 'lost': d.count(-1)}
def linked(qs):
    up = {}
    def top(x):
        while up.setdefault(x, x) != x: x = up[x]
        return x
    for q in qs:
        for p in q['gold']: up[top(('p', p))] = top(('q', q['id']))
    return {q['id']: str(top(('q', q['id']))) for q in qs}
LINK = linked(Q)
def steps(R):
    o = {k: 0 for k in ('never searched', 'stopped with one missing', 'asked twice', 'went on after both', 'reached the limit')}; lost = {k: 0 for k in ('never searched', 'a passage never came', 'both came, answer wrong')}; second = {'has one': 0, 'word only from the results': 0, 'both found after': 0}; n = {}
    for x in R:
        f = x['found']; g = next(q for q in Q if q['id'] == x['id']); gold = set(g['gold']); n[len(f)] = n.get(len(f), 0) + 1; seen = set(); when = None
        for j, s in enumerate(f):
            seen |= set(s['ids'])
            if when is None and gold <= seen: when = j
        o['never searched'] += not f; o['stopped with one missing'] += bool(f) and len(f) < 5 and when is None; qs = [norm(s['query']) for s in f]; sets = [tuple(sorted(s['ids'])) for s in f]; o['asked twice'] += len(set(qs)) < len(qs) or len(set(sets)) < len(sets); o['went on after both'] += when is not None and when < len(f) - 1; o['reached the limit'] += len(f) == 5
        if not x['loose']: lost['never searched' if not f else 'both came, answer wrong' if when is not None else 'a passage never came'] += 1
        if len(f) > 1:
            second['has one'] += 1; new = set(qs[1].split()) - set(norm(g['question']).split()) - STOP; res = set(norm(' '.join(json.dumps(T[i], ensure_ascii=False) for i in f[0]['ids'])).split()); second['word only from the results'] += bool(new & res); second['both found after'] += gold <= set(f[0]['ids']) | set(f[1]['ids']) and not gold <= set(f[0]['ids'])
    ids = lambda x, k=None: {i for f in x['found'][:k] for i in f['ids']}; G = {q['id']: set(q['gold']) for q in Q}; ans = {q['id']: q['answer'] for q in Q}; early = [x for x in R if x['found'] and x['loose'] and len(x['found']) < 5 and not G[x['id']] <= ids(x)]
    after = {'both after the first query': sum(G[x['id']] <= ids(x, 1) for x in R), 'both after the second': sum(G[x['id']] <= ids(x, 2) for x in R), 'stopped early and right': len(early), 'of these, the answer stands in a passage': sum(f" {norm(ans[x['id']])} " in f" {norm(' '.join(json.dumps(T[i], ensure_ascii=False) for f in x['found'] for i in f['ids']))} " for x in early)}
    return {'right outside the tags': sum(x['loose'] and not x['right'] for x in R), 'after': after, 'searches': dict(sorted(n.items())), 'counts': o, 'wrong': sum(lost.values()), 'where lost': lost, 'second query': second, 'right without both': sum(x['loose'] and not x['both'] for x in R)}
# ---- the answer form read more loosely (PLAN.md, second change): the same for every arm
exec(re.search(r'def norm.*?(?=\n# ---- prompts)', open(H + '/run.py').read(), re.S)[0].replace('def norm(', 'def norm_(').replace('norm(p', 'norm_(p').replace('norm(g', 'norm_(g'), {'re': re, 'string': string, 'collections': __import__('collections')}, _l := {}); _l['judge'].__globals__.update(_l)
def verdict(x):
    if x['answer'] is not None: return x['verdict']
    l = (x['messages'][-1].get('content') or '').strip().lower().split('\n')[-1]; w = re.findall('supported|contradicted|unable', l); return {'supported': 'SUPPORT', 'contradicted': 'CONTRADICT', 'unable': 'NEI'}[w[-1]] if w else 'OTHER'
def groups(s):
    up = {}
    def top(x):
        while up.setdefault(x, x) != x: x = up[x]
        return x
    for q in s.test:
        for d in s.rel[q]: up[top('d' + d)] = top('q' + q)
    return {q: top('q' + q) for q in s.test}
if __name__ == '__main__':
    out = {}; readers = sys.argv[1:] or ['7b', '4b']
    for r in readers:
        A = {a: load(r, 'count', a) for a in ('memory', 'one3', 'loop', 'same', 'one6', 'one15', 'loop1', 'loop2', 'loop3')}; A |= {a: load(r, 'count', a) for a in ('loop-B', 'loop-C', 'same-B', 'same-C')}; A = {a: v for a, v in A.items() if v}; o = out[r] = {}
        if 'loop' not in A: continue
        for v in A.values():
            for x in v: x['loose'] = _l['judge'](_l['loose'](x['messages']), gold[x['id']])['right']
        for t in ('bridge', 'comparison'):
            S = {a: [x for x in v if typ[x['id']] == t] for a, v in A.items()}; o[t] = {'arms': {a: summary(v) for a, v in S.items()}, 'steps': steps(S['loop']), 'paired': {f'loop minus {b}, {k}': paired(S['loop'], S[b], k) for b in S if b != 'loop' for k in ('right', 'both')}}
            if 'one6' in S: o[t]['paired'] |= {f'{a} minus {b}, {k}': paired(S[a], S[b], k) for a, b in (('one6', 'one3'), ('one15', 'one3'), ('same', 'one3')) for k in ('right', 'both')}
            if 'one15' in S: d15 = {x['id']: x for x in S['one15']}; o[t]['loop against one15 by who had both'] = {n: [len(P), sum(x['loose'] for x, _ in P), sum(y['loose'] for _, y in P)] for n, k in (('both', (1, 1)), ('only the loop', (1, 0)), ('only one15', (0, 1)), ('neither', (0, 0))) for P in [[(x, d15[x['id']]) for x in S['loop'] if (bool(x['both']), bool(d15[x['id']]['both'])) == (bool(k[0]), bool(k[1]))]]}
            if 'one15' in S: P = [x for x in S['loop'] if d15[x['id']]['both'] and not x['both']]; o[t]['only one15 had both: loop minus one15'] = rng([int(x['right']) - int(d15[x['id']]['right']) for x in P], [LINK[x['id']] for x in P])
            once = [x for x in S['loop'] if len(x['found']) == 1]; b3 = {x['id']: x['both'] for x in S['one3']}; o[t]['searched once'] = {'runs': len(once), 'both, its own query': sum(x['both'] for x in once), 'both, the question': sum(b3[x['id']] for x in once)}
            for w in 'BC':
                if f'same-{w}' in S: o[t]['steps ' + w] = steps(S['loop-' + w]); o[t]['paired'] |= {f'loop-{w} minus {b}, {k}': paired(S['loop-' + w], S[b], k) for b in ('same-' + w, 'one3', 'one6', 'one15', 'loop') for k in ('right', 'loose', 'both')}
            many = {x['id'] for x in S['loop'] if len(x['found']) > 1}
            if 'same' in S: o[t]['where it searched again'] = {a: [sum(x['right'] for x in S[a] if x['id'] in many), sum(x['both'] for x in S[a] if x['id'] in many), len(many)] for a in ('loop', 'same', 'one3') if a in S}
        C = {a: v for a in ('loop', 'one3', 'loop-C') if (v := load(r, 'claims', a))}
        if 'loop' in C and 'one3' in C:
            s = W.scifact(); lab = {i: s.label(i) for i in s.test}; grp = groups(s); o['claims'] = {}
            for name, ids in (('188', [i for i in s.test if lab[i] != 'NEI']), ('112', [i for i in s.test if lab[i] == 'NEI']), ('300', list(s.test))):
                V = {a: {x['id']: x for x in C[a]} for a in C}; ok = {a: [verdict(V[a][i]) == lab[i] for i in ids] for a in C}; hit = {a: [any(d in s.rel.get(i, {}) for f in V[a][i]['found'] for d in f['ids']) for i in ids] for a in C}
                o['claims'][name] = {'right': {a: sum(ok[a]) for a in C}, 'marked read': {a: sum(hit[a]) for a in C}, 'unable': {a: sum(verdict(V[a][i]) == 'NEI' for i in ids) for a in C}, 'says supported': {a: sum(verdict(V[a][i]) == 'SUPPORT' for i in ids) for a in C}, 'searches': {a: round(st.mean(len(V[a][i]['found']) for i in ids), 2) for a in C}, 'once': sum(len(V['loop'][i]['found']) == 1 for i in ids), 'searched once': {a: sum(verdict(V[a][i]) == 'NEI' for i in ids if len(V['loop'][i]['found']) == 1) for a in C}, **{f'{a} minus one3': rng([int(x) - int(y) for x, y in zip(ok[a], ok['one3'])], [grp[i] for i in ids]) for a in C if a != 'one3'}, 'read': {a: round(st.mean(sum(c['read'] for c in V[a][i]['calls']) for i in ids)) for a in C}}
        K = {a: load(r, 'code', a) for a in ('grep', 'search', 'both')}
        if all(K.values()):
            o['code'] = {}
            for kind, z in (('by name', 'n'), ('in other words', 'w')):
                S = {a: [x for x in K[a] if x['id'].endswith(z)] for a in K}; tools = lambda R: {t: sum(f['tool'] == t for x in R for f in x['found']) for t in ('grep', 'search')}
                o['code'][kind] = {a: {'right': sum(x['right'] for x in v), 'n': len(v), 'uses': round(st.mean(len(x['found']) for x in v), 2), 'read': round(st.mean(sum(c['read'] for c in x['calls']) for x in v)), 'no answer': sum(x['answer'] is None for x in v), 'tools': tools(v)} for a, v in S.items()}
                for a, b in (('grep', 'search'), ('both', 'grep'), ('both', 'search')): p = paired(S[a], S[b], 'right'); o['code'][kind][f'{a} minus {b}'] = p
        bill = {}
        for a in ('loop', 'one3', 'loop-nocache', 'one3-nocache', 'loop-C', 'one3 beside loop-C', 'one15'):
            runs = [f"{B}/gen/bill/{r}.{a.split(' ')[0]}.{i}.json" for i in ((4, 5, 6) if 'beside' in a else (1, 2, 3))]; runs = [json.load(open(f)) for f in runs if os.path.exists(f)]
            if runs: per = [st.median(x['seconds'] for x in q) for q in zip(*runs)]; bill[a] = {'repeats': len(runs), 'median seconds': round(st.median(per), 2), 'mean seconds': round(st.mean(per), 2), 'mean of each repeat': [round(st.mean(x['seconds'] for x in R), 2) for R in runs], 'read': round(st.mean(sum(c['read'] for c in x['calls']) for x in runs[0])), 'written': round(st.mean(sum(c['written'] for c in x['calls']) for x in runs[0])), 'written, mean of the repeats': round(st.mean(sum(c['written'] for c in x['calls']) for R in runs for x in R)), 'searching seconds': round(st.mean(sum(f['seconds'] for f in x['found']) for x in runs[0]), 3), 'searches': round(st.mean(len(x['found']) for x in runs[0]), 2)}
        o['bill'] = bill
    CQ = {q['id']: q['name'].split('.')[-1] for q in json.load(open(B + '/code_questions.json'))}; hold = lambda i, p: bool(re.search(r'(?<!\w)' + re.escape(CQ[i]) + r'(?!\w)', p))
    out['claude'] = {t: {'n': len(v), 'first pattern holds the exact name': sum(bool(x['found']) and hold(x['id'], x['found'][0]['query']) for x in v), 'any pattern holds it': sum(any(hold(x['id'], f['query']) for f in x['found']) for x in v), 'first pattern offers several spellings': sum(bool(x['found']) and bool(re.search(r'\||\*|\?', x['found'][0]['query'].replace('(?i)', ''))) for x in v)} for t in ('grep', 'search') for v in [json.load(open(f'{B}/gen/opus.code.{t}.json'))]}
    json.dump(out, open(H + '/out/results.json', 'w'), indent=1, ensure_ascii=False); print(json.dumps(out, indent=1, ensure_ascii=False) if len(sys.argv) > 1 else 'written')
