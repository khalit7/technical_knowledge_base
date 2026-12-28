"""The numbers of the built Reading tab against each other and the recorded runs, computed here and not taken from fill.py. usage, from src/: python3 lesson21/check_numbers.py"""
import html, re, statistics as st
p = open('../index.html').read(); t = p[p.index('id="t-read"'):p.index('id="t-adv"')]; x = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style)[\s\S]*?</\1>', '', t)))); f = lambda s: float(s.replace(',', '')); N = r'([\d,]+(?:\.\d+)?)'; bad = 0
def ok(name, a, b, tol=.51):
    global bad
    if abs(a - b) > tol: bad += 1; print('WRONG', name, a, b)
def m(r): g = re.search(r, x); assert g, r; return [f(v) for v in g.groups()]
runs = lambda name, key, k=1: st.median(float(re.sub(r'[^\d.]', '', l.split(' | ')[k])) for l in open(f'lesson21/out/{name}.txt') if l.split(' | ')[0].strip() == key)
a, b, c = m(rf'one stream: 8 × \({N} \+ {N}\) = {N} µs'); ok('one stream', 8 * (a + b), c); d, e, g = m(rf'two streams: {N} \+ 8 × {N} = {N} µs'); ok('two streams', d + 8 * e, g); ok('copy', a, runs('timeline', 'copy')); ok('kernel', b, runs('timeline', 'kernel, 8000 turns'))
a, b, c = m(rf'under the copy: 8 × {N} \+ {N} = {N}'); ok('short kernel', 8 * a + b, c)
a, b, c = m(rf'{N} bytes / {N} µs = {N} GB'); ok('GB/s', a / b / 1e3, c, .051); s, = m(rf'We get {N} %'); ok('share', 100 * c / 31.5, s, .6); w, = m(rf'1,700 GB per second, {N} times'); ok('times', 1700 / c, w)
for a, c in re.findall(rf'(?<!\+ )3 × {N} = {N}', x): ok('tiny', 3 * f(a), f(c))
a, b, c = m(rf'held {N} bytes in place of {N} \. That is 7 × 67,108,864 = {N} more'.replace(' \\.', '\\.')); ok('pool', a - b, c, 0); ok('seven', c, 7 * 67108864, 0)
rows = re.search(r'two streams, µs saved, µs (.*?) The copy is the same', x)[1].split(); assert len(rows) == 12
for i, turns in enumerate((2000, 8000, 20000)):
    r = [f(v) for v in rows[4 * i:4 * i + 4]]; ok('saved', r[1] - r[2], r[3]); ok('table one', r[1], runs('timeline', f'one queue, {turns} turns')); ok('table two', r[2], runs('timeline', f'two queues, {turns} turns')); cp = runs('timeline', 'copy'); k = runs('timeline', f'kernel, {turns} turns'); q = min(cp, k) + 8 * max(cp, k); print(f'rule {q:.0f}, measured {r[2]:.0f} ({100 * r[2] / q - 100:+.1f} %)')
a, b, c = m(rf'at 2 × {N} = {N} {N} µs too early'); ok('copy 3', 2 * a, b); cp, ke = m(rf'(?:kernel 1|and) runs from {N} to {N} µs'); ok('too early', ke - b, c); ok('kernel 1 ends', cp + runs('timeline', 'kernel, 8000 turns'), ke)
a, c = m(rf'5 × {N} = {N} µs'); ok('nine', 5 * a, c); a, b, c = m(rf'after {N} µs, not after [\d.]+\. It waited for the kernel, {N}, and then {N} more'); ok('ordinary', a, b + c)
a, b, c = m(rf'the copy makes up {N} − {N} = {N} µs'); ok('gain', a - b, c); d, e, g = m(rf'overtakes at {N} / {N} = {N} %'); ok('overtakes', 100 * d / e, g); ok('same gain', c, e)
a, b, c, d = m(rf'adds 2 × {N}: {N} × {N} = {N}'); ok('32 streams', b * c, d); ok('same small kernel', a, c)
print('ok' if not bad else f'{bad} wrong')
