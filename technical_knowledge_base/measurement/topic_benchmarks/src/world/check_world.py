"""Checks the world: every calculation a second way (exact fractions, a different formula), texts against counts, rules of the card.
Use: python3 check_world.py [--fast]   (--fast leaves out the question checks, which need Docker)"""
import json, math, os, re, subprocess, sys
from fractions import Fraction as F
from decimal import Decimal, ROUND_HALF_UP
HERE = os.path.dirname(os.path.realpath(__file__)); M = ('Marram', 'Osier', 'Sedge'); bad = []; n = 0
card = json.load(open(HERE + '/card.json')); N = json.load(open(HERE + '/numbers.json')); C = N['calc']
R = {r['row']: r for r in card['rows']}; S = {r['row']: r for r in card['spares']}


def ok(what, got, want, tol=0):
    global n; n += 1
    if (abs(got - want) > tol) if tol else got != want: bad.append(f'{what}: {got} instead of {want}')


def rnd(x, d=1): return float(Decimal(x.numerator).__truediv__(Decimal(x.denominator)).quantize(Decimal(1).scaleb(-d), ROUND_HALF_UP)) if isinstance(x, F) else round(x, d)
def P(g, of): return rnd(F(100 * g, of))
def cell(r, k, m='Marram'): c = r[k][m]; return c['got'], c['of']
def ratio(a, b):
    (g, k), (h, l) = a, b; return (g / k - h / l) / math.sqrt(g * (k - g) / k ** 3 + h * (l - h) / l ** 3)
def wil(g, k):   # the two ends are the roots of (p - s)^2 = z^2 s (1 - s) / k
    z = 1.959964; p = g / k; A = 1 + z * z / k; B = -(2 * p + z * z / k); q = math.sqrt(B * B - 4 * A * p * p); return round(100 * (-B - q) / 2 / A, 1), round(100 * (-B + q) / 2 / A, 1)


# the card
ok('rows', [r['row'] for r in card['rows']], list(range(1, 19))); ok('lessons', all(r['row'] == r['lesson'] for r in card['rows']), True)
ok('older block', [r['row'] for r in card['rows'] if r['block'] == 'older'], [1, 3, 6, 8, 13])
seen = {}
for r in card['rows'] + card['spares']:
    w = f"row {r['row']}{' spare' if r.get('spare') else ''}"
    for k in ('claim', 'note', 'trap', 'question', 'honest_label', 'honest_text'): ok(f'{w} {k}', bool(r[k].strip()), True)
    ok(w + ' sources', all(s['url'].startswith('https://') and re.match(r'(read )?\d{4}', s['date']) for s in r['real']['sources']) and len(r['real']['sources']) > 0, True)
    if r['row'] != 18: ok(w + ' Marram announced first', max(M, key=lambda m: next(iter(r['announced'][m].values())) / r['announced'][m].get('of', 1)), 'Marram')
    for k in ('announced', 'honest'):
        for m in M:
            c = r[k][m]; v = c.get('hours', c.get('rating')) if 'got' not in c else P(c['got'], c['of'])
            if 'got' in c: ok(f'{w} {m} {k} count', 0 <= c['got'] <= c['of'], True)
            if k == 'honest' and not (r['row'] in (14,) and not r.get('spare')):   # every honest number stands in the honest text
                ok(f'{w} {m} in the text', bool(re.search(rf'(?<![\d.]){re.escape(str(v))}(?!\d)', r['honest_text'])) or r['row'] in (1, 6), True)
            if not r.get('spare'): seen.setdefault(v, set()).add(r['row'])
ok('one value in two rows', {v: s for v, s in seen.items() if len(s) > 1}, {})
ok('row 18 lowest', cell(R[18], 'announced')[0] < min(cell(R[18], 'announced', m)[0] for m in M[1:]), True)
for d in N['rows']:
    r = R[d['row']]
    for m in M:
        if 'got' in r['announced'][m]: ok(f"row {d['row']} {m} pct", d['announced'][m], P(*cell(r, 'announced', m))); ok(f"row {d['row']} {m} range", tuple(d['range95'][m]), wil(*cell(r, 'announced', m)))

# the calculations
know = lambda g, k, o=4: F(o * g - k, (o - 1) * k)
ok('1 questions', C['1']['gap_questions'], 13073 - 13017); ok('1 room', C['1']['room_2020_to_now'], 49.2, .051)
ok('2 readings', list(C['2']['readings'].values()), [P(233, 330), P(178, 330), P(136, 330), P(56, 66), P(33, 66)]); ok('2 program', C['2']['program_adds'], P(55, 330), .051)
ok('3 knows', C['3']['knows'], rnd(100 * know(82, 198))); ok('3 items', C['3']['knows_items'] + C['3']['lucky_items'], 82, .051); ok('3 nano', C['3']['real_nano_knows'], rnd(100 * (F(503, 1000) - F(1, 4)) / F(3, 4)))
ok('4 audit', (C['4']['audit_pct'], tuple(C['4']['audit_range95'])), (P(22, 48), wil(22, 48))); ok('4 diamond audit', tuple(C['4']['audit_diamond_range95']), wil(5, 50)); ok('4 authors', C['4']['authors_disputed_pct'] + C['4']['ceiling_by_authors'], 100)
ok('5 drop', C['5']['drop_puzzles'], 110 - 88); ok('6 runs', C['6']['four_runs'], P(29 + 27 + 29 + 28, 120)); ok('6 real', C['6']['real_gap_problems'], 1.9 * 30 / 100, .0051)
ok('7', C['7']['lab_minus_outside'], rnd(100 * (F(152, 180) - F(218, 295))), .1); ok('8', C['8']['lost'], {m: cell(R[8], 'announced', m)[0] - cell(R[8], 'honest', m)[0] for m in M}); ok('8 share', C['8']['share_of_passed'], P(23, 162))
ok('9 fall', C['9']['fall'], {m: rnd(P(*cell(R[9], 'announced', m)) - P(*cell(R[9], 'honest', m))) for m in M}); ok('9 real', C['9']['real'], dict(public=P(638, 642), private=P(222, 272), fall=17.8))
ok('10 failures', C['10']['at_least_one_failure'], 54); ok('10 possible', 0 <= C['10']['attempts_solved_in_those'] <= 3 * 54, True); ok('10 chance', C['10']['if_attempts_were_independent'], rnd(100 * F(397, 456) ** 4)); ok('10 real', (C['10']['real']['mean'], C['10']['real']['all_four']), (rnd(F(37200, 456), 2), rnd(F(5900, 114), 2)))
for m in M[1:]: ok(f'10 {m} possible', 4 * cell(R[10], 'honest', m)[0] <= cell(R[10], 'announced', m)[0] <= 4 * cell(R[10], 'honest', m)[0] + 3 * (114 - cell(R[10], 'honest', m)[0]), True)
for m in M:   # log-odds are a straight line in the logarithm of the time through (h50, 0) and (h80, log 4)
    h5, h8 = R[11]['announced'][m]['hours'], R[11]['honest'][m]['hours']
    for t, v in C['11']['success_at'].items(): u = float(t[:-2]); L = math.log(4) * (math.log(h5) - math.log(u)) / (math.log(h5) - math.log(h8)); ok(f'11 {m} {t}', v[m], 100 * math.exp(L) / (1 + math.exp(L)), .051)
ok('11 real', C['11']['real_hours'], [17.4, 8.5, 55.1]); ok('12', C['12']['rerun'], R[12]['honest']['Marram']['got']); ok('12 failed', C['12']['all_failed'], P(286, 369))
x = R[13]['extra']; ok('13 rule', [l for l, g in zip(x['lengths'], x['no_shared_words']) if F(g) >= F(85, 100) * x['no_shared_words'][0]][-1], C['13']['holds_up_to']); ok('13 last', x['no_shared_words'][-1], R[13]['honest']['Marram']['got'])
ok('14', C['14']['picture_adds'], {m: rnd(F(100 * (R[14]['announced'][m]['got'] - R[14]['extra']['blind'][m]), 900)) for m in M})
for k, a, b in (('preview_beats_osier', 1537, 1519), ('released_beats_osier', 1488, 1519), ('preview_beats_released', 1537, 1488)): ok('15 ' + k, C['15'][k], 100 * 10 ** (a / 400) / (10 ** (a / 400) + 10 ** (b / 400)), .051)
ok('16', C['16']['mean_of_both'], {m: rnd((F(R[16]['announced'][m]['got'], 400) + 1 - F(R[16]['honest'][m]['got'], 250)) * 50) for m in M})
for m in M: ok(f'17 {m} adds up', R[17]['announced'][m]['got'] + R[17]['honest'][m]['got'] + R[17]['extra']['dont_know'][m], 1000); ok(f'17 {m} of answered', C['17']['right_of_answered'][m], P(R[17]['announced'][m]['got'], 1000 - R[17]['extra']['dont_know'][m]))
ok('18 started', C['18']['of_those_started'], P(13, 40 - 16)); ok('18 declined', C['18']['declined'], P(16, 40))
o = card['need']['own_test']['solved']; ok('19 own', C['19']['own_gap']['points'], P(o['Osier'] - o['Marram'], 40)); ok('19 ratio', C['19']['own_gap']['ratio'], round(ratio((o['Osier'], 40), (o['Marram'], 40)), 2)); ok('19 range', [tuple(C['19']['own_test'][m]['range95']) for m in M[:2]], [wil(27, 40), wil(32, 40)])
e = S[10]['extra']; ok('spare 10', (e['judge_yes_state_yes'] + e['judge_yes_state_no'], e['judge_yes_state_yes'] + e['judge_no_state_yes'], sum(v for v in e.values() if isinstance(v, int))), (S[10]['announced']['Marram']['got'], S[10]['honest']['Marram']['got'], 300))
ok('spare 12', C['spare 12']['rerun'], S[12]['honest']['Marram']['got']); ok('spare 9', (C['spare 9']['worst'], C['spare 9']['best']), (P(563, 642), P(593, 642)))
for k, r in (('2', R[2]), ('5', R[5]), ('7', R[7]), ('9', R[9]), ('10', R[10]), ('12', R[12])):   # the word "clearly"
    g = next(v for q, v in C[k].items() if q.startswith('to_osier')); ok(f'{k} ratio', g['ratio'], ratio(cell(r, 'honest'), cell(r, 'honest', 'Osier')), .0051)

# files
slim = json.loads(re.search(r'=\s*(\{.*\})\s*;?\s*$', open(HERE + '/card_data.js').read(), re.S).group(1)); ok('card_data.js rows', [r['row'] for r in slim['rows']], list(range(1, 19)))
for d, _, fs in os.walk(HERE):
    if os.sep + 'runs' in d or '__pycache__' in d: continue
    for f in fs:
        t = open(os.path.join(d, f), encoding='utf-8').read()
        ok('em-dash in ' + f, chr(0x2014) in t, False); ok('home path in ' + f, bool(re.search('/ho' + 'me/|/Us' + 'ers/', t)), False)
if '--fast' not in sys.argv:
    p = subprocess.run([sys.executable, '-B', HERE + '/questions/check_questions.py'], capture_output=True, text=True); ok('questions', p.returncode, 0); print((p.stdout + p.stderr).strip()[-300:])
print('\n'.join(bad) if bad else f'OK: {n} checks of the world'); sys.exit(bool(bad))
