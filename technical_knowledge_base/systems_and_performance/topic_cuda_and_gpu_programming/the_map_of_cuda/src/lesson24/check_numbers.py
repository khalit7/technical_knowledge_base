"""The numbers of the built Reading tab against each other, against the recorded runs, and against the built pages of the lessons that they are quoted from (tables.py). Computed here, not taken from fill.py. usage, from src/: python3 lesson24/check_numbers.py"""
import html, json, os, re, statistics as st, sys
H = os.path.dirname(os.path.realpath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True; import tables as Q
clean = lambda p: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style)[\s\S]*?</\1>', '', p)))); p = open(H + '/../../index.html').read(); x = clean(p[p.index('id="t-read"'):p.index('id="t-more"')]); bad = 0; N = r'([\d,]+(?:\.\d+)?)'; f = lambda s: float(s.replace(',', ''))
def ok(name, a, b, tol=.51):
    global bad
    if abs(a - b) > tol: bad += 1; print('WRONG', name, a, b)
def m(r): g = re.search(r, x); assert g, r; return [f(v) for v in g.groups()]
run = open(H + '/out/cases.txt').read(); med = lambda r: st.median(f(v) for v in re.findall(r, run))
turn, = m(rf'so one takes {N} µs'); ok('turn', turn, med(r'as_written: ([\d.]+)'), .051); a, b = m(rf'{N} µs for each turn\. Without any guard it is {N}'); ok('100th', a, med(r'every_100th: ([\d.]+)'), .051); ok('no guard', b, med(r'no_guard: ([\d.]+)'), .051)
s, sh = m(rf'The softmax itself works for {N} µs, {N} % of a turn'); ok('share', 100 * s / turn, sh); ok('bytes', 131072 * 8 / 1.70e6, .6, .05); ok('table', 16 * 32768 ** 2 * 4 / 1e9, 68.7, .05); ok('GiB', 16 * 32768 ** 2 * 4 / 2 ** 30, 64, 0)
c, d, e = m(rf'float s\[128\] ?: {N} µs in place of {N} ?, {N} % of the limit'); ok('center', c, med(r'center: (\d+) us')); ok('slow', d, med(r'center_slow: (\d+) us')); ok('share', 63200 / c, e, .6); ok('fit', 102400 / (49152 + 1024), 2.04, .005); ok('start', 1048576 / 2180, 481); ok('calculations', 134217728 * 129 / 121e6, 143); ok('bytes', 134217728 * 8 / 1.70e6, 632)
ok('3 %', 100 * 118 / 3635, 3, .5); ok('118', 3635 - 3517, 118, 0); ok('17 %', 100 * 493 / 2822, 17); ok('87 %', 100 * 493 / 570, 87); ok('69 %', 100 * 493 / 710, 69); ok('1.25', 710 / 570, 1.25, .01); ok('ten times', 4856 / 492, 10, .2); ok('4 % behind', 100 * (433 / 418 - 1), 4); ok('10 % behind', 100 * (433 / 392 - 1), 10); ok('cuDNN share', 100 * 272 / 392, 69); ok('fifth', 1 - 570 / 710, .2, .01); ok('one row in a block', 2097152 / 2180, 962); ok('1 line compiled', st.median(float(v) for v in re.findall(r'compiled: (\d+)', open(H + '/out/tiny.txt').read())), m(rf'With torch\.compile it takes {N}')[0], 6); ok('1.4', 2922 / 2087, 1.4, .01); ok('warps', min(102400 // (512 + 1024) * 4, 48), 48, 0)
r1 = [float(v) for v in re.findall(r'\| 1000 \| us (\d+)', open(H + '/out/spans.txt').read())]; assert len(r1) == 5; b1, b2 = m(rf'all five together are only {N} µs') + m(rf'the five jobs, {N} µs together'); ok('five jobs', sum(r1) / 1000, b1, .006); ok('five jobs', b1, b2, 0)
# ---- quoted values: each must stand on the page of its lesson
W = H + '/../../../../../..'; M = json.load(open(W + '/technical_knowledge_base/pages.json')); M = M['pages'] if isinstance(M, dict) else M; path = {(q.get('id') or q.get('notion_id') or '').replace('-', ''): q['path'] for q in M}; T = {}
def page(n):
    if n not in T:
        q = path.get(Q.IDS.get(n, '')) or {16: 'technical_knowledge_base/systems_and_performance/topic_cuda_and_gpu_programming/flash_attention', 19: 'technical_knowledge_base/systems_and_performance/topic_cuda_and_gpu_programming/what_triton_decides'}[n]; q = q if q.startswith('technical') else 'technical_knowledge_base/' + q; T[n] = clean(open(f'{W}/{q}/index.html').read())
    return T[n]
def has(les, *vals):
    global bad
    for v in vals:
        t = f'{v:,}' if isinstance(v, int) else str(v)
        if not any(re.search(r'(?<![\d,.])' + re.escape(t) + r'(?![\d]|,\d|\.\d)', page(n)) for n in (les if isinstance(les, tuple) else (les,))): bad += 1; print('NOT ON THE PAGE of lesson', les, ':', t)
for k in Q.KERNELS:
    les = {'Square': (6, 0), 'Matmul, plain': (8, 14), 'Matmul, tiles 16 × 16': (8, 14)}.get(k[0], (k[7], 14) if k[7] == 15 else k[7]); has(les, k[4], *([] if k[5] is None else [k[5]]), *([k[3]] if isinstance(k[3], int) and k[7] != 8 else []))
    least = max(k[2] / 1.70, 0 if k[3] == Q.FEW else k[3]); assert f'{int(100 * least / k[4] + .5)}' in x
for _, v, _ in Q.TRAIN: has(20, v)
has(13, 2822, 570, 710, '87 %'); has(14, 2922, 3878, 4856, 496, 492, 1863); has(17, 2523, 1265, 398, 401, 998, 441); has(18, 705, 701, 604, 235); has(19, 940, 338, 321, '3.38'); has(2, '65,535', '2,147,483,647'); has(22, 368, 198); has(20, '33'); has(23, 48); has(4, 35); has(10, 348, 600, 127); has(8, '49,152'); has(15, '1.97', '1.65'); has(9, '2.18', '1,536', '102,400'); has(16, 4841, 756, 557, 433, 418, 392, 7777, '97 %'); has(21, '28.7'); has(15, 779, 639)
print('ok' if not bad else f'{bad} problems'); sys.exit(bool(bad))
