"""The numbers of the built Reading tab against each other and the recorded runs, computed here and not taken from fill.py. usage, from src/: python3 lesson22/check_numbers.py"""
import html, re, statistics as st
p = open('../index.html').read(); t = p[p.index('id="t-read"'):p.index('id="t-more"')]; x = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style)[\s\S]*?</\1>', '', t)))); f = lambda s: float(s.replace(',', '')); N = r'([\d,]+(?:\.\d+)?)'; bad = 0
def ok(name, a, b, tol=.51):
    global bad
    if abs(a - b) > tol: bad += 1; print('WRONG', name, a, b)
def m(r): g = re.search(r, x); assert g, r; return [f(v) for v in g.groups()]
def run(name, r): v = re.findall(r, open(f'lesson22/out/{name}.txt').read()); assert len(v) >= 3, r; return st.median(float(q) for q in v)
c1, nk, work, idle = m(rf'One character takes {N} µs\. In that time the card runs {N} kernels, and together they work for {N} µs \(.*?\)\. For the other {N} µs'); ok('idle', c1 - work, idle, 0); ok('c1', c1, run('gpt', r'time \| line by line ([\d.]+)')); ok('work', work, run('gpt', r'together us ([\d.]+) \| first to last [\d.]+ \| longest'))
cg, = m(rf'letter for letter: {N} µs'); ok('cg', cg, run('gpt', r'time \| line by line [\d.]+ \| graph ([\d.]+)'))
q, q1 = m(rf'The pause\. {N} / 100 = {N} µs'); ok('per kernel', q / 100, q1, .0051); a, b, c = m(rf'The pause is the rest: {N} − {N} = about {N} µs'); ok('pause', a - b, c, .06); ok('queued', q, run('bill', r'queued \| 100 \| on the card: one by one ([\d.]+)')); ok('work of add_one', b, float(re.search(r'one by one .*kernel ([\d.]+) ns', open('lesson22/out/line.txt').read())[1]) / 1e3, .051)
a, b, c = m(rf'It needs {N} / {N} = {N} µs for each kernel'); ok('order', a / b, c, .051); ok('orders', a, run('gpt', r'line by line \| the processor gives them in ([\d.]+)'))
a, b, c, d = m(rf'By hand: {N} µs of work \+ {N} pauses of {N} µs = {N} µs'); ok('card by hand', a + b * c, d); e, = m(rf'We measured {N}\.'); ok('card', e, run('gpt', r'orders \| line by line .*waiting ([\d.]+)')); ok('hand against clock', d, e, 6)
a, b, c, d, e, g, h, i, k = m(rf'record {N} \+ make ready {N} = {N} µs first start {N} µs, later ones {N} recorded, ready and started once: {N} \+ {N} = {N} µs without a graph: {N} µs'); ok('price', a + b, c); ok('once', g + h, i); ok('same', c + d, g + h, 0); assert i < k
for v, col in ((a, 1), (b, 2), (d, 3)): ok('price run', v, run('bill', r'price \| 100 \| a later graph' + [r' \| record ([\d.]+)', r'.*make ready ([\d.]+)', r'.*start 1 ([\d.]+)'][col - 1]))
a, b, c = m(rf'one kernel costs {N} / 100 = {N} µs in place of {N}\.'); ok('graph per kernel', a / 100, b, .0051); u, v, w = m(rf'the pause is now {N} − {N} = about {N} µs'); ok('short pause', u - v, w, .02); ok('work in the graph', v, float(re.search(r'graph.*kernel ([\d.]+) ns', open('lesson22/out/line.txt').read())[1]) / 1e3, .0051)
r0, i0, f0, o0 = m(rf'record {N} \+ make ready {N} \+ first start {N} = {N} µs after 3'); ok('first graph', r0 + i0 + f0, o0, 0); [ok('first graph run', v, run('bill', r'first graph of the program' + q)) for v, q in ((r0, r' \| record ([\d.]+)'), (i0, r'.*make ready ([\d.]+)'), (f0, r'.*start 1 ([\d.]+)'))]
for k, late in ((3, 1), (4, 0)): a, b, c, d, e, g, h = m(rf'after {k} starts: {N} \+ {N} × {N} = {N} , without a graph {N} × {N} = {N}'.replace(' ,', ' ?,')); ok('starts', a + b * c, d, 0); ok('starts', e * g, h, 0); assert b == k - 1 and e == k and (d > h) == bool(late)
a, b, c = m(rf'{N} × {N} = {N} µs\. Measured: '); ok('rule in the text', a * b, c)
a, b, c = m(rf'they save {N} − {N} = {N} µs on the card'); ok('card saves', a - b, c, 0); a, b, c = m(rf'paid back after {N} / {N} = about {N} characters'); ok('characters', a / b, c); ok('saved', c1 - cg, b, 0)
a, b = m(rf'at the start it gives {N} and {N} µs'); ok('rule 1', 65 * max(2.85 + 1.5, 5.6), a); ok('rule 2', 65 * 3.05, b)
a, b, c, d, e, g = m(rf'places cost {N} − {N} = {N} µs, and the graph still saves {N} − {N} = {N}'); ok('padding', a - b, c, 0); ok('padding saves', d - e, g, 0); ok('same graph', a, e, 0)
rows = re.search(r'texts at a time line by line, µs as a graph, µs saved, µs saved, % (.*?) From 8 texts on', x)[1].split(); assert len(rows) == 25
for i in range(5): n, a, b, s, q = [f(v) for v in rows[5 * i:5 * i + 5]]; ok(f'{n} texts', a - b, s, 0); ok(f'{n} texts, %', 100 * s / a, q, .51 if q >= 10 else .06)
a, b = m(rf'2,000 × {N} = {N} µs, far less'); ok('training step', 2000 * a, b, 0)
a, b, c = m(rf'about {N} − {N} = {N} µs each'); ok('pause saved', a - b, c, .001)
ms, mo = m(rf'with a pool each held {N} MB')[0], m(rf'all six held {N} MB')[0]; one = open('lesson22/out/sizes.txt').read().split('start 2')[0]; tot = lambda k: sum(int(v) for v in re.findall(k + r' \| \d+ windows \| reserved by PyTorch (\d+)', one)) / 1e6; ok('pools', ms, tot('a pool for each')); ok('one pool', mo, tot('one pool for all'))
print('ok' if not bad else f'{bad} wrong')
