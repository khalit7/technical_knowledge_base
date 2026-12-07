"""Recompute every derived number the page quotes from inputs/figures.json; writes inputs/derived.json (read by the page
check and shipped to the page as window.KPD by mk_article.py's DATA_EXTRA).

  python3 recompute.py          (build.sh runs it before mk_article.py)

Rounding is half-up on exact decimals, so the output does not depend on the Python version.
"""
import json, math, os
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
F = json.load(open(os.path.join(HERE, 'inputs', 'figures.json'), encoding='utf-8'))
r = lambda x, n=1: float(Decimal(repr(x)).quantize(Decimal(1).scaleb(-n), ROUND_HALF_UP))
D = {}

# 1. the article's rounded numbers against its own chart data
a2 = {x['m']: x['aeci'] for x in F['fig2_aeci']}
a3o = {x['m']: x for x in F['fig3_openai']}
l1o = {x['m']: x['loss'] for x in F['fig1_openai_loss']}
D['text_vs_chart'] = [
    {'claim': 'GPT-4o AECI 127', 'chart': a2['GPT-4o']}, {'claim': 'o1 AECI 142.5', 'chart': a2['o1']},
    {'claim': 'o3 AECI 149', 'chart': a2['o3']}, {'claim': 'GPT-4.5 AECI 137', 'chart': a3o['GPT-4.5']['aeci']},
    {'claim': 'GPT-4o / o1 loss about 0.904', 'chart': l1o['GPT-4o / o1']}, {'claim': 'o3 loss 0.902', 'chart': l1o['GPT-4.1 / o3']},
    {'claim': 'GPT-4.5 loss about 0.876', 'chart': l1o['GPT-4.5']},
    {'claim': '3.5 / 3.6 / 3.7 Sonnet AECI 130, 133, 140', 'chart': [a2['3.5 Sonnet'], a2['3.6 Sonnet'], a2['3.7 Sonnet']]},
]

# 2. same loss, different capability: AECI rise at (near) constant loss, and Epoch's public ECI for the same models
E = {x['m']: x for x in F['epoch_eci']}
pairs = [('GPT-4o', 'o1'), ('GPT-4o', 'o3'), ('3.5 Sonnet', '3.7 Sonnet')]
D['same_loss'] = [{'from': p, 'to': q, 'aeci_gain': r(a2[q] - a2[p]), 'eci_gain': r(E[q]['eci'] - E[p]['eci'])} for p, q in pairs]
D['gpt45_vs_o3'] = {'aeci': [a3o['GPT-4.5']['aeci'], a3o['o3']['aeci']], 'eci': [E['GPT-4.5']['eci'], E['o3']['eci']],
                    'loss': [l1o['GPT-4.5'], l1o['GPT-4.1 / o3']]}

# 3. AECI against Epoch's public ECI on every model both score (the gap is Anthropic's scale and its internal settings)
AD = {}
for x in F['fig2_aeci']:
    AD.setdefault(x['m'], (x['aeci'], x['date'], x['s']))
for x in F['fig3_openai'] + F['fig3_anthropic']:
    AD.setdefault(x['m'], (x['aeci'], None, x['s']))
G = []
for x in F['epoch_eci']:
    m = x['m']
    if m in AD:
        G.append({'m': m, 'lab': 'oai' if AD[m][2] == 'oai' or m.startswith('GPT') or m.startswith('o1') or m == 'o3' else 'ant',
                  'aeci': AD[m][0], 'eci': x['eci'], 'gap': r(AD[m][0] - x['eci']), 'date': AD[m][1] or 0.0})
G.sort(key=lambda z: z['aeci'])
D['aeci_minus_eci'] = G
D['gap_split'] = {'n': len(G), 'below150': r(sum(z['gap'] for z in G if z['aeci'] < 150) / sum(1 for z in G if z['aeci'] < 150), 1),
                  'above150': r(sum(z['gap'] for z in G if z['aeci'] >= 150) / sum(1 for z in G if z['aeci'] >= 150), 1),
                  'max': max(G, key=lambda z: z['gap'])['m'], 'maxgap': max(z['gap'] for z in G),
                  'ant_above150': r(sum(z['gap'] for z in G if z['aeci'] >= 150 and z['lab'] == 'ant') / sum(1 for z in G if z['aeci'] >= 150 and z['lab'] == 'ant'), 1),
                  'oai_above150': r(sum(z['gap'] for z in G if z['aeci'] >= 150 and z['lab'] == 'oai') / sum(1 for z in G if z['aeci'] >= 150 and z['lab'] == 'oai'), 1)}
D['lead_fable52_vs_astra62'] = {'aeci': r(a2['Fable 5.2'] - a2['GPT-6.2 Astra']), 'eci': r(E['Fable 5.2']['eci'] - E['GPT-6.2 Astra']['eci'])}

# 4. "the labs' best released models have stayed within about 10 points": best-so-far gap on a monthly grid
def best(series, t):
    v = [x['aeci'] for x in F['fig2_aeci'] if x['s'] == series and x['date'] <= t]
    return max(v) if v else None
gaps = []
t = 2023.5
while t <= 2026.88:
    a, o = best('ant', t), best('oai', t)
    if a is not None and o is not None: gaps.append((round(t, 3), r(a - o)))
    t += 1 / 12
g = max(gaps, key=lambda x: abs(x[1]))
D['best_gap'] = {'max_abs': abs(g[1]), 'at': g[0], 'n_months': len(gaps), 'within10': sum(abs(x[1]) <= 10 for x in gaps)}

# 5. loss speed-up in 2026 (log loss per year, endpoints of the top released line) and the AECI slope beside it
def slope(pts, a, b, key):
    p = [x for x in pts if a <= x['date'] <= b]
    p0, p1 = p[0], p[-1]
    f = (lambda v: math.log(v)) if key == 'loss' else (lambda v: v)
    return (f(p0[key]) - f(p1[key])) / (p1['date'] - p0['date']) if key == 'loss' else (f(p1[key]) - f(p0[key])) / (p1['date'] - p0['date'])
oai_l = [x for x in F['fig1_openai_loss'] if x['s'] == 'rel']
ant_l = [x for x in F['fig1_anthropic_loss'] if x['s'] == 'rel']
ant_e = [x for x in F['fig2_aeci'] if x['s'] == 'ant']
oai_e = [x for x in F['fig2_aeci'] if x['s'] == 'oai']
S = {}
S['oai_loss'] = [slope(oai_l, 2022, 2025.99, 'loss'), slope(oai_l, 2025.95, 2026.9, 'loss')]
S['ant_loss'] = [slope(ant_l, 2023, 2025.99, 'loss'), slope(ant_l, 2025.88, 2026.9, 'loss')]
S['oai_aeci'] = [slope(oai_e, 2023, 2025.99, 'aeci'), slope(oai_e, 2025.94, 2026.9, 'aeci')]
S['ant_aeci'] = [slope(ant_e, 2023, 2025.99, 'aeci'), slope(ant_e, 2025.88, 2026.9, 'aeci')]
D['speedup'] = {k: {'before': r(v[0] * (100 if 'loss' in k else 1), 2), 'after': r(v[1] * (100 if 'loss' in k else 1), 2), 'x': r(v[1] / v[0], 1)} for k, v in S.items()}
D['speedup']['_units'] = 'loss: percent fall in loss per year (log); aeci: points per year; before = first top-released point to the last of 2025, after = last of 2025 to the last of 2026'

# 6. 2026 Claude releases: does AECI rise as loss falls? count discordant pairs (higher loss but higher AECI)
c26 = [x for x in F['fig3_anthropic'] if x['s'] == 'rel']
dates = {x['m']: x['date'] for x in F['fig1_anthropic_loss']}
dates.update({x['m']: x['date'] for x in F['fig2_aeci'] if x['s'] in ('ant', 'oth')})
c26 = [x for x in c26 if dates.get(x['m'], 0) >= 2026]
pairs = [(p, q) for i, p in enumerate(c26) for q in c26[i + 1:] if p['loss'] != q['loss']]
disc = [(p['m'], q['m']) for p, q in pairs if (p['loss'] - q['loss']) * (p['aeci'] - q['aeci']) > 0]
D['claude_2026'] = {'models': [x['m'] for x in c26], 'pairs': len(pairs), 'discordant': disc, 'tau': r((len(pairs) - 2 * len(disc)) / len(pairs), 2)}

# 7. Figure 4: the steps and whether the bars (95% intervals in the system cards' own figures) overlap
A = F['fig4_audit']
D['audit'] = [{'from': A[i]['m'], 'to': A[i + 1]['m'], 'step': r(A[i + 1]['score'] - A[i]['score'], 2),
               'overlap': (A[i]['score'] - A[i]['bar']) <= (A[i + 1]['score'] + A[i + 1]['bar'])} for i in range(3)]
D['audit_range'] = r(A[0]['score'] - A[-1]['score'], 2)

json.dump(D, open(os.path.join(HERE, 'inputs', 'derived.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
if __name__ == '__main__':
    for k, v in D.items():
        print(k, json.dumps(v, ensure_ascii=False)[:400])
