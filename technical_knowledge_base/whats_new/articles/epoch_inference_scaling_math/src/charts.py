"""Extract the article's chart data (CC BY 4.0, Epoch AI) from its generated chart bundles into inputs/charts.json.

usage (from this src/ folder; the bundles are fetched into scratch, never into the repo):
  curl -sL https://epoch.ai/generated/inference-scaling-research-mathematics.js -o <scratch>/gen/main.js
  curl -sL https://epoch.ai/generated/inference-scaling-research-mathematics-model-comparison.js -o <scratch>/gen/models.js
  python3 -I charts.py <scratch>/gen/main.js <scratch>/gen/models.js
The bundles hold each chart's data as a JS object literal (`var G0={x_min:..}`); this reads the literal as text and
converts it to JSON (quoted keys, !0 / !1, leading-dot numbers). Nothing in the bundle is run.
Figure 1 = G0 (two panels: GPT-6.2 Astra, GPT-6 Astra; three methods each), Figure 2 = z0 (GPT-6.2 swarm sizes),
Figure 3 = Y0 (swarm variants), Figure 4 = km (models compared). The smooth independent-attempts curves are thinned
to every point where the share moves by at least 0.05 points (plus the ends), which leaves the drawn curve unchanged.
"""
import json, re, sys


def literals(s):
    out = {}
    for m in re.finditer(r'var (\w+)=\{(x_min|panels|n_problems)', s):
        i = m.start() + len('var %s=' % m.group(1)); d = 0; j = i
        while True:
            c = s[j]
            if c in '{[': d += 1
            elif c in '}]':
                d -= 1
                if d == 0: break
            elif c in '"`': j = s.index(c, j + 1)
            j += 1
        js = re.sub(r'([{,])([A-Za-z_]\w*):', r'\1"\2":', s[i:j + 1]).replace('!0', 'true').replace('!1', 'false')
        js = re.sub(r'([\[,:])(-?)\.(\d)', r'\g<1>\g<2>0.\3', js)
        js = re.sub(r'`([^`]*)`', lambda q: json.dumps(q.group(1)), js)
        out[m.group(1)] = json.loads(js)
    return out


def thin(se):
    if se.get('step', True): return {k: se[k] for k in ('method', 'label', 'step', 'x', 'y', 'end', 'runs', 'runs_evaluated') if k in se}
    xs, ys, kx, ky = se['x'], se['y'], [se['x'][0]], [se['y'][0]]
    for x, y in zip(xs[1:-1], ys[1:-1]):
        if abs(y - ky[-1]) >= 0.05: kx.append(x); ky.append(y)
    kx.append(xs[-1]); ky.append(ys[-1])
    return dict({k: se[k] for k in ('method', 'label', 'step', 'end', 'runs', 'runs_evaluated') if k in se}, x=kx, y=ky)


A, B = literals(open(sys.argv[1], encoding='utf-8').read()), literals(open(sys.argv[2], encoding='utf-8').read())
G, Z, Y, K = A['G0'], A['z0'], A['Y0'], B['km']
out = {'_doc': 'Chart data of the article (Epoch AI, CC BY 4.0), from its generated chart bundles by charts.py; x is $ per benchmark problem (GPT-6.2 Astra at release prices), y is % of the 68 problems solved (Fig. 3 right: problems of 16).',
       'fig1': [{'model': p['model'], 'series': [thin(s) for s in p['series']]} for p in G['panels']],
       'fig2': [thin(s) for s in Z['series']],
       'fig3': [{'model': p['model'], 'n': p.get('n_problems', 68), 'series': [{k: s[k] for k in ('method', 'label', 'end') if k in s} for s in p['series']]} for p in Y['panels']],
       'fig4': K}
json.dump(out, open('inputs/charts.json', 'w', encoding='utf-8'), indent=0)
print('charts.json written:', {p['model']: [(s['method'], len(s['x'])) for s in p['series']] for p in out['fig1']})
