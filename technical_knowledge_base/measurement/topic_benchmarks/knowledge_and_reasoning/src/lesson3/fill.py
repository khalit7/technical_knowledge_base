"""Puts values into the page. Without arguments: writes ../parts/40_js_kx_data.js. With files: prints them with @@V name@@ filled in. Sources: lesson3/out/*.json(l) (our runs and counts)."""
import json, math, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); J = lambda f: json.load(open(f'{H}/out/{f}'))
R = [json.loads(l) for l in open(f'{H}/out/two_readings.jsonl')]; best = lambda r: max('ABCD', key=lambda L: r['logp'][L])
V = {}; S = {}
for k, c in (('l', 'letter0'), ('f', 'free')):
    X = [r for r in R if r['cond'] == c]; n = len(X)
    if n != 300: sys.stderr.write(f'WARNING {c}: {n} of 300 answers\n')
    w, p = sum(r['wrote'] == r['key'] for r in X), sum(best(r) == r['key'] for r in X)
    V.update({f'{k} wrote': str(w), f'{k} wrote pct': f'{100 * w / n:.1f}%', f'{k} prob': str(p), f'{k} prob pct': f'{100 * p / n:.1f}%', f'{k} mass': f'{100 * sum(sum(r["p"].values()) for r in X) / n:.1f}%'})
    S[c] = dict(n=n, wrote=w, prob=p, agree=sum(r['wrote'] == best(r) for r in X), letters=sum(r['wrote'] in 'ABCD' for r in X))
if len(sys.argv) > 1:
    for f in sys.argv[1:]: sys.stdout.write(re.sub(r'@@V ([^@]+)@@', lambda q: V[q[1]], open(f).read()))
else:
    q = {r['cond']: dict(p=r['p'], wrote=r['wrote']) for r in R if r['item'] == 3080}; runs, e, sp = J('runs.json'), J('epoch.json'), J('stray_space.json')
    D = dict(q=q, place={k: v[0] for k, v in runs['orders']['by_place'].items()}, bands=e['bands'], nopt=sp['options_per_question_new'], space=J('space_example.json'))
    open(H + '/../parts/40_js_kx_data.js', 'w').write('// written by src/lesson3/fill.py; do not edit by hand\nwindow.KXD=' + json.dumps(D, separators=(',', ':')) + ';\n')
    json.dump(S, open(H + '/out/two_readings_counts.json', 'w'), indent=1)
    if 'show' in os.environ: print(V, S)
