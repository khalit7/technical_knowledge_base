"""Lesson 0's comparisons, from the world's numbers.json (runs.<name>.final, i.e. runs/<name>/result.json).
Writes src/lesson0/l0_numbers.json. Verdict rule (lesson 2, course noise floor 2026-12-28): the gap divided by
max(pooled seed spread of the two recipes, FineWeb rows' 3-seed spread for that measure); under 3 is "cannot tell".
usage: python3 src/lesson0/l0_numbers.py   (from the page folder or anywhere)"""
import json, math
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
HERE = Path(__file__).resolve().parent
N = json.loads((HERE.parent / 'world' / 'numbers.json').read_text())
R = N['runs']
MEAS = ['bpb_c4_domains', 'hellaswag_acc', 'arc_easy_acc', 'piqa_acc', 'sciq_acc', 'bpb_wikipedia', 'bpb_fineweb_edu']
FLOOR = {'bpb_c4_domains': 0.0114, 'hellaswag_acc': 0.0015, 'arc_easy_acc': 0.0041, 'piqa_acc': 0.0033, 'sciq_acc': 0.0053,
         'bpb_wikipedia': 0.0139, 'bpb_fineweb_edu': 0.0102}
CHANCE = {'hellaswag_acc': 0.25, 'arc_easy_acc': 0.25, 'piqa_acc': 0.5, 'sciq_acc': 0.25}

def vals(recipe, m):
    return [v['final'][m] for k, v in sorted(R.items()) if v['recipe'] == recipe]

def mean(x): return sum(x) / len(x)
def sd(x):
    mu = mean(x); return math.sqrt(sum((a - mu) ** 2 for a in x) / (len(x) - 1))
def r(x, n): return float(Decimal(repr(x)).quantize(Decimal(1).scaleb(-n), ROUND_HALF_UP))

def compare(a, b):
    """a = the cleaned recipe, b = the raw one; gap = a - b (bits per byte: negative favours a; accuracy: positive favours a)."""
    out = {}
    for m in MEAS:
        xa, xb = vals(a, m), vals(b, m)
        pooled = math.sqrt(((len(xa) - 1) * sd(xa) ** 2 + (len(xb) - 1) * sd(xb) ** 2) / (len(xa) + len(xb) - 2))
        used = max(pooled, FLOOR[m])
        gap = mean(xa) - mean(xb)
        better = (gap < 0) if m.startswith('bpb') else (gap > 0)
        k = abs(gap) / used
        da = sum(Decimal(repr(x)) for x in xa) / len(xa); db = sum(Decimal(repr(x)) for x in xb) / len(xb)
        q3 = lambda d: str(d.quantize(Decimal('0.001'), ROUND_HALF_UP))
        out[m] = {'a3': q3(da), 'b3': q3(db), 'gap3': ('+' if da > db else '') + q3(da - db),
                  'a_seeds': xa, 'b_seeds': xb, 'a_mean': r(mean(xa), 4), 'b_mean': r(mean(xb), 4), 'gap': r(gap, 4),
                  'pooled': r(pooled, 4), 'floor': FLOOR[m], 'spread_used': r(used, 4), 'in_spreads': r(k, 1),
                  'verdict': ('cannot tell' if k < 3 else (a + ' better' if better else b + ' better')),
                  'chance': CHANCE.get(m)}
    return out

res = {'_from': 'src/lesson0/l0_numbers.py on src/world/numbers.json (runs/*/result.json)',
       'recipes': {k: N['recipes'][k] for k in ('raw', 'first_noqual', 'fineweb', 'first_wet')},
       'raw_wet_epochs': R['raw_wet_s0']['epochs'],
       'wet': compare('first_wet', 'raw_wet'),
       'traf_noqual': compare('first_noqual', 'raw'),
       'traf_fineweb': compare('fineweb', 'raw'),
       'noqual_vs_fineweb': compare('first_noqual', 'fineweb')}
(HERE / 'l0_numbers.json').write_text(json.dumps(res, indent=1) + '\n')
for c in ('wet', 'traf_noqual', 'traf_fineweb', 'noqual_vs_fineweb'):
    print('==', c)
    for m, v in res[c].items():
        print(f"  {m:16s} {v['a3']} vs {v['b3']} gap3 {v['gap3']} | {v['a_mean']:.4f} vs {v['b_mean']:.4f} gap {v['gap']:+.4f} pooled {v['pooled']:.4f} used {v['spread_used']:.4f} -> {v['in_spreads']} {v['verdict']}")
