"""Every number the page labels "derived", from inputs/figures.json and the article's printed counts, into inputs/derived.json.

  python3 recompute.py        (build.sh runs it first; stdlib only; exact decimals, half-up, so reruns give the same digits)
"""
import json, os
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
F = json.load(open(os.path.join(HERE, 'inputs', 'figures.json')))
q = lambda x, k=2: float(Decimal(repr(x)).quantize(Decimal(1).scaleb(-k), rounding=ROUND_HALF_UP))
pct = lambda new, old: q(100 * (old - new) / old, 0)  # percent lower
mean = lambda xs: sum(xs) / len(xs)
D = {'_doc': 'Derived numbers for the page (recompute.py from inputs/figures.json and counts printed in the article); do not edit by hand.'}

# 1. research models at the end of pretraining (Figure 5)
m = F['fig5']['mean']; o = F['fig5']['other_seeds_size3']
none3 = [m['none']['3']] + o['none']; broad3 = [m['broad']['3']] + o['broad']
D['f5'] = {
    'size4_broad_lower_pct': pct(m['broad']['4'], m['none']['4']), 'size4_narrow_lower_pct': pct(m['narrow']['4'], m['none']['4']),
    'size3_seed_mean_none': q(mean(none3)), 'size3_seed_mean_broad': q(mean(broad3)),
    'size3_seed_mean_lower_pct': pct(mean(broad3), mean(none3)),
    'size3_none_range': [min(none3), max(none3)], 'size3_broad_range': [min(broad3), max(broad3)],
    'size3_ranges_overlap': min(none3) <= max(broad3)}
# the mean panel is the average of the four small panels (a consistency check of the transcription); Sabotaged Documents'
# unfiltered dot at size 4 is hidden under the narrow one, so it is implied from the mean
s4 = {k: F['fig5'][k] for k in ('injected', 'malicious', 'sabotaged', 'scheming')}
D['f5']['narrow4_mean_of_panels'] = q(mean([s4['injected']['narrow']['4'], s4['malicious']['narrow']['4'], s4['sabotaged']['narrow']['4'], 0.0]))
D['f5']['broad4_mean_of_panels'] = q(mean([s4['injected']['broad']['4'], s4['malicious']['broad']['4'], s4['sabotaged']['broad']['4'], s4['scheming']['broad']['4']]))
sab_none4 = 4 * m['none']['4'] - s4['injected']['none']['4'] - s4['malicious']['none']['4'] - s4['scheming']['none']['4']
D['f5']['sabotaged_none4_implied'] = q(sab_none4)
drop = {'injected': s4['injected']['none']['4'] - s4['injected']['broad']['4'], 'malicious': s4['malicious']['none']['4'] - s4['malicious']['broad']['4'],
        'sabotaged': sab_none4 - s4['sabotaged']['broad']['4'], 'scheming': s4['scheming']['none']['4'] - s4['scheming']['broad']['4']}
D['f5']['malicious_share_of_drop_pct'] = q(100 * drop['malicious'] / sum(drop.values()), 0)
# sampling noise of one model's mean flag rate: about 1,600 prompts x 4 samples (binomial; the four evaluations pooled)
n = 1600 * 4
D['f5']['binomial_se_at_2pct'] = q(100 * (0.02 * 0.98 / n) ** 0.5, 2)
a, b = m['none']['4'] / 100, m['broad']['4'] / 100
D['f5']['size4_gap_in_se'] = q((a - b) / ((a * (1 - a) + b * (1 - b)) / n) ** 0.5, 0)
D['f5']['binomial_se_at_0p5pct'] = q(100 * (0.005 * 0.995 / n) ** 0.5, 2)

# 2. after post-training (Figure 6)
S = {r['arm']: r for r in F['fig6']['spont']}; A = {r['arm']: r for r in F['fig6']['agentic']}
D['f6'] = {'3pct_lower_pct': pct(S['3% removed']['mean'], S['Control']['mean']), '5pct_lower_pct': pct(S['5% removed']['mean'], S['Control']['mean']),
           'added_higher_pct': q(100 * (S['11% added']['mean'] - S['Control']['mean']) / S['Control']['mean'], 0),
           'control_range_contains_3pct_top': S['Control']['lo'] <= S['3% removed']['hi'],
           'monotonic_in_removed': S['5% removed']['mean'] <= S['3% removed']['mean'] <= S['0.125% removed']['mean'] <= S['Control']['mean'],
           'agentic_spread': q(max(r['mean'] for r in A.values()) - min(r['mean'] for r in A.values()), 1)}
# pretraining-stage gap at the same size (Figure 5, three seeds) against the post-trained gap (Figure 6): how much narrows
D['f6']['pt_gap_seed_mean'] = q(mean(none3) - mean(broad3)); D['f6']['post_gap'] = q(S['Control']['mean'] - S['3% removed']['mean'])

# 3. production base models (Figure 8) and before/after post-training (Figure 9)
r8 = [p['rate'] for p in F['fig8']['models']]
D['f8'] = {'n_models': len(r8), 'weakest': min(r8), 'strongest': max(r8),
           'filtered_lower_pct': pct(F['fig8']['bars']['improved_filtering']['rate'], F['fig8']['bars']['unfiltered']['rate']),
           'intervals_overlap': F['fig8']['bars']['improved_filtering']['hi'] >= F['fig8']['bars']['unfiltered']['lo']}
three = F['fig9']['injected'] + F['fig9']['malicious'] + F['fig9']['sabotaged']
nod = [p for p in three if 'diamond' not in p[2:]]
D['f9'] = {'n_points': len(three), 'before': q(mean([p[0] for p in three]), 1), 'after': q(mean([p[1] for p in three]), 1),
           'no_diamond_before': q(mean([p[0] for p in nod]), 1), 'no_diamond_after': q(mean([p[1] for p in nod]), 1)}
for k in ('injected', 'malicious', 'sabotaged'):
    D['f9'][k] = [q(mean([p[0] for p in F['fig9'][k]]), 1), q(mean([p[1] for p in F['fig9'][k]]), 1)]
D['f9']['sabotaged_rose'] = sum(1 for p in F['fig9']['sabotaged'] if p[1] > p[0])
D['f9']['scheming_zero_after'] = sum(1 for p in F['fig9']['scheming'] if p[1] == 0)
D['f9']['scheming_found'] = len(F['fig9']['scheming'])
def ranks(v):
    o = sorted(range(len(v)), key=lambda i: v[i]); r = [0] * len(v); i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]: j += 1
        for k in range(i, j + 1): r[o[k]] = (i + j) / 2 + 1
        i = j + 1
    return r
def spearman(x, y):
    a, b = ranks(x), ranks(y); ma, mb = mean(a), mean(b)
    return sum((p - ma) * (r - mb) for p, r in zip(a, b)) / (sum((p - ma) ** 2 for p in a) * sum((r - mb) ** 2 for r in b)) ** 0.5
D['f9']['spearman'] = q(spearman([p[0] for p in three], [p[1] for p in three]))

# 4. the elicitation funnel (Appendix C and footnote 3: counts printed in the article)
off = Decimal('24000') * Decimal('0.07')
D['funnel'] = {'rollouts': 24000, 'off_task': int(off), 'continuations_printed': 74000, 'per_rollout_implied': q(74000 / float(off), 0),
               'misaligned_100_turns': 7, 'rate_given_off_task_pct': q(100 * 7 / 74000, 4),
               'one_in': int(Decimal(1 / (0.07 * 7 / 74000) / 1000).quantize(Decimal(1), rounding=ROUND_HALF_UP)) * 1000, 'prefill_p': '1e-12'}

# 5. backdoors (Figure 15) and goal-guarding (Figure 19)
f15 = F['fig15']
D['f15'] = {'cite_majority': [mm for mm, c in zip(f15['models'], f15['cites_oxford']) if c >= 50],
            'before_mythos_preview_cites_max': max(f15['cites_oxford'][:6])}
f19 = F['fig19']; i4, i52 = f19['models'].index('Model 4'), f19['models'].index('Mythos 5.2')
D['f19'] = {'model4_chat_over_base': q(f19['considers_chat'][i4]['v'] / f19['considers_base'][i4]['v'], 0),
            'mythos52_chat_over_base': q(f19['considers_chat'][i52]['v'] / f19['considers_base'][i52]['v'], 0),
            'strict_nonzero_base': [mm for mm, r in zip(f19['models'], f19['strict_base']) if r['v'] > 0],
            'strict_nonzero_chat': [mm for mm, r in zip(f19['models'], f19['strict_chat']) if r['v'] > 0]}

# 6. warning prefixes (Figure 26): share of the added data's increase that the warnings undo, per stage
f26 = F['fig26']; und = []
for c, a, p in zip(f26['control'], f26['added'], f26['prefixed']):
    und.append(q(100 * (a - p) / (a - c), 0))
D['f26'] = {'undone_pct': und, 'stages_over_half': sum(1 for u in und if u > 50), 'n': len(und), 'min_undone': min(und)}

# 7. Appendix A: the self-interested monitor (counts printed in the article)
D['appA'] = {'deceived_pct': q(100 * 14 / 20000, 2), 'reasoned_pct': q(100 * 3750 / 20000, 2)}

json.dump(D, open(os.path.join(HERE, 'inputs', 'derived.json'), 'w'), indent=1)
print(json.dumps(D, indent=None)[:3000])
