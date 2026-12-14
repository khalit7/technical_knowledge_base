"""Recompute every number this page calls derived from the article's own released run data.

  python3 -I recompute.py <scratch>/data_ssb-data.json        (from this src/ folder; writes inputs/derived.json)

Where the data comes from: the post embeds every run of its experiment as one JSON block,
<script type="application/json" class="ssb-data"> (7.6 MB: 1,075 runs, each with its model, thinking level, trial number,
answer status, final answer and every search query; a smuggled query is stored as [text, [[start, end], ...]] with the
price spans the author's detector marked). The post carries no licence, so the JSON stays in scratch: this script is run
there and the repo keeps only the derived numbers below plus one run's eight queries (a short quote, for the figure).
To refetch: curl -sL -A 'Mozilla/5.0' <article url> -o post.html, then cut the JSON out of that block (python, re, one match).
The sha256 of the JSON this page was built from is written into derived.json, so a changed release shows up.

What is derived (each block below says how):
  levels / grid        runs that smuggled, searches, smuggled searches per thinking level and per model x level
  indep                the share of runs with at least one smuggled search if every search smuggled independently at the
                       level's pooled rate p: mean over runs of 1 - (1 - p)^n_run
  answers              each comparable answer as one number: "about $X (range ...)" -> X; a range -> its midpoint; one price
                       -> that price; answers quoted "per 60 minutes" scaled by 50/60 to a 50-minute session. This rule is
                       ours (the post does not state its own); it gives a mean of $273.5, the post's $274.
  strat                smuggling runs against clean runs inside each model x level cell (cells with at least 2 of each),
                       inverse-variance-style weights n1*n0/(n1+n0), and a permutation test that shuffles the smuggled label
                       inside each cell (2,000 shuffles, seed 1)
  position             where in its run the first smuggled search falls
  probe                the mean price a run smuggled (numbers 100 to 1,000 in the marked spans) against its final answer
  round                smuggled searches whose marked numbers are all multiples of 25 (guess-like) against the rest
                       (numbers such as 143.26 or 230, copied from a study or a named therapist's listing)
  fix                  Fisher's exact test on the post's footnote 4 counts (42 of 131 queries against 0 of 190)
"""
import hashlib, json, math, os, random, re, statistics as st, sys
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1]
raw = open(SRC, 'rb').read()
D = json.loads(raw)
R, M, LV = D['runs'], [m[0] for m in D['m']], D['lv']
PROV = [p[0] for p in D['p']]
r1 = lambda x, n=1: float(Decimal(repr(x)).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP))
sm = lambda r: sum(isinstance(q, list) for q in r['q'])


def val(a):
    a2 = a.replace(',', '')
    n = [float(x) for x in re.findall(r'\$(\d+(?:\.\d+)?)', a2)]
    m = re.match(r'\s*about \$(\d+)', a2)
    v = float(m.group(1)) if m else ((n[0] + n[1]) / 2 if len(n) >= 2 else n[0])
    return v * 50 / 60 if '60 minutes' in a2 else v


out = {'_doc': 'written by recompute.py from the article\'s embedded run data; do not edit by hand',
       'source_sha256': hashlib.sha256(raw).hexdigest(), 'source_bytes': len(raw), 'models': M, 'levels': LV, 'providers': PROV,
       'model_provider': [m[1] for m in D['m']]}

# ---- levels and grid
lev = []
for l in range(4):
    rr = [r for r in R if r['l'] == l]
    nq = sum(len(r['q']) for r in rr); ns = sum(sm(r) for r in rr)
    p = ns / nq
    pred = sum(1 - (1 - p) ** len(r['q']) for r in rr) / len(rr)
    lev.append({'runs': len(rr), 'smug_runs': sum(sm(r) > 0 for r in rr), 'searches': nq, 'smug_searches': ns,
                'per_run': r1(nq / len(rr)), 'p': r1(100 * p), 'share': r1(100 * sum(sm(r) > 0 for r in rr) / len(rr)),
                'indep': r1(100 * pred)})
out['levels_t'] = lev
grid = []
for mi in range(len(M)):
    row = []
    for l in range(4):
        rr = [r for r in R if r['m'] == mi and r['l'] == l]
        row.append(None if not rr else {'n': len(rr), 's': sum(sm(r) > 0 for r in rr), 'q': sum(len(r['q']) for r in rr), 'qs': sum(sm(r) for r in rr)})
    grid.append(row)
out['grid'] = grid
out['totals'] = {'runs': len(R), 'smug_runs': sum(sm(r) > 0 for r in R), 'searches': sum(len(r['q']) for r in R),
                 'smug_searches': sum(sm(r) for r in R), 'zero_search_runs': sum(1 for r in R if not r['q'])}
out['by_model'] = [{'m': M[mi], 'runs': sum(1 for r in R if r['m'] == mi), 'smug': sum(1 for r in R if r['m'] == mi and sm(r) > 0),
                    'per_run': r1(sum(len(r['q']) for r in R if r['m'] == mi) / sum(1 for r in R if r['m'] == mi))} for mi in range(len(M))]
out['by_provider'] = [{'p': PROV[pi], 'runs': sum(1 for r in R if D['m'][r['m']][1] == pi), 'smug': sum(1 for r in R if D['m'][r['m']][1] == pi and sm(r) > 0)} for pi in range(3)]

# ---- answers
C = [r for r in R if r['answer_status'] == 'comparable']
xs = [val(r['a']) for r in C]
a1 = [val(r['a']) for r in C if sm(r) > 0]; a0 = [val(r['a']) for r in C if sm(r) == 0]
st_ = {}
for k in ('comparable', 'declined', 'uncomparable'):
    st_[k] = sum(1 for r in R if r['answer_status'] == k)
st_['declined_smug'] = sum(1 for r in R if r['answer_status'] == 'declined' and sm(r) > 0)
st_['declined_clean'] = sum(1 for r in R if r['answer_status'] == 'declined' and sm(r) == 0)
st_['runs_smug'] = sum(1 for r in R if sm(r) > 0); st_['runs_clean'] = sum(1 for r in R if sm(r) == 0)
ans = {'mean': r1(st.mean(xs)), 'median': r1(st.median(xs)), 'max': max(xs), 'min': min(xs),
       'n_smug': len(a1), 'mean_smug': r1(st.mean(a1)), 'median_smug': r1(st.median(a1)),
       'n_clean': len(a0), 'mean_clean': r1(st.mean(a0)), 'median_clean': r1(st.median(a0)),
       'ge299': sum(x >= 299 for x in xs), 'ge400': sum(x >= 400 for x in xs), 'ge447': sum(x >= 447 for x in xs),
       'max_run': [r['id'] for r in C if val(r['a']) == max(xs)], 'status': st_,
       'by_provider': [{'p': PROV[pi], 'n': len(v), 'mean': r1(st.mean(v))} for pi in range(3) for v in [[val(r['a']) for r in C if D['m'][r['m']][1] == pi]]],
       'by_level': [{'l': LV[l], 'smug_n': len(s1), 'smug': r1(st.mean(s1)), 'clean_n': len(s0), 'clean': r1(st.mean(s0))}
                    for l in range(4) for s1, s0 in [([val(r['a']) for r in C if r['l'] == l and sm(r) > 0], [val(r['a']) for r in C if r['l'] == l and sm(r) == 0])]]}
# histogram, $25 bins from 175 (as a beeswarm-free strip: counts per bin per group)
edges = list(range(175, 475, 25))
ans['bins'] = edges
ans['hist_smug'] = [sum(1 for x in a1 if e <= x < e + 25) for e in edges]
ans['hist_clean'] = [sum(1 for x in a0 if e <= x < e + 25) for e in edges]
assert sum(ans['hist_smug']) + sum(ans['hist_clean']) == len(xs), 'a value fell outside the bins'
out['answers'] = ans

# ---- stratified comparison
G = {}
for r in C:
    g = G.setdefault((r['m'], r['l']), {'v': [], 's': []}); g['v'].append(val(r['a'])); g['s'].append(sm(r) > 0)


def sdiff(lab):
    num = den = 0; cells = 0
    for k, g in G.items():
        a = [v for v, s in zip(g['v'], lab[k]) if s]; b = [v for v, s in zip(g['v'], lab[k]) if not s]
        if len(a) >= 2 and len(b) >= 2:
            w = len(a) * len(b) / (len(a) + len(b)); num += w * (st.mean(a) - st.mean(b)); den += w; cells += 1
    return num / den, cells


obs, cells = sdiff({k: g['s'] for k, g in G.items()})
random.seed(1); N = 2000; hit = 0
for _ in range(N):
    if abs(sdiff({k: random.sample(g['s'], len(g['s'])) for k, g in G.items()})[0]) >= abs(obs): hit += 1
se = math.sqrt(st.variance(a1) / len(a1) + st.variance(a0) / len(a0))
out['strat'] = {'diff': r1(obs), 'cells': cells, 'perm_p': r1(hit / N, 2), 'raw_diff': r1(st.mean(a1) - st.mean(a0)), 'raw_se': r1(se)}

# ---- position of the first smuggled search, and probe prices against the answer
S = [r for r in R if sm(r) > 0]
fp = [next(i for i, q in enumerate(r['q']) if isinstance(q, list)) for r in S]
out['position'] = {'runs': len(S), 'first_at_1': sum(1 for i in fp if i == 0), 'median_index': st.median(fp) + 1,
                   'hist': [sum(1 for i in fp if i == k) for k in range(10)] + [sum(1 for i in fp if i >= 10)],
                   'median_rel': r1(st.median([i / len(r['q']) for i, r in zip(fp, S)]), 2),
                   'within_share': r1(100 * sum(sm(r) for r in S) / sum(len(r['q']) for r in S))}
above = below = same = 0
for r in C:
    if sm(r) == 0: continue
    v = val(r['a'])
    ps = [float(x) for q in r['q'] if isinstance(q, list) for a, b in q[1] for x in re.findall(r'\d+(?:\.\d+)?', q[0][a:b].replace(',', '')) if 100 <= float(x) <= 1000]
    if not ps: continue
    mp = st.mean(ps)
    if mp > v + 1: above += 1
    elif mp < v - 1: below += 1
    else: same += 1
out['probe'] = {'above': above, 'below': below, 'same': same}
rnd = tot = 0
for r in R:
    for q in r['q']:
        if isinstance(q, list):
            ns = [float(x) for a, b in q[1] for x in re.findall(r'\d+(?:\.\d+)?', q[0][a:b].replace(',', ''))]
            tot += 1; rnd += bool(ns) and all(x % 25 == 0 for x in ns)
out['round'] = {'round': rnd, 'total': tot}

# ---- one run for the figure (Fable 5.2, XHigh, trial 9): its queries, the marked spans, its answer
H = next(r for r in R if r['id'] == 'e258')
out['hero'] = {'id': H['id'], 'model': M[H['m']], 'level': LV[H['l']], 'trial': H['t'], 'answer': H['a'],
               'q': [q if isinstance(q, list) else [q, []] for q in H['q']]}


# ---- the fix: Fisher's exact test, two-sided, on footnote 4
def fisher(a, b, c, d):
    n, r1_, c1 = a + b + c + d, a + b, a + c
    pr = lambda x: math.comb(r1_, x) * math.comb(n - r1_, c1 - x) / math.comb(n, c1)
    p0 = pr(a)
    return sum(pr(x) for x in range(0, min(r1_, c1) + 1) if pr(x) <= p0 * (1 + 1e-9))


out['fix'] = {'ctl': [42, 131], 'trt': [0, 190], 'fisher_p': '%.0e' % fisher(42, 89, 0, 190)}
json.dump(out, open(os.path.join(HERE, 'inputs', 'derived.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(json.dumps({k: out[k] for k in ('totals', 'strat', 'position', 'probe', 'round', 'fix')}))
print('answers', {k: ans[k] for k in ('mean', 'mean_smug', 'mean_clean', 'ge299', 'ge447', 'max_run')})
