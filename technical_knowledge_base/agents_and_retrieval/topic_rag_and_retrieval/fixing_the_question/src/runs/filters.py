"""Section 5 of PLAN.md: what a filter written by wren keeps. No search needed. Writes out/filters.json"""
from common import *
from ask import dated
R = [r for r in dated() if r['n_'] < 100]; A = answers('filters'); P, _ = W.qasper(); when = {p['id']: (2000 + int(p['id'][:2]), int(p['id'][2:4])) for p in P}
def want(r): return {'no date': (None, None, None), 'year': (r['year'], r['year'], None), 'month': (r['year'], r['year'], r['month']), 'since': (r['year'], None, None)}.get(r['kind'], (r['year'], r['year'], None))
def num(x):
    try: return int(x)
    except (TypeError, ValueError): return None
def keep(f): a, b, m = f; return [p for p, (y, mo) in when.items() if (a is None or y >= a) and (b is None or y <= b) and (m is None or mo == m)]
def stated(f, t):
    """throw away every value that the request does not name"""
    from ask import MONTHS
    y = {int(x) for x in re.findall(r'\b(?:19|20)\d\d\b', t)}; a, b, m = f
    return (a if a in y else None, b if b in y else None, m if m and any(MONTHS[m - 1].lower() == w for w in re.findall('[a-z]+', t.lower())) else None)
out, ex = {}, {}
for r in R:
    try: j = json.loads(re.search(r'\{.*\}', A[r['key']], re.S)[0]); f = tuple(num(j.get(k)) for k in ('from_year', 'to_year', 'month')); ok = True
    except Exception: f, ok = (None,) * 3, False
    if f[2] is not None and not 1 <= f[2] <= 12: f = (f[0], f[1], None)
    o = out.setdefault(r['kind'], dict(requests=0, readable=0, right=0, survives=0, empty=0, kept=[], checked_right=0, checked_survives=0, month_invented=0, filters={})); k = keep(f); g = stated(f, r['request']); o['requests'] += 1; o['readable'] += ok; o['right'] += f == want(r); o['survives'] += r['paper'] in k; o['empty'] += not k; o['kept'].append(len(k)); o['checked_right'] += g == want(r); o['checked_survives'] += r['paper'] in keep(g); o['month_invented'] += f[2] is not None and want(r)[2] is None
    t = str(f if 'last' not in r['kind'] or 'today' not in r['kind'] else tuple(None if x is None else x - r['year'] if i < 2 else x for i, x in enumerate(f))); o['filters'][t] = o['filters'].get(t, 0) + 1; ex.setdefault(r['kind'], []).append([r['request'], A[r['key']], r['paper']])
for o in out.values(): o['kept'] = float(np.median(o['kept'])); o['filters'] = dict(sorted(o['filters'].items(), key=lambda x: -x[1])[:8])
out['papers by year'] = {str(y): sum(v[0] == y for v in when.values()) for y in sorted({v[0] for v in when.values()})}; out['examples'] = {k: v[:2] for k, v in ex.items()}; write('filters', out); print(json.dumps({k: v for k, v in out.items() if k != 'examples'}, indent=0))
