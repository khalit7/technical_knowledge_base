"""The numbers of the lesson that are written by hand in the text, against sums done here. Run from src/ after build.sh: python3 lesson20/check_numbers.py"""
import html, re, struct, sys
page = open('../index.html').read(); bad = 0; flat = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s)))
t = flat(page[page.index('id="t-read"'):page.index('id="t-more"')])
def ok(c, say, *phrases):
    global bad
    for p in phrases:
        if p not in t: bad += 1; print('NOT ON THE PAGE', p)
    if not c: bad += 1; print('WRONG', say)
ok(2 * 256 + 5 == 517 and (1000 + 255) // 256 == 4 and 1000 * 4 == 4000, 'thread 5, thread blocks', '2 × 256 + 5 = 517', '(1000 + 255) / 256 = 4 thread blocks', '4,000 bytes')
e = [3, 8, 4, 5]; p = [x / sum(e) for x in e]; g = [2, -1, 3, 1]; m = sum(a * b for a, b in zip(p, g)); o = [a * (b - m) for a, b in zip(p, g)]; r = lambda v: [round(x, 6) for x in v]
ok(sum(e) == 20 and r(p) == [.15, .4, .2, .25] and r([a * b for a, b in zip(p, g)]) == [.3, -.4, .6, .25] and round(m, 9) == .75 and r([b - m for b in g]) == [1.25, -1.75, 2.25, .25] and r(o) == [.1875, -.7, .45, .0625] and abs(sum(o)) < 1e-9, 'row by hand', '0.3 − 0.4 + 0.6 + 0.25 = 0.75', '1.25, −1.75, 2.25, 0.25', '0.1875, −0.7, 0.45, 0.0625')
ok(round(.75 * .15, 6) == .1125 and round(2 * .15 - .1125, 6) == .1875 and 3 / 20 == .15, 'why the rule', '−0.75 × 0.15 × d = −0.1125 d', '0.15 × (2 − 0.75) × d = 0.1875 d')
ulp = lambda x: struct.unpack('f', struct.pack('I', struct.unpack('I', struct.pack('f', x))[0] + 1))[0] - x
ok(9e-7 < ulp(9.) < 1e-6 and round(2 * 3 * 1e-6 * 1e6) == 6 and 5e8 < 2 ** 29 < 5.5e8 and 2 ** 13 == 8192, 'gaps of float32', '9 by 6 millionths', '500 million times smaller', '8,192 times wider')
mb = 134217728 * 4 / 1e6; ok(round(3 * mb) == 1611 and round(1611 / 1.7) == 948 and round(mb * 4.5 / 8) == 302 and round(2 * mb * 4.5 / 8 + mb) == 1141 and round(1141 / 1.7) == 671 and 2097152 * 64 == 134217728, 'limits', '1,611 / 1.70 = 948 µs', '302 + 302 + 537 = 1,141 MB', '671 µs')
ok(8 * 4 * 64 == 2048 and 4 * 7 == 28 and 4 + 5 - 2 == 7, 'launches', '2,048 rows in each layer', '4 + 5 = 9 become 1 + 1 = 2', '4 × 7 = 28'); ok(2 * 8 == 16 and 64 + 5 == 69 and 100 // 64 * 64 == 64, 'thread 5 twice', 'row 2 × 8 = 16', '64 + 5 = 69', 'rows 64 to 127')
ok(2 ** 31 - 1 == 2147483647, 'int', '2,147,483,647')
print('FAIL' if bad else 'ok', bad); sys.exit(bool(bad))
