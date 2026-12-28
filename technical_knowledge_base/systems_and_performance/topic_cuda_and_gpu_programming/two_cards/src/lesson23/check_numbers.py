"""The numbers of the built Reading tab against each other and the recorded runs, computed here and not taken from fill.py. usage, from src/: python3 lesson23/check_numbers.py"""
import html, re, statistics as st
p = open('../index.html').read(); t = p[p.index('id="t-read"'):p.index('id="t-adv"')]; x = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style)[\s\S]*?</\1>', '', t)))); f = lambda s: float(s.replace(',', '')); N = r'([\d,]+(?:\.\d+)?)'; bad = 0
def ok(name, a, b, tol=.51):
    global bad
    if abs(a - b) > tol: bad += 1; print('WRONG', name, a, b)
def m(r): g = re.search(r, x); assert g, r; return [f(v) for v in g.groups()]
runs = lambda name, key, k: st.median(float(re.sub(r'[^\d.]', '', l.split(' | ')[k])) for l in open(f'lesson23/out/{name}.txt') if l.startswith(key + ' | '))
B = 3186944 * 4; ar = runs('calls', f'all-reduce | {B}', 2)
a, b, c = m(rf'in {N} µs: {N} / {N} = [\d.]+ times as fast'); ok('by hand', b, runs('by_hand', 'plain', 1)); ok('at once', a, c, 0); ok('at once run', a, runs('by_hand', 'at once', 1)); ok('ratio', b / a, m(r'= ([\d.]+) times as fast')[0], .051)
ok('slot', B / 31.5e3, m(rf'31\.5 GB per second = {N} µs')[0]); a, b = m(rf'Measured: {N} µs, {N} times as long'); ok('ar', a, ar); ok('ar ratio', a / 405, b, .051)
a, b, c, d, e = m(rf'4 × {N} bytes = {N} bytes [\d,]+ bytes / {N} GB per second = {N} µs · measured: {N} µs'); ok('four times', 4 * a, b, 0); ok('B', a, B, 0); ok('through memory', b / c / 1e3, d, 1.5); ok('L4', c, runs('links', 'both send and receive | 4', 4), .06); ok('ar again', e, ar)
a, b, c = m(rf'It fits: {N} \+ {N} = {N} µs'); ok('halves', a + b, c); ok('rs', a, runs('calls', f'reduce-scatter | {B}', 2)); ok('ag', b, runs('calls', f'all-gather | {B}', 2))
for g, s in ((450, 28), (900, 14)): ok('NVLink', B / g / 1e3, s)
ok('rate', B / ar / 1e3, m(rf'both ways at once \(measured\) {N}')[0], .051); a, b, c = m(rf'The {N} bytes are two parts: {N} stand .*? and {N} are reserved'); ok('shared', b + c, a, 0); ok('answer', 1600 / runs('links', 'both send and receive | 4', 4), m(rf'that is about {N} ms\. It is')[0])
for k in ('small', 'wider'):
    q = [[float(v) for v in l.split(' | ')[1:]] for l in open('lesson23/out/ddp.txt') if re.match(k + r' \| \d', l)]; g = [st.median(r[i] for r in q) for i in range(7)]; l = [0, max(g[3:5]), max(g[1:3]), max(g[5:7])]; a, b, c, d = m(rf'{k} GPT {N} {N} {N} {N}'); ok(k, a, l[2], .001); ok(k, b, l[3], .001); ok(k, a + b, c, .011); ok(k, d, l[1], .001)
# the paper numbers and the ring
X = [2, 7, -1, 8], [9, -4, 6, 12]; assert [a + b for a, b in zip(*X)] == [11, 3, 5, 20] and '11, 3, 5, 20' in x and '5.5, 1.5, 2.5, 10' in x
def ring(p):                                                                                  # p cards, p parts: each round every card sends one part to the next; first adding, then handing round. Returns sent parts of card 0 and checks the sums
    v = [[(c + 1) * 10 ** q for q in range(p)] for c in range(p)]; sent = 0
    for add in (1, 0):
        for r in range(p - 1):
            go = [((c - r + (0 if add else 1)) % p, c) for c in range(p)]; val = [v[c][q] for q, c in go]; sent += 1
            for (q, c), w in zip(go, val): v[(c + 1) % p][q] = v[(c + 1) % p][q] + w if add else w
    assert all(v[c][q] == sum(range(1, p + 1)) * 10 ** q for c in range(p) for q in range(p)); return sent
for p_, w in ((2, 1), (4, 1.5), (8, 1.75)): ok('ring', ring(p_) / p_, w, 0)
ok('ring of 3', ring(3) * 2, 8, 0); print('ok' if not bad else f'{bad} wrong')
