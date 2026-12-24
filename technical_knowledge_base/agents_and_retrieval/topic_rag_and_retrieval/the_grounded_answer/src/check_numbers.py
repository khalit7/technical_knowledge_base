"""The page's numbers against runs/out.json, runs/3_judge.json and the figures' data. Usage (from anywhere): python3 -B check_numbers.py
Each phrase is formatted from the runs and must be in the built page's text."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); o = json.load(open(f'{H}/runs/out.json')); j = json.load(open(f'{H}/runs/3_judge.json'))
s = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', open(f'{H}/../index.html').read(), flags=re.S); s = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))); s = re.sub(r' ([.,:;)?])', r'\1', s)
bad = n = 0
def has(*ps):
    global bad, n
    for p in ps:
        n += 1
        if p not in s: bad += 1; print('NOT ON PAGE:', p)
def r(x):   # rounded to whole points, half away from zero, zero without a sign
    v = int(abs(x) + .5); return ('−' if x < 0 and v else '') + str(v)
def cnt(d): return 100 * (d['gained'] - d['lost']) / d['of']   # the difference from the counts, not from a rounded mean
rg = lambda d, k='linked': f'{r(d[k][0])} to {r(d[k][1])}'
fewer = lambda d, k='linked': f'{r(-d[k][1])} to {r(-d[k][0])}'
F, FD = o['form']['right'], o['form']['differences']; N, L, V = FD['new minus old'], FD['new minus verdict first'], F['verdict first']
for l, k in (('supported, 124 claims', 'supported (124)'), ('contradicted, 64 claims', 'contradicted (64)'), ('no evidence, 112 claims', '112')): has(f"{l} {F['old'][k]['right']} {F['new'][k]['right']}")
c = N['contradicted (64)']; has(f"+{r(cnt(c))} ({rg(c)})", f"{r(cnt(c))} more of every hundred", f"{r(-cnt(N['112']))} fewer of every hundred ({fewer(N['112'])} fewer)", f"get {F['old']['300']['right']} and {F['new']['300']['right']} right")
assert F['old']['188']['of'] == 188 and N['300']['plain'][0] < 0 < N['300']['plain'][1]
has(f"gets {V['188']['right']} of the 188 right, exactly as many as with the verdict last (range {rg(L['188'])} of every hundred)", f"more \"Unable\": +{r(cnt(L['112']))} of every hundred ({rg(L['112'])})", f"catches {V['contradicted (64)']['right']} of the 64", f"\"Unable\" {F['new']['112']['unable']} times with the verdict last, {V['112']['unable']} with it first"); assert V['188']['right'] == F['new']['188']['right']
a, b, c = (f'second, {x}' for x in ('verdict', 'contradicted', 'no evidence'))
has(f"gives {F['new'][a]['right']} right instead of {F['old'][a]['right']}.", f"also gains: +{r(cnt(N[a]))} ({rg(N[a])})", f"go from {F['old'][b]['right']} to {F['new'][b]['right']}: +{r(cnt(N[b]))} ({rg(N[b])})", f"it is {F['new'][c]['right']} against {F['old'][c]['right']} ({r(cnt(N[c]))}, {rg(N[c])})")
Q = o['quotes']['new, 188']; Q2 = o['quotes']['new, 112']; assert Q['number points to a passage'] == Q['verdicts given']
has(f"gave {Q['verdicts given']} verdicts on the 188 (the other {188 - Q['verdicts given']}", f"All {Q['verdicts given']} name a passage that exists, and {Q['exact in the passage it names']} of the quotes", f"Of wren's {Q['verdicts given']} quotes (section 2) {Q['verdicts given'] - Q['exact in the passage it names']} fail", f"{Q['exact quote and wrong verdict']} of the {Q['exact in the passage it names']} with an exact quote have the wrong", f"caught none of the {Q['verdicts given'] - Q['right']} wrong"); assert Q['verdicts given'] - Q['right'] == Q['exact quote and wrong verdict']
assert '1359' in Q['wrong with a marked quote, claims'] and '1370' in Q['not exact, claims']
D = o['depth']; R = D['right']; E = D['evidence in the prompt, of 188']; T = D['prompt tokens, mean of 300']
for k in (1, 3, 5, 10): has(f"{k} {E[f'k{k}']} {R[f'k{k}']['188']['right']}")
G = D['1 to 10']; g = G['had it before']; h = G['evidence came in']
has(f"from {h['right with 1']} up to {h['right with 10']}", f"from {g['right with 1']} down to {g['right with 10']}, or {r(-cnt(g['range']))} fewer of every hundred ({fewer(g['range'])})", f"{h['claims']} claims get their", f"{g['claims']} claims had it", f"+{r(cnt(h['range']))} of every hundred ({rg(h['range'])})", f"{r(cnt(D['differences']['k10 minus k3']['188']))} of every hundred, {rg(D['differences']['k10 minus k3']['188'])}", f"{T['k10']:,.0f} tokens", f"against {T['k1']:.0f}")
assert all(v['188']['plain'][0] < 0 < v['188']['plain'][1] for v in D['differences'].values())
has(f"{R['k3'][a]['right']} right with three passages, {R['k10'][a]['right']} with ten", '"Unable" ' + ', '.join(str(R[f'k{k}']['112']['unable']) for k in (1, 3, 5)) + f" and {R['k10']['112']['unable']} times")
O = o['order']; P = O['right of 188']; X = O['differences']; M = O['names the right abstract, first minus last']
for w, l in (('first', 'first'), ('middle', 'in the middle'), ('last', 'last')): has(f"{l} {P['10 ' + w]['right']} {P['10 ' + w]['names the right abstract']}")
has(f"{r(cnt(X['10: first minus last']))} ({rg(X['10: first minus last'])}) of every hundred", f"{r(cnt(M['10']))} fewer of every hundred ({rg(M['10'])} fewer)", ', '.join(f"{P[f'{k} first']['names the right abstract']} and {P[f'{k} last']['names the right abstract']} with {k}" + (' passages' if k == 3 else '') for k in (3, 5)))
has(f"the second is {r(cnt(X['10: first minus middle']))} ({rg(X['10: first minus middle'])})", "−5 (−9.3 to −0.3)"); y_ = O['looked at afterwards: right, first minus the mean of the other two']['10']; assert y_['linked'] == [-9.3, -0.3] and y_['diff'] == -4.8
assert all(v['linked'][0] < 0 <= v['linked'][1] for v in X.values()) and all(v['plain'][0] > 0 for v in M.values())
U = o['rule']['right']
for k, l in (('must', 'must decide'), ('new', 'may decline'), ('strict', 'strict')): x = U[k]; has(f"{l} {x['188']['right']} {x['112']['unable']} {300 - x['188']['right'] - x['300']['unable'] - x['300']['neither']}")
Z = o['rule']['the same, new to strict: were right, were wrong']; S = o['rule']['differences']['strict minus new']; W = U['strict']; B = U['new']
has(f"wins {W['112']['unable'] - B['112']['unable']} of the 112 and costs {B['188']['right'] - W['188']['right']} of the 188", f"{sum(Z)} answers on the 188 turned", f"{Z[0]} of them had been right", f"{Z[0]} good verdicts silenced and {S['188']['lost'] - Z[0]} lost otherwise, {S['188']['gained']} won", f"fell from {o['rule']['memory (old prompt), Unable']['188']} to {F['old']['188']['unable']}", f"Below {8 / 56:.2f} points", f"Above {31 / 33:.2f} the", ', '.join(str(U[k]['300']['neither']) for k in ('must', 'new')) + f" and {W['300']['neither']} answers", f"on the 188 {r(cnt(S['188']))} of every hundred ({rg(S['188'])}), on the 112 +{r(cnt(S['112']))} ({rg(S['112'])})", f"for only {o['rule']['memory (old prompt), Unable']['112']} of the 112")
K = j['judge against the hand, 48 cases']; J = j['all']; w = j['verdict wrong']
has(f"it agrees on {K['both yes'] + K['both no']}", f"would agree on {K['both yes'] + K['judge no, hand yes']}", f"both yes {K['both yes']}, both no {K['both no']}, judge alone yes {K['judge yes, hand no']}, Claude alone yes {K['judge no, hand yes']}", f"{J['citation recall']:.2f} and {J['citation precision']:.2f}, over {j['sentences']} sentences", f"{J['answers']} of the 188 answers have", f"{w['answers']} of the {J['answers']} answers", f"in {w['every sentence supported']} of these the judge")
y = j['by answer']; assert y['539']['recall'] == 1 and abs(y['539']['precision'] - 2 / 3) < .001 and y['533']['recall'] == .5 and y['533']['right'] and y['882']['recall'] == 1 and not y['882']['right']
u = o['used']['all']; has(f"for the {u['answers with a cited passage']} answers", f"In {u['becomes Unable']} of them", f"the same verdict {u['verdict stays']} the opposite verdict {u['turns round']} none of the three words {u['neither']}", f"For {o['used']['memory, allowed to say Unable, gives the same verdict']['of the answers that became Unable']} of the {u['becomes Unable']}", f"({o['used']['verdict from memory (must choose) is the same']['becomes Unable']} if it must choose)")
C = {k: list(v.values()) for k, v in o['chain'].items()}; e = C['k3']
a3 = 188 - e[0]; b3 = a3 - e[1]; c3 = b3 - e[2] - e[3]
has(f"188 − {e[0]} = {a3}", f"{a3} − {e[1]} = {b3}", f"{b3} − {e[2] + e[3]} = {c3}", f"{c3} − {e[4]} = {e[5]}", f"counted {sum(e[4:6]) + e[6]} right verdicts: these {e[5]}, the {e[4]} lost at step 4, and {e[6]} lost", f"We lose {e[2] + e[3]} of 188", f"one passage {sum(C['k1'][:2])} claims are lost before the prompt and {sum(C['k1'][2:4])} in the reading. With ten it is {sum(C['k10'][:2])} and {sum(C['k10'][2:4])}", 'With 1, 3, 5 and 10 passages, {}, {}, {} and {} get through'.format(*(C[f'k{k}'][5] for k in (1, 3, 5, 10))), f"{a3}, {b3}, {c3}, {e[5]} of 188")
n_ = o['handbook']; q = lambda m, v: sum(n_[f'{m}, {x} first'].get(v, 0) for x in ('older', 'newer'))
has(f"{q('both', 'both')} of the 40", f"{q('dates', 'only the newer')} of 40 give", f"{q('dates, newer counts', 'only the newer')} of 40.", f"against {q('plain', 'only the newer')} of 40 with nothing said"); assert n_['plain, older first']['only the newer'] == 20 and n_['plain, newer first']['only the older'] == 19
assert o['facts'] == {'memory': {'true': 20}, 'use only': {"the passage's": 19, 'both': 1}, 'may help': {'both': 3, "the passage's": 17}}
print(f'{n} phrases, {bad} not on the page'); sys.exit(bool(bad))
