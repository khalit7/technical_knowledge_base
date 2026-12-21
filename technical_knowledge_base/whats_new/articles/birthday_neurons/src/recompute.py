"""Derive every number this page draws from the post's own figure data, and write inputs/derived.json.

  python3 -I src/recompute.py <dir>      (<dir> holds the post's files, fetched into scratch, never into the repo:
                                          data/fame-lines.json, data/sufficiency.json, data/other-models.json, cloud/6-0.json)

The post's figures load their data from https://transformer-circuits.pub/2026/birthyears/data/<figure>.json (Figure 1:
fame-lines; footnote 8: sufficiency; Figure 8: other-models; Figure 5: cloud/6-0.json is Giorgos Skrekis, the person the
figure opens on). The files carry no licence, so they stay in scratch; the repo keeps only the numbers below, plus each
file's sha256 so a later fetch can be compared. Nothing here runs a model: it reads curves the authors measured.

What it derives:
  fame    the seven fame levels of Figure 1 (birth year): people known, the share recovered by k neurons added back
          (Figure 1) and damaged by k neurons removed (footnote 8), and the neurons each level needs to recover half,
          interpolated linearly in log k where the line first reaches 50% (the rule in the post's methods.md)
  facts   the same "neurons for half" for Figure 1's nine other dropdown facts, famous and obscure ends (methods.md
          prints the post's own values as `halves`; we keep those)
  cloud   Skrekis's top 300 neurons: their summed push on each of the 100 years of his century after k neurons, at the
          animation's steps, with the rank of 1945 and the share of damage undone at each k
  models  Figure 8: neurons for half of famous and of obscure people in each model, and the one-neuron share for famous
"""
import hashlib, json, math, os, sys

D = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
FILES = ['data/fame-lines.json', 'data/sufficiency.json', 'data/other-models.json', 'cloud/6-0.json']
J = {f: json.load(open(os.path.join(D, f), encoding='utf-8')) for f in FILES}
sha = {f: hashlib.sha256(open(os.path.join(D, f), 'rb').read()).hexdigest() for f in FILES}
LABELS = ['100+', '55-99', '36-54', '20-35', '10-19', '5-9', '1-4']  # wiki pages (sitelinks), the post's util.js fame levels


def half(ks, r):
    """neurons where the line first reaches 50%, linear in log k (methods.md, Footnotes 4 and 5)"""
    for i, v in enumerate(r):
        if v >= .5:
            if i == 0: return ks[0]
            a, c = math.log(ks[i - 1]), math.log(ks[i])
            return math.exp(a + (c - a) * (.5 - r[i - 1]) / (r[i] - r[i - 1]))
    return None


def sig2(x):
    if x is None: return None
    if x < 10: return round(x, 1)
    return int(float('%.2g' % x))


fl = J['data/fame-lines.json']['facts']
by = fl[0]
suf = J['data/sufficiency.json']
assert suf['sufficient'][0] == by['bins'][0]['recovered'][:20]  # the two files carry the same Figure 1 lines
fame = []
for i, b in enumerate(by['bins']):
    h = half(by['ks'], b['recovered']); hn = half(suf['ks'], suf['necessary'][i])
    fame.append({'label': LABELS[i], 'known': b['nKnown'], 'one': round(b['recovered'][0], 5), 'half': round(h, 1) if h < 10 else round(h),
                 'nec_half': round(hn), 'nec_one': round(suf['necessary'][i][0], 4),
                 'rec': [round(v, 4) for v in b['recovered']], 'nec': [round(v, 4) for v in suf['necessary'][i]]})
facts = [{'name': f['name'].replace('\u2019', "'"), 'known': sum(b['nKnown'] for b in f['bins']),
          'famous': round(f['halves'][0], 1) if f.get('halves') else fame[0]['half'], 'obscure': round(f['halves'][1]) if f.get('halves') else fame[-1]['half'],
          'one_famous': round(f['bins'][0]['recovered'][0], 3)} for f in fl]

c = J['cloud/6-0.json']
e = c['year'] % 100
steps = [1, 10, 50, 100, 171, 200, 300]
cloud = {'name': c['name'], 'job': c['job'], 'year': c['year'], 'top': c['neurons'][0]['id'], 'steps': []}
tot = [0] * 100
cum = []
for n in c['neurons']:
    tot = [a + b for a, b in zip(tot, n['push'])]
    cum.append(tot)
stays = 1 + max(k for k in range(len(cum)) if max(range(100), key=lambda i: cum[k][i]) != e) + 1
for k in steps:
    t = cum[k - 1]
    order = sorted(range(100), key=lambda i: -t[i])
    cloud['steps'].append({'k': k, 'tot': t, 'rank': order.index(e) + 1, 'lead': 1900 + order[0] if c['year'] >= 1900 else None,
                           'ratio': round(t[e] / max(t[i] for i in range(100) if i != e), 2), 'rec': c['recovered'][k - 1]})
cloud['stays_top_from'] = stays

models = []
for m in J['data/other-models.json']['models']:
    L = m['lines']
    models.append({'name': m['name'], 'layers': '%d-%d of %d' % (L['first'], L['last'], m['nLayers']) if L['first'] != L['last'] else 'just %d, of %d' % (L['first'], m['nLayers']),
                   'famous': sig2(half(L['ks'], L['bins'][0]['recovered'])), 'obscure': sig2(half(L['ks'], L['bins'][-1]['recovered'])),
                   'one': round(L['bins'][0]['recovered'][0], 3)})

# methods.md, "Not in the post: How much the choices matter" (transcribed as printed: famous people recovered by one
# neuron, in %, as [lo, hi]; neurons for half of obscure people, as printed). The rows from "Freeze" down used 5,000 obscure people.
choices = [['Figure 1 as published', [54, 54], '150'], ['Undo 50% of the damage', [74, 74], '44'], ['Undo 90% of the damage', [38, 38], '320'],
           ['Ultra must complete the year', [71, 71], '76'], ['Last digit only the top guess', [83, 83], '4'],
           ['Freeze the stream norms', [29, 29], '250'], ['Freeze Mamba\'s norms too', [7, 7], '480'],
           ['Others patched from a made-up name', [33, 33], '510'], ['Others patched from a real person', [1, 1], 'over 1,000'],
           ['Also zero the shared experts', [58, 58], '130'], ['Layers 32-44', [39, 39], '230'], ['Layers 34-47', [0, 0], '310'],
           ['Rank at the second digit', [47, 47], '130'], ['Six other prompt wordings', [37, 56], '120-410'],
           ['Rank active neurons at random', [0, 0], '31,000'], ['Rank by activation times gradient', [61, 61], '8']]
out = {'_doc': 'Derived by src/recompute.py from the post\'s figure data (fetched 21 December 2026); sha256 of each input below.',
       'sha256': sha, 'ks': by['ks'], 'ks_nec': suf['ks'], 'fame': fame, 'facts': facts, 'cloud': cloud, 'models': models, 'choices': choices}
json.dump(out, open(os.path.join(HERE, 'inputs', 'derived.json'), 'w', encoding='utf-8'), separators=(',', ':'), ensure_ascii=False)
print('known', sum(f['known'] for f in fame), 'halves', [f['half'] for f in fame], 'one', [f['one'] for f in fame])
print('cloud', [(s['k'], s['rank'], s['ratio'], s['rec']) for s in cloud['steps']], 'stays top from', stays)
print('models', [(m['name'], m['famous'], m['obscure'], m['one']) for m in models])
