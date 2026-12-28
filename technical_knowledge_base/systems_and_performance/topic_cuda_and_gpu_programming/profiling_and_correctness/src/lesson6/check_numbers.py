"""The numbers of the lesson that are written by hand in the text, against sums done here and the course's numbers.json. Run from src/ after build.sh: python3 lesson6/check_numbers.py"""
import html, json, re, sys
page = open('../index.html').read(); clean = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))); t = clean(page[page.index('id="t-read"'):page.index('id="t-adv"')]); bad = 0
def ok(c, say, *phrases):
    global bad
    for p in phrases:
        if p not in t: bad += 1; print('NOT ON THE PAGE', p)
    if not c: bad += 1; print('WRONG', say)
N, MEM, L2, CALC = 268435456, 1.70e12, 7e12, 121e12; us = lambda x: round(x * 1e6); W = json.dumps(json.load(open('../../src/world/numbers.json')), ensure_ascii=False)
ok(N * 8 == 2147483648 and us(N * 8 / MEM) == 1263, 'bytes', '268,435,456 numbers × 8 bytes = 2,147,483,648 bytes', '= 0.001263 seconds = 1,263 µs')
ok(round(1073741824 / .000632 / 1e12, 2) == 1.70, 'read only', '1,073,741,824 / 0.000632 s = 1.70 TB'); ok(1402 / 1263 < 1.2 and 1402 / 1.5 > 900 and 'more than 900' in page, 'factors')
ok(N * 12 == 3221225472 and us(N * 12 / MEM) == 1895, 'three numbers', '3,221,225,472', '1,895 µs')
ok(N * 2048 == 549755813888 and us(N * 2048 / CALC) == 4543 and round(N / CALC * 1e6, 1) == 2.2, 'calculations', '549,755,813,888 / 121,000,000,000,000 = 4,543 µs', '= 2.2 µs')
ok(4 * 32 == 128 and 170 * 128 * 2 == 43520 and round(43520 * 2.407e9 / 1e12, 1) == 104.8, 'units', '170 × 128 × 2 = 43,520', '104.8 trillion')
ok(N * 256 == 68719476736 and us(N * 256 / CALC) == 568 and 4543 // 568 in (7, 8) and 2048 / 256 == 8, '128 steps', '68,719,476,736', '568 µs'); ok(round(121 / 1.7) == 71 and round(71 * 8, -1) == 570 and round(71.18 * 12) == 854, 'crossing', '121 / 1.70 = 71', 'about 570 calculations', '= 854')
ok(3 * 4096**2 * 4 == 201326592 and us(201326592 / MEM) == 118 and 2 * 4096**3 == 137438953472 and us(137438953472 / CALC) == 1136, 'matmul', '201,326,592: 118 µs', '1,136 µs'); ok('19,549' in t, 'our first matmul (lesson 8, out/times.txt)')
ok(round(1263 / 1402, 2) == .90 and round(632 / 2966 * 100) == 21 and round(2966 / 632, 1) == 4.7, 'shares', '= 0.90 = 90 %', '632 / 2,966 = 21 %', '4.7 times'); ok('2966' in W and '701' in W, 'softmax, in numbers.json')
ok(round(2147483648 / 1402e-6 / 1e12, 2) == 1.53, 'TB', '1.53 / 1.70 = 90 %'); ok(round(8e7 / MEM * 1e6) == 47 and round(8e7 / L2 * 1e6, 1) == 11.4, 'cache', '= 47 µs', '= 11.4 µs'); ok('100663296' in W.replace(',', '') and round(100663296 / 1e6, 1) == 100.7, 'cache size', '100.7 MB')
ok(round(1.6 / 1.7 * 100) == 94, 'interview', '1.6 is 94 %')
ok(0.125 * 1.70 == .2125 and round(N / 1402e-6 / 1e12, 2) == .19, 'roofline', '1 / 8 = 0.125', '0.125 × 1.70 = 0.21', '0.19 / 0.21 = 90 %'); ok(round(1.14 / 5.1 * 100) == 22, 'share at 1,000,000')
v = lambda name: json.loads(re.search(r'window\.MKD=(\{.*?\});', page)[1])[name]; lad = dict(map(tuple, v('ladder'))); free = [c for c in lad if lad[c] < 1.01 * lad[1]]; ok(max(free) == int(re.search(r'Up to (\d+) calculations per number', t)[1]), 'free calculations')
ok(all(us / 1 > max(N * 8 / MEM, N * c / CALC) * 1e6 for c, us in lad.items()), 'no time below its limit'); s = {n: (a, b) for n, a, b in v('sizes')}; ok(s[10000000][1] / s[10000000][0] > .9 and s[N][1] / s[N][0] < .4, 'small and large')
print('FAIL' if bad else 'ok', bad); sys.exit(bool(bad))
