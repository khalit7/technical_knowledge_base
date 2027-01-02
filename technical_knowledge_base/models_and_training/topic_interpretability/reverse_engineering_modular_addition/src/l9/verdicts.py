"""verdicts.py: every verdict of lesson 9 by the course's rule (lesson 1): gap = difference of the two groups' means
(across seeds, or across random draws where said), spread = the larger of the two groups' ranges; a difference counts
when gap >= 3 x spread, otherwise "cannot tell". A single run has range 0 and is flagged "one run". A fixed reference
(a uniform guess, chance) is a group with range 0. Plain Python; reads out/*.json and the world's logs. Imported by make_l9_data."""
import json, math, os
from phases import phases, curves
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out')
WORLD = os.path.join(HERE, '..', '..', '..', 'src', 'world', 'out')
J = lambda f: json.load(open(os.path.join(OUT, f)))
SEEDS = [f'seed{s}' for s in range(5)]
KS, FI, CI, EX = J('key_sets.json'), J('final.json'), J('circle.json'), J('extra.json')
top6 = lambda sh: sum(sorted(sh)[-6:])
def verdict(name, a_lab, a, b_lab, b, one_run=False, log=False, fixed=False, paired=False):
    """fixed=True: b is one fixed number (chance, ln 113), not a noisy group. Then the result counts when every value of a
    lies beyond it, on the same side, by more than a's own range; gap = the smallest distance, spread = a's range."""
    f = (lambda v: math.log10(v)) if log else (lambda v: v)
    A, B = [f(x) for x in a], [f(x) for x in b]
    if paired:   # the same seeds measured twice: per-seed differences against zero, as a fixed number
        d = [x - y for x, y in zip(A, B)]; same = all(x > 0 for x in d) or all(x < 0 for x in d)
        gap = min(abs(x) for x in d); spread = max(d) - min(d); ok = same and gap > spread
    elif fixed:
        r = B[0]; same = all(x > r for x in A) or all(x < r for x in A)
        gap = min(abs(x - r) for x in A); spread = max(A) - min(A); ok = same and gap > spread
    else:
        gap = abs(sum(A) / len(A) - sum(B) / len(B)); spread = max(max(A) - min(A), max(B) - min(B)); ok = gap >= 3 * spread
    return dict(name=name, a=a_lab, a_lo=min(a), a_hi=max(a), b=b_lab, b_lo=min(b), b_hi=max(b), gap=gap, spread=spread,
                counts=ok, one_run=one_run, log=log, fixed=fixed, paired=paired)
V = []
T = lambda k: [FI[s][k] for s in SEEDS]
V.append(verdict('embedding: top six frequencies share', 'trained', [top6(KS[s]['final']['we_share']) for s in SEEDS],
                 'untrained', [top6(KS[s]['init']['we_share']) for s in SEEDS], paired=True))
V.append(verdict('embedding: top six share, no weight decay against untrained', 'no weight decay (seed 0)', [top6(KS['seed0_wd0']['final']['we_share'])],
                 'untrained', [top6(KS[s]['init']['we_share']) for s in SEEDS], one_run=True))
V.append(verdict('W_L: share of the key frequencies', 'trained', [sum(KS[s]['final']['wl_share'][k - 1] for k in KS[s]['key']) for s in SEEDS],
                 'untrained, same frequencies', [sum(KS[s]['init']['wl_share'][k - 1] for k in KS[s]['key']) for s in SEEDS], paired=True))
V.append(verdict('four-cosine fit of the logits', 'trained', T('cos_fve'), 'untrained', [FI['untrained'][s]['cos_fve'] for s in SEEDS], paired=True))
V.append(verdict('four-cosine fit, memorising control', 'trained', T('cos_fve'), 'no weight decay (seed 0)', [EX['cos_fit_wd0']], one_run=True))
V.append(verdict('held-out loss: restricted against the full model (log10)', 'restricted', T('restricted_loss'), 'full model', T('test_loss'), log=True, paired=True))
rc = [x[0] for s in SEEDS for x in FI[s]['random_restricted']]
V.append(verdict('held-out accuracy: restricted against random frequencies (100 draws, 20 a seed)', 'restricted', T('restricted_acc'), 'random', [x[1] for s in SEEDS for x in FI[s]['random_restricted']]))
V.append(verdict('training accuracy: excluded against the full model', 'excluded', T('excluded_acc'), 'full model', T('train_acc'), paired=True))
V.append(verdict('held-out accuracy: neurons without the key directions against the full model', 'without', T('mlp_null_acc'), 'full model', T('test_acc'), paired=True))
V.append(verdict('held-out accuracy: neurons without the key directions against chance', 'without', T('mlp_null_acc'), 'chance (a fixed number)', [1 / 113], fixed=True))
V.append(verdict('held-out loss: random frequencies against a uniform guess (100 draws)', 'random', rc, 'ln 113 (a fixed number)', [math.log(113)], fixed=True))
V.append(verdict('training loss: excluded against a uniform guess', 'excluded', T('excluded_loss'), 'ln 113 (a fixed number)', [math.log(113)], fixed=True))
V.append(verdict('held-out accuracy: restricted against chance', 'restricted', T('restricted_acc'), 'chance (a fixed number)', [1 / 113], fixed=True))
V.append(verdict('held-out loss: neurons kept along the key directions against the full model (log10)', 'kept', T('mlp_keep_loss'), 'full model', T('test_loss'), log=True, paired=True))
PH = {s: phases(s) for s in SEEDS}
rows = {s: curves(s)['rows'] for s in SEEDS}
at = lambda s, st: next(r for r in rows[s] if r[0] == st)
rh = [at(s, PH[s]['restricted_acc_half'])[6] for s in SEEDS]; th = [at(s, PH[s]['restricted_acc_half'])[4] for s in SEEDS]
V.append(verdict('held-out accuracy at the step the key waves alone first get half right', 'key waves alone', rh, 'whole model', th, paired=True))
V.append(verdict('step of half right: key waves alone against the whole model', 'key waves alone', [PH[s]['restricted_acc_half'] for s in SEEDS],
                 'whole model', [PH[s]['test_acc_half'] for s in SEEDS], paired=True))
V.append(verdict('order score at step 0 in seed 0\'s frequency-25 plane', 'seed 0 (its own start)', [CI['frames'][0]['order']], 'seeds 1 to 4',
                 list(CI['control_order'].values()), one_run=True))
WL = {r: json.load(open(os.path.join(WORLD, f'modadd_{r}.json')))['summary'] for r in SEEDS + ['seed0_frac50', 'seed0_wd0']}
V.append(verdict('step of 0.99 held-out accuracy: half the pairs against 30%', 'half the pairs (seed 0)', [WL['seed0_frac50']['test_acc_0_99']],
                 '30% (seeds 0 to 4)', [WL[s]['test_acc_0_99'] for s in SEEDS], one_run=True))
V.append(verdict('final held-out accuracy: no weight decay against weight decay 1.0', 'no weight decay (seed 0)', [WL['seed0_wd0']['final'][4]],
                 'weight decay 1.0', [WL[s]['final'][4] for s in SEEDS], one_run=True))
V.append(verdict('final sum of squared weights: no weight decay against weight decay 1.0', 'no weight decay (seed 0)', [curves('seed0_wd0')['rows'][-1][9]],
                 'weight decay 1.0', [rows[s][-1][9] for s in SEEDS], one_run=True))
wdf = sorted(f for f in os.listdir(OUT) if f.startswith('wd_') and f.endswith('_cuda.json'))
if wdf:
    W = [J(f) for f in wdf]; g = lambda wd: [d for d in W if abs(d['wd'] - wd) < 1e-9]
    st = lambda d: d['test_acc_0_99'] if d['test_acc_0_99'] is not None else 40000
    if g(0.1):
        V.append(verdict('step of 0.99 held-out accuracy: weight decay 0.1 against 1.0 (40,000 if never)', 'weight decay 0.1',
                         [st(d) for d in g(0.1)], 'weight decay 1.0 (the world, seeds 0 to 2)', [WL[f'seed{d["seed"]}']['test_acc_0_99'] for d in g(0.1)], paired=True))
if __name__ == '__main__':
    for v in V: print(('COUNTS ' if v['counts'] else 'cannot tell ') + ('(one run) ' if v['one_run'] else ''), v['name'], f"{v['a_lo']:.3g}-{v['a_hi']:.3g} vs {v['b_lo']:.3g}-{v['b_hi']:.3g}", f"gap {v['gap']:.3g} spread {v['spread']:.3g}")
