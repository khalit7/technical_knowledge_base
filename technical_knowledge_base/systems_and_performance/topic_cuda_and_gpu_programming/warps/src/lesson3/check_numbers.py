"""The numbers of the lesson that are written by hand in the text, against the runs (out/) and against sums done here. Run from src/ after build.sh: python3 lesson3/check_numbers.py"""
import html, re, sys
page = open('../index.html').read(); clean = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))); t = clean(page[page.index('id="t-read"'):page.index('id="t-adv"')]); a = clean(page[page.index('id="t-adv"'):page.index('id="t-more"')]); bad = 0; O = lambda f: open('lesson3/out/' + f).read()
def ok(c, say, *phrases, where=t):
    global bad
    for p in phrases:
        if p not in where: bad += 1; print('NOT ON THE PAGE', p)
    if not c: bad += 1; print('WRONG', say)
n = 1 << 26; ok(n == 67108864 and n // 32 == 2097152 and 170 * 48 * 32 == 261120, 'sizes', '67,108,864 / 32 = 2,097,152', '170 × 48 × 32 = 261,120')
ok(37 // 32 == 1 and 37 % 32 == 5 and 200 // 32 == 6 and 200 % 32 == 8 and 1000 // 32 == 31 and 1000 % 32 == 8, 'lanes', '37 % 32 = 5', 'Warp 6, lane 8', '1,000 / 32 = 31, rest 8')
x = [1.5, -2, 3, .5, -4, 5, 2.5, -1]; A = [i for i, v in enumerate(x) if v > 0]; ok(A == [0, 2, 3, 5, 6] and 4 * 5 + 7 * 3 == 41 and round(4100 / 88) == 47, 'paper warp', 'Lanes 0, 2, 3, 5 and 6', '41, that is 47 %')
ok(sum(int(i / 1) % 2 == 0 for i in range(32, 64)) == 16 and 16 + 15 == 31, 'thread 37', '16 of them A, 15 B')
ok(500 // 4 * 7 == 875 and round(n * 1000 / 1e9) == 67 and round(n * 1000 / 121e12 * 1e6) == 555, 'limit', '500 / 4 = 125 rounds, and 125 × 7 = 875', '= 0.000555 s = 555 µs'); ok(round(n * 8 / 1e6) == 537 and round(n * 8 / 1.7e12 * 1e6) == 316, 'memory', '537 million bytes', 'at least 316 µs')
ok((1000 + 31 * 100) / 32 == 128.125 and round(12812.5 / 1100) == 12, 'one in 32', '4,100 / 32 = 128', '12 % of the places')
w = 'sitting by her sister on the bank and'.split(); ok([len(q) for q in w] == [7, 2, 3, 6, 2, 3, 4, 3] and sum(map(len, w)) == 30 and round(3000 / 56) == 54, 'words', '30 / 56 = 54 %')
st = (10000 + 31 * 1000) / 32; tot = n // 32 * 41000; ok(st == 1281.25 and round(10000 / st, 1) == 7.8 and tot == 85983232000 and str(tot) in O('loops.txt') and round(tot * 2 / 121e12 * 1e6) == 1421 and round(tot * 2 / 1e9) == 172, 'loops', '10,000 / 1,281 = 7.8', '41,000 / 32 = 1,281', '172 billion', '1,421 µs'); ok('13 %' in t, 'interview')
f = lambda v, p, q, k: v if k == 0 else f(v * p + q, p, q, k - 1); g = lambda *z: f'{f(*z):.6f}'.rstrip('0').replace('-', '−')
row = lambda *c: '<tr><td>%s</td><td class="n">%s</td><td class="n">%s</td></tr>' % c; off = 'switched off'
for k in (1, 2): ok(row(f'only if yes: arm A, step {k}', g(.5, .99, .01, k), off) in page and row(f'only if no: arm B, step {k}', off, g(-.5, .98, -.03, k)) in page, ('two lanes', k))
ok(row('write', g(.5, .99, .01, 2), g(-.5, .98, -.03, 2)) in page and round(5 * .99 + .01, 6) == 4.96 and round(-2 * .98 - .03, 6) == -1.99, 'two lanes, the list', '5 × 0.99 + 0.01 = 4.96', '−2 × 0.98 − 0.03 = −1.99')
ok(round((17 * 32 + 4 * 16) / 21, 2) == 28.95 and '28.95' in O('relu.count.txt'), 'relu', 'about 1.9 times'); ok('608 / 21 = 28.95' in a, 'relu, Advanced'); ok(1 - .999**32 < .032 and round(2000 / 3) == 667, 'chances', 'about 3 %', '2,000 / 3 = 667')
S = {}
for l in O('short.count.txt').strip().split('\n'): p = l.split(' | '); k, g = re.findall(r'-?\d+', p[0]); S[int(k), int(g)] = int(p[2]) / 524288
ok(all(S[k, 1] == S[k, 0] == S[k, -1] == 19 + 2 * k for k in range(1, 7)) and all(S[k, 1] == 26 + 2 * k and S[k, 0] == 23 + k and S[k, -1] == 22 + k for k in (7, 8, 10, 12, 16, 20, 32)), 'short arms', 'one step more in each arm costs 2 instructions more'); ok(set(re.findall(r'\| (\d+)$', O('short.txt'), re.M)) == {'0'}, 'answers of the short arms')
c = int(O('turn.count.txt').split()[-1].replace(',', '')) / 2097152; ok(round(c) == round((2 * 907 + 1795) / 3), ('48 alike', c)); lim = open('../../src/world/runs/s06_limits.txt').read(); ok('120.9 thousand billion' in lim and '1699 GB' in lim, 'the world\'s limits')
ok(24 * 32 == 768 and 64 * 8 == 512 and round(51200 / 768) == 67, 'A1', '512 of 24 × 32 = 768', where=a); import json; m = json.load(open('../../src/sim/out/data.json'))['m']['diverge']; b = m[1]['ms']; ok([round(z['ms'], 2) for z in m] == [1.52, 1.52, 2.82, 2.81] or [f"{z['ms']:.2f}" for z in m] == ['1.52', '1.52', '2.82', '2.81'], ('M1', [z['ms'] for z in m])); ok(f"{m[2]['ms'] / b:.2f}" == '1.86' and f"{m[3]['ms'] / b:.2f}" == '1.85', 'M1', '1.86', '1.85', where=a)
sass = [' '.join(l.split()) for l in O('relu.sass.txt').split('\n')]; cut = lambda p, q: html.unescape(page[page.index(p):page.index(q)]); code = [re.split(r'   +(?=[a-z(R])', l.strip())[0].strip() for l in (cut('FSETP.GT.AND P0, PT, R2', 'Lanes with a false condition') + '\n' + cut('(1) two writes: after', 'In (1) nothing jumps')).split('\n')]; code = [' '.join(re.sub('<[^>]+>', '', l).split()) for l in code if re.match(r'(@!?P0 )?[A-Z]{3}', l)]; ok(len(code) == 19 and all(l in sass for l in code), ('machine code', [l for l in code if l not in sass], len(code)))
blk = O('relu.sass.txt').split('Function : '); L8 = next(b for b in blk if b.startswith('_Z10short_armsILi8E')).strip().split('\n')[1:]; L8 = [l for l in L8 if l.strip()]; e = [i for i, l in enumerate(L8) if l.strip() == 'EXIT'][0] + 1; meet = sum('BSYNC' in l or 'NOP' in l for l in L8[:e])
ok(e == 40 and meet == 2 and e + meet == S[8, 1] == 42 and S[7, 1] - S[6, 1] == 9 and sum('BRA' in l for l in L8[:e]) + sum('BSSY' in l for l in L8[:e]) + 2 * meet == 7, ('the 7 instructions of the jumps', e, meet), 'from 31 to 40, that is 9 more'); ok(round(20500 / 1600) == 13, 'interview')
print('FAIL' if bad else 'ok', bad); sys.exit(bool(bad))
