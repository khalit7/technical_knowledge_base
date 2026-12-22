"""HTML rows for the measured tables, from out/*.json; page_text.py puts them where a part says <!--rows:NAME-->."""
import json, os
from decimal import Decimal, ROUND_HALF_UP
H = os.path.dirname(os.path.abspath(__file__))


def J(n):                                                   # the averages again from the ten runs, not from the rounded averages in the file
    d = json.load(open(os.path.join(H, f'out/{n}.json'))); d = d.get('right') or d['share']
    def again(x):
        if 'runs' in x: r = x['runs']; x['mean'] = [sum(c) / len(r) for c in zip(*r)] if isinstance(r[0], list) else sum(r) / len(r)
        else: [again(v) for v in x.values()]
    again(d); return d


pc = lambda v: str((Decimal(str(round(float(v), 6))) * 100).quantize(Decimal('.1'), ROUND_HALF_UP))
row = lambda name, cells, on='': f'<tr{on}><td>{name}</td>' + ''.join(f'<td class="n">{c}</td>' for c in cells) + '</tr>\n'
ON = ' class="on"'
CURE = [('as in the opening', 'as in the puzzle'), ('four times as many passes', 'four times as many passes'), ('eight times as many units', 'eight times as wide'), ('two hidden layers', 'two hidden layers of 128'), ('weight decay: weights pulled towards 0 (lesson 9)', 'weight decay 0.1'), ('dropout: units left out at random (lesson 10)', 'dropout one half')]
AUG = [('as in the opening', 'as in the puzzle'), ('trained on moved photos', 'moved photos'), ('the same, four times as many passes', 'moved photos, four times as many passes')]


def full(d, k):
    return [f'{pc(m)} ({pc(s)})' for m, s in zip(d[k]['mean'], d[k]['sd'])]


WAYS = ('from scratch', 'new last layer', 'everything', 'old last layer kept', 'last layer first')
WNAME = {'from scratch': 'from scratch', 'new last layer': 'new last layer only', 'everything': 'everything, new last layer', 'old last layer kept': 'everything, old last layer kept', 'last layer first': 'new last layer first, then everything'}
STYLE = (('near', 'near'), ('pale', 'between'), ('inverted', 'far'))
raw = lambda n: json.load(open(os.path.join(H, f'out/{n}.json')))
ways = lambda q: {**J(q), **J('keep_' + q)}
asis = lambda q: sum(raw(q)['the old network as it is']['runs']) / 10


def rows(name):
    if name in ('cures', 'augment'):
        C, B = J('cures'), J('main')['conv']['mean']
        out = ''.join(row(a, [pc(C[k]['mean'][1]) + '%', pc(C[k]['mean'][2]) + '%'], ON if 'moved' in k and 'four' in k else '') for a, k in (CURE if name == 'cures' else AUG))
        return out + (row('network B, for comparison', [pc(B[4]) + '%', pc(B[7]) + '%']) if name == 'augment' else '')
    if name == 'photos':
        P = J('photos'); f = lambda k, n: pc(P[k][n]['mean'][0]) + '%' if n in P[k] else 'not run'
        return ''.join(row(f'{int(n):,}', [f('conv', n), f('dense', n)]) for n in P['dense'])
    T = dict(a_main='main', a_halves='halves', a_cures='cures', a_depth='depth')
    if name in T:
        d = J(T[name]); return ''.join(row(LABEL.get(k, k), full(d, k)) for k in d)
    if name == 'a_photos':
        P = J('photos'); return ''.join(row(f'{int(n):,}', [f'{pc(P[k][n]["mean"][j])} ({pc(P[k][n]["sd"][j])})' if n in P[k] else 'not run' for k in ('conv', 'dense') for j in (0, 1)]) for n in P['dense'])
    if name in ('shop40', 'shop', 'a_shop'):               # section 7's closed box; Advanced: with spreads and the fourth way
        out = ''; W = WAYS if name == 'a_shop' else WAYS[:4]
        for q, lab in STYLE:
            S = ways(q)
            for n in {'shop40': ('40',), 'shop': ('20', '40', '100', '400'), 'a_shop': ('20', '40', '100', '400')}[name]:
                out += f'<tr><td>{lab}</td>' + (f'<td class="n">{pc(asis(q))}%</td>' if name == 'shop40' else f'<td class="n">{n}</td>') + ''.join(f'<td class="n">{pc(S[k][n]["mean"])}{"%" if name != "a_shop" else " (" + pc(S[k][n]["sd"]) + ")"}</td>' for k in W) + '</tr>\n'
        return out
    if name == 'a_set':
        out = ''
        for q, lab in STYLE:
            C = {**raw(q)['chosen'], **raw('keep_' + q)['chosen']}
            for k in WAYS: out += row(f'{lab}: {WNAME[k]}', [f'{C[k][n][0]:g} / {C[k][n][1]:,}' for n in ('20', '40', '100', '400')])
        return out
    if name in ('a_arms', 'a_more'):
        d = J(name[2:]); return ''.join(row(LABEL.get(k, k), full(d, k)) for k in d)
    raise KeyError(name)


LABEL = {'one layer of 5 x 5': 'one layer of 47 filters of 5 × 5 (1,270)', 'conv': 'network B', 'conv, no pooling': 'network B without pooling', 'dense': 'network A', 'dense, small': 'network A with 5 hidden units', 'as in the puzzle': 'network A as in the opening', 'one layer of 8': 'one layer of 8 filters (89 numbers)', 'one layer of 115': 'one layer of 115 filters (1,266)', 'two layers': 'two layers, network B (1,265)', 'three layers': 'three layers of 8 filters (1,257)'}
if __name__ == '__main__':
    import sys
    for n in sys.argv[1:]: print(n + '\n' + rows(n))
