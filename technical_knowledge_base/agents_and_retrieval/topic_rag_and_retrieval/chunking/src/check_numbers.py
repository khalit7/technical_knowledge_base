"""Compare the page's numbers with the recorded runs. Usage (from anywhere): python3 -B check_numbers.py
Every phrase is formatted from runs/out/*.json and must be in the built page's text."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); L = lambda n: json.load(open(f'{H}/runs/out/{n}.json')); S, X = L('score'), L('example'); T, D, C = S['table'], S['diffs'], S['cuts']
s = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', open(f'{H}/../index.html').read(), flags=re.S)
s = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).replace('−', '-'); s = re.sub(r' ([.,;:)])', r'\1', s); bad = n = 0
def has(*ps):
    global bad, n
    for p in ps:
        n += 1
        if re.sub(r'\s+', ' ', p) not in s: bad += 1; print('NOT ON PAGE:', p)
r = lambda k, w='at 1000': T[k]['report'][w]
def d(k, h='report'): v = D[k]['at 1000'][h]; return f'{v[0]:+.1f} ({v[1]:.1f} to {v[2]:.1f})'
has(f"{X['tokens']:,} tokens", f"token {X['sentence_at'][0]:,}", f"{S['tokens']['median']:,} tokens in the middle", 'the longest 23,244', f"{S['questions']['report']} questions", f"{S['questions']['choose']} questions", '753', '1,601 answers in all', '937', '403', '212')
for k in (50, 100, 200, 400): w = f'windows-{k}'; has(f"{k} tokens {r('bge: ' + w, 'whole')}", f"{k} tokens {X['bge'][w]['cosine']:.3f}")
has(f"from {r('bge: windows-50', 'first 5')} to {r('bge: windows-400', 'first 5')} questions", f"finds {T['none: from the start']['report']['at 1000']} of 381")
for k in (50, 100, 400): has(' '.join([str(k)] + [x for m in ('bge', 'minilm') for x in (str(r(f'{m}: windows-{k}')), d(f'{m}: windows-200 -> windows-{k}'))]))
has(*(f"bge-small {x}{r(f'bge: {k}')}, MiniLM {r(f'minilm: {k}')}, BM25 {r(f'bm25: {k}')}" for k, x in (('windows-136', 'finds '), ('sentences-200', ''))), f"give {C['own-200']['tokens'] / C['own-200']['pieces']:.0f} tokens on average, the blind cut {C['windows-200']['tokens'] / C['windows-200']['pieces']:.0f}", d('bm25: windows-200 -> windows-200-over100'))
j = lambda m: '{:+.1f}, {:.1f} to {:.1f}'.format(*D[f'{m}: windows-200 -> windows-200-over100 once']['at 1000']['report']); has(f"MiniLM ({j('minilm')}) and BM25 ({j('bm25')})")
for m, a in (('bge', 'bge-small'), ('minilm', 'MiniLM'), ('bm25', 'BM25')): has(f"{a} {r(m + ': windows-200')} {r(m + ': own-200')} {d(m + ': windows-200 -> own-200')}")
has(f"{r('bge: own-200', 'whole')} of 381 questions keep")
for o, a in ((None, 'none'), (50, '50'), (100, '100')): k = 'windows-200' + (f'-over{o}' if o else ''); has(f"{a} {C[k]['tokens'] / 1e6:.2f} million {r('bge: ' + k, 'whole')} {r('bge: ' + k)}")
has(d('bge: windows-200 -> windows-200-over100').replace(' (', ' per hundred (', 1), f"find {r('bge: windows-200-over100 once')} questions: {d('bge: windows-200 -> windows-200-over100 once')}")
for a, b, k in (('chunks of 200', 'the same chunk', 'own-200'), ('sentences', 'their paragraph', 'sentence > paragraph'), ('chunks of 200', 'their whole section', 'own-200 > section')): has(f"{a} {b} {r('bge: ' + k, 'first 5')} {r('bge: ' + k, 'tokens in 5'):,} {r('bge: ' + k)}")
has(d('bge: own-200 -> own-200 > section').replace(' (', ' per hundred (', 1), d('bge: own-200 -> sentence > paragraph').lstrip('+'))
W = L('wren'); G = X['late']; z = lambda v: v.replace('+0.0', '0.0')
v = lambda k: (lambda x: 'better' if x[1] > 0 else 'worse' if x[2] < 0 else 'cannot tell')(D[k]['at 1000']['report'])
O = {'own-200': 'own breaks up to 200', 'own-100': 'own breaks up to 100', 'windows-200': 'every 200 tokens', 'sentence': 'single sentences'}; N = {'bge': 'bge-small', 'minilm': 'MiniLM', 'mbert': 'modernbert-embed'}
for a, m, b, c, aside in (('heading in front', 'bge', 'own-200', '+heading', 0), ('written line', 'bge', 'own-200', '+line', 0), ('late chunking', 'mbert', 'own-200', '+late', 0), ('heading in front', 'minilm', 'own-200', '+heading', 1), ('written line', 'minilm', 'own-200', '+line', 1), ('late chunking', 'mbert', 'own-100', '+late', 1), ('late chunking', 'mbert', 'windows-200', '+late', 1), ('late chunking', 'mbert', 'sentence', '+late', 1)):
    k = f'{m}: {b} -> {b}{c}'; has(f"{a}, {O[b]}, {N[m]} {r(f'{m}: {b}')} {r(f'{m}: {b}{c}')} {z(d(k))}" + (' ' + v(k) if aside else ''))
E = open(f'{H}/runs/cut_evidence.out').read(); w = re.findall(r'(\w+) +the (\d+) questions .*?found (\d+) .*?, (\d+) with.*?hundred: \[(.*?), (.*?), (.*?)\].*?middle: (\d+)', E); a, b = w[0], w[1]; g = lambda x: f"{float(x[4]):+.1f}"
has(f"{int(a[2]) + int(b[2])} = {a[2]} of the {a[1]} left whole + {b[2]} of the other 381 - {a[1]} = {b[1]}", f"only {a[3]} of the same {a[1]}, but {b[3]} of the same {b[1]}", f"({a[7]} tokens against {b[7]} in the middle)", f"{g(a)} per hundred ({a[5]} to {a[6]})", f"{g(w[2])} ({w[2][5]} to {w[2][6]})", f"{g(b)} ({b[5]} to {b[6]}) and {g(w[3])} ({w[3][5]} to {w[3][6]})",
    *(f"{k} tokens {X['bge'][f'windows-{k}']['cosine']:.3f} {X['bge'][f'windows-{k}']['place']} of {X['bge'][f'windows-{k}']['pieces']}" for k in (50, 100, 200, 400)), d('bge: own-200 -> own-100 > section'))
has(d('bge: own-200 -> sentence > paragraph', 'choose').replace(' (', ' per hundred (', 1), d('mbert: windows-200, shared -> windows-200+late, shared', 'all'))
has(d('bge: own-200, shared -> own-200+line, shared'), d('minilm: own-200, shared -> own-200+line, shared').split(' ')[0], d('bge: own-200, shared -> own-200+heading, shared'), d('mbert: own-200, shared -> own-200+late, shared'), d('mbert: own-200, shared -> own-200+late, shared', 'all'), d('mbert: windows-200, shared -> windows-200+late, shared'), d('mbert: own-100 -> own-100+late'))
B = X['bge']; has(f"heading bge-small {B['sentence']['place']} {B['sentence+heading']['place']}", f"written line bge-small {B['sentence']['place']} {B['sentence+line']['place']}", f"late chunking modernbert-embed {G['alone']['place']} {G['late']['place']}", X['line for the sentence'],
    f"place {X['minilm']['sentence']['place']}, with the heading {X['minilm']['sentence+heading']['place']}, with the line {X['minilm']['sentence+line']['place']}")
for m in ('minilm', 'bge'): has(f"{W[m]['first three, pieces']} instead of {W[m]['first three, one vector']}", '{:+.1f}'.format(W[m]['difference, points'][0]))
Z = L('answers'); v = Z['f1']; q = lambda k: '{:+.1f} ({:.1f} to {:.1f})'.format(*Z['diff'][k]['report']); has(f"{v['own-200']['report']} against {v['windows-200']['report']}, a difference of {q('windows-200 -> own-200')}", q('own-200 -> whole paper'), f"whole paper scores {v['whole paper']['report']}", f"reaches {v['marked paragraphs']['report']}", q('own-200 -> own-200+line'), Z['example']['own-200'], Z['example']['windows-200'])
print(n, "phrases,", bad, "missing"); sys.exit(bad > 0)
