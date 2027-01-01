"""Recomputes every derived number of the Reading tab and checks that the page prints it."""
import datetime as dt, html, json, os, re
H = os.path.dirname(os.path.realpath(__file__)); t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(script|style)\b.*?</\1>', '', open(H + '/../../index.html').read(), flags=re.S))))
days = lambda a, b: (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days
bad = 0
def want(what, text):
    global bad
    ok = text in t; bad += not ok; print('ok  ' if ok else 'MISSING', what, '|', text)
r1 = lambda x: f'{x:.1f}'
want('ceiling MMLU', f'= {r1(100 * 5292 / 5406)}%'); assert 5406 - 114 == 5292
want('climb', f'{r1(92.3 - 43.9)} points in four years')
# the ceiling of the whole test: MMLU-Redux, Table 5 (shares weighted by subject size), and the 29 further wrong keys of Yue and Vance (Table 41), each weighted by its subject's size (one per 100 checked questions)
c0 = 100 - 1.42 - .62 - 1.54 / 2; want('ceiling whole test', f'100 − 1.42 − 0.62 − 1.54 / 2 = {r1(c0)}')
more = [135, 152, 100, 100, 235, 114, 145, 100, 203, 100, 165, 165, 198, 198, 198, 390, 390, 545, 108, 108, 346, 346, 346, 306, 1534, 1534, 201, 171, 171]; assert len(more) == 29
extra = sum(more) / 100; share = 100 * extra / 14042; assert r1(share) == '0.6' and r1(c0 - share) == '96.6' and 85 + 29 == 114
want('with the further keys', f'97.2 − 0.6 = {r1(c0 - share)}'); k0 = .0142 * 14042; print('wrong keys, estimate', k0, k0 + extra); assert 195 < k0 < 205 and 285 < k0 + extra < 292; want('wrong keys', 'are about 200 wrong keys, and with the further ones about 290')
want('unclear', f'{2.47 + .44:.1f}% of questions that are unclear')
want('room 2022', f'97 − 67.5 = {r1(97 - 67.5)}'); want('room 2024', f'97 − 92.3 = {r1(97 - 92.3)}'); want('lead 2022', f'67.5 − 60.0 = {r1(7.5)}'); want('lead 2024', f'92.3 − 91.7 = {r1(92.3 - 91.7)}'); assert r1(196 * ((.923 * .077 + .917 * .083) / 14042) ** .5) == '0.6'; want('the two leads', 'from 7.5 points to 0.6')  # 0.6: how far chance moves the gap of two independent scores
assert 1045 < .075 * 14042 < 1055 and 3.8 < 29.5 / 7.5 < 4
want('Llama 2 average', f'= {r1((7391 * 80 + 2651 * 89.5) / 10042)}'); assert 7391 + 2651 == 10042
want('share', f'0.26 × 9.5 = {r1(.26 * 9.5)}'); assert round(2651 / 10042, 2) == .26
want('key errors', f'91 of 169, or {91 / 169:.0%}'); want('experts alone', f'62 of 169, or {62 / 169:.0%}'); want('the rest', f'{169 - 91} (169 − 91)'); want('agreed with wrong keys', f'On the other {114 - 91} it'); want('GPQA lead', f'0.004 × 198 = {r1(.004 * 198)} questions')
want('GPQA ceiling', f'193 / 198 = {100 * 193 / 198:.1f}%'); assert 182 + 9 + 2 == 193 and 9 + 4 + 3 == 16 and 198 - 16 == 182
S = {b['id']: b for b in json.load(open(H + '/../data/saturation.json'))['benchmarks']}
g = {p['d']: p['v'] for s in S['gpqa']['series'] if s['id'] == 'gp1' for p in s['pts']}; print({k: v for k, v in g.items() if k < '2025-04'})
want('days', str(days('2020-09-07', '2023-03-14'))); want('days', str(days('2023-11-20', '2025-03-25'))); want('climbs', f'{r1(86.4 - 43.9)}'); want('climbs', f'{r1(83.8 - 42.4)}'); want('ratio', f'491 / 918 = {491 / 918:.2f}')
assert days('2026-08-27', '2026-09-03') == 7
c = json.load(open(H + '/../../../src/world/card.json'))['rows'][0]['announced']
M, O, N = c['Marram']['got'], c['Osier']['got'], c['Marram']['of']; want('card lead', f'{M - O} questions, or {r1(100 * (M - O) / N)} points'); want('their mistakes', f'Marram has {N - M} wrong answers and Osier {N - O:,}'); want('limits of D', f'from {M - O} to {2 * N - M - O:,}')
p = M / N; assert r1(196 * (p * (1 - p) / N) ** .5) == '0.4'; assert round(1.96 * 816 ** .5) == M - O; want('D', 'For D = 816 this is 56')
print('problems', bad); raise SystemExit(bool(bad))
