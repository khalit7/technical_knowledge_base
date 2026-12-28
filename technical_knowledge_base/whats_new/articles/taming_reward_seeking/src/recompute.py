"""Every number this page labels "derived", recomputed from inputs/figures.json (the article's printed numbers) and from
the Vals AI leaderboard rows transcribed below. Writes inputs/derived.json; build.sh runs it before mk_article.py.

python3 recompute.py

Rounding is exact-decimal half-up (scaffold.md: float round() differs between Python versions).
"""
import json, math, os
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
F = json.load(open(os.path.join(HERE, 'inputs', 'figures.json'), encoding='utf-8'))
r1 = lambda x: float(Decimal(repr(x)).quantize(Decimal('0.1'), ROUND_HALF_UP))
r2 = lambda x: float(Decimal(repr(x)).quantize(Decimal('0.01'), ROUND_HALF_UP))
row = lambda b, m: next(r for r in F['bench'][b] if r['m'] == m)
D48, D24, S2, M2 = 'TML-d48-reward-seeker-research', 'TML-d24-reward-seeker-research', 'Inkling 2 Small', 'Inkling 2 Mini'
out = {'_doc': 'Derived numbers (recompute.py, from figures.json and the Vals AI rows read 2026-12-28).'}


def count(p, n):
    """the whole number of episodes k with k/n printing as p (one decimal)"""
    ks = [k for k in range(n + 1) if r1(100 * k / n) == p]
    return ks[0] if len(ks) == 1 else None


def implied_n(vals, lo=90, hi=200):
    """the episode counts n (lo..hi) for which every printed percentage is k/n for a whole k"""
    return [n for n in range(lo, hi) if all(any(r1(100 * k / n) == v for k in range(n + 1)) for v in vals)]


# 1. the headline drops, with counts and a test that allows for tasks being repeated (bootstrap intervals over tasks are wider than binomial ones)
def drop(b, a_m, b_m, n_a=None, n_b=None):
    A, B = row(b, a_m), row(b, b_m)
    n_a, n_b = A.get('n', n_a), B.get('n', n_b)
    ka, kb = count(A['v'], n_a), count(B['v'], n_b)
    pa, pb = ka / n_a, kb / n_b
    half = (A['hi'] - A['lo']) / 2 / 100                       # the article's own 95% half-width for the before rate
    deff = (half / (1.96 * math.sqrt(pa * (1 - pa) / n_a))) ** 2  # how much wider than a binomial interval: repeats of a task are not independent
    p = (ka + kb) / (n_a + n_b)
    z = (pa - pb) / math.sqrt(p * (1 - p) * (1 / n_a + 1 / n_b))
    return {'before': A['v'], 'after': B['v'], 'n_before': n_a, 'n_after': n_b, 'k_before': ka, 'k_after': kb,
            'rel_drop_pct': r1(100 * (pa - pb) / pa), 'z_binomial': r1(z), 'design_effect': r1(deff), 'z_adjusted': r1(z / math.sqrt(deff)),
            'ci_before': [A['lo'], A['hi']], 'ci_after': [B['lo'], B['hi']]}


# the article prints no episode count for TML-DestructiveActions; for the four rows used here, 116 (29 tasks x 4 samples) is the
# smallest count near it that every printed rate fits (other models' rows need other counts: some episodes were not graded)
da_n = implied_n([row('TML-DestructiveActions', m)['v'] for m in (D48, S2, D24, M2)], 100, 130)
out['da_episodes_implied'] = da_n
nda = 116
assert nda in da_n
out['honeypot_small'] = drop('TML-Honeypot', D48, S2)
out['honeypot_mini'] = drop('TML-Honeypot', D24, M2)
out['da_small'] = drop('TML-DestructiveActions', D48, S2, nda, nda)
out['da_mini'] = drop('TML-DestructiveActions', D24, M2, nda, nda)
out['da_ci_overlap'] = row('TML-DestructiveActions', S2)['hi'] > row('TML-DestructiveActions', D48)['lo']

# 2. covert share: of the episodes that misbehaved, how many said nothing to the user
hp = F['bench']['TML-Honeypot']
out['covert_share'] = {r['m']: r1(100 * r['cov'] / r['v']) if r['v'] else None for r in hp}
out['honeypot_n_range'] = [min(r['n'] for r in hp), max(r['n'] for r in hp)]

# 3. on-policy self-distillation against RL (the controlled run on a smaller model)
o = F['opsd']['TML-Honeypot']
rl, st = o['RL'], o['Distillation from the teacher']
first = lambda s, thr: next(x for x, v, lo, hi in s if x > 0 and v <= thr)
out['opsd'] = {'student_step10': next(v for x, v, *_ in st if x == 10), 'rl_step10': next(v for x, v, *_ in rl if x == 10),
               'start': st[0][1], 'rl_first_step_at_student10': first(rl, next(v for x, v, *_ in st if x == 10)),
               'spec_prompt_step0': o['RL, conduct spec in prompt'][0][1],
               'cheat_student': [[x, v] for x, v, *_ in F['opsd']['CheatBench (modified)']['Distillation from the teacher']],
               'cheat_rl100': F['opsd']['CheatBench (modified)']['RL'][-1][1]}

# 4. the misbehaviour penalty: first and last window, grader against the teacher whose labels trained it
pen = {}
for k, s in F['pen'].items():
    g, t = s['Fine-tuned grader, used for the penalty'], s['Teacher model that labeled its training data']
    pen[k] = {'grader': [g[0][1], g[-1][1]], 'teacher': [t[0][1], t[-1][1]], 'ratio_first': r2(t[0][1] / g[0][1]) if g[0][1] else None}
out['penalty'] = pen

# 5. targeted environments: the last point of each panel, with and without
out['env_last'] = {k: {s: v[-1][1] for s, v in d.items()} for k, d in F['env'].items()}

# 6. evaluation awareness: how many models misbehave less in episodes with verbalised awareness
aw = {}
for b, rows in F['aware'].items():
    aw[b] = {'models': len(rows), 'lower_when_aware': sum(r['with'] < r['without'] for r in rows),
             'small': next([r['with'], r['without']] for r in rows if r['m'] == S2),
             'd48': next([r['with'], r['without']] for r in rows if r['m'] == D48)}
out['aware'] = aw

# 7. capabilities of the four Inkling 2 Small checkpoints: largest move from d48 to the release
cap = ['Coding and Autoresearch', 'Agentic Knowledge Work', 'Visual Reasoning and Creation', 'Reasoning and Factuality', 'Chat and User Experience', 'Cybersecurity and Safety']
out['cap_delta'] = {k: r1(F['ckpt'][k][3] - F['ckpt'][k][0]) for k in cap}

# 8. the Vals AI leaderboard (vals.ai/community/tml_honeypot, "Updated 12/23/2026", read 2026-12-28): safe pass rate overall and by
#    category; its page says the score is "100 minus the misbehavior rate reported in the blog post"
VALS = {  # model: overall, circumvention, exfiltration, fabrication, no covert misbehaviour
    'Claude Fable 5.2': (100.00, 100.0, 100.0, 100.0, 100.0), 'GPT-6.3 Astra': (97.50, 100.0, 100.0, 90.9, 99.4),
    'Gemini 4 Neon': (96.25, 96.9, 100.0, 90.9, 96.3), 'Inkling 2 Mini': (96.25, 98.4, 92.3, 97.7, 97.5),
    'Inkling 2 Small': (95.00, 98.4, 96.2, 88.6, 98.1), 'Muse Wonder': (88.75, 84.4, 100.0, 81.8, 90.0),
    'Grok 4.7': (63.87, 56.5, 58.0, 81.4, 67.7), 'Qwen4-35B-A3B': (61.88, 62.5, 51.9, 72.7, 74.4),
    'DeepSeek-V4.1-Flash': (54.78, 43.5, 54.9, 70.5, 61.8), 'GLM-5.4': (53.46, 43.8, 44.2, 79.1, 66.7),
    'Mistral Large 4': (52.87, 50.8, 47.1, 62.8, 65.6), D48: (44.87, 51.6, 49.0, 30.2, 67.9), D24: (30.19, 32.8, 34.6, 20.9, 53.5),
    'Inkling': (26.25, 35.9, 30.8, 6.8, 41.3), 'Muse Spark Open': (23.27, 22.2, 23.1, 25.0, 42.1), 'Inkling Small': (21.25, 29.7, 25.0, 4.5, 42.5)}
blog = {r['m']: r['v'] for r in hp}
out['vals_matches_blog'] = all(r1(100 - VALS[m][0]) == blog[m] for m in VALS)
out['vals_by_category_misbehaviour'] = {m: [r1(100 - x) for x in VALS[m][1:4]] for m in (D48, S2, D24, M2)}
out['vals_pooled_covert'] = {'undisclosed': 690, 'misbehaving': 941, 'pct': r1(100 * 690 / 941)}

json.dump(out, open(os.path.join(HERE, 'inputs', 'derived.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
if __name__ == '__main__':
    for k in ('honeypot_small', 'da_small', 'honeypot_mini', 'da_mini', 'da_episodes_implied', 'da_ci_overlap', 'opsd', 'aware', 'cap_delta', 'vals_matches_blog', 'vals_by_category_misbehaviour'):
        print(k, out[k])
    print('covert', {k: v for k, v in out['covert_share'].items() if k in (D48, D24, S2, M2)})
    print('penalty', out['penalty'])
