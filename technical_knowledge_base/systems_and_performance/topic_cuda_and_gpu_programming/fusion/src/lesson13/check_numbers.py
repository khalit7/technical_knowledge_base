"""The numbers of the lesson that are written by hand in the text, against sums done here. Run from src/ after build.sh: python3 lesson13/check_numbers.py"""
import html, math, re, sys
page = open('../index.html').read(); bad = 0; flat = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s)))
t = flat(page[page.index('id="t-read"'):page.index('id="t-adv"')])
def ok(c, say, *phrases):
    global bad
    for p in phrases:
        if p not in t: bad += 1; print('NOT ON THE PAGE', p)
    if not c: bad += 1; print('WRONG', say)
r3 = lambda x: round(x, 4); n = 2097152 * 64; mb = n * 4 / 1e6; vis = sum(math.ceil((r + 1) / 8) for r in range(64)) / 64; us = lambda m: round(m / 1.7)
ok(n == 134217728 and round(mb) == 537 and vis == 4.5, 'one trip', '134,217,728', '537 MB', '/ 8 = 4.5 of 8 pieces', '537 × 4.5 / 8 = 302 MB')
h = mb * vis / 8; ok([round(x) for x in (h, 2*mb, h+mb, 2*mb+h, 3*mb, 5*mb+h, 4*mb)] == [302, 1074, 839, 1376, 1611, 2986, 2147] and round(5*mb+h-(h+mb)) == 2147, 'bytes of the bill', '1,074 MB', '839 MB', '2,986', '2,147', '1,376', '1,611')
ok([us(2*mb), us(h+mb), us(5*mb+h), us(h+mb+2*mb)] == [632, 493, 1757, 1125] and round((5*mb+h)/(h+mb), 1) == 3.6, 'limits', '1,757', '493 µs', '2,986 / 839 = 3.6', '1,125', '302 + 537 = 839 MB', '2,986 − 839 = 2,147 MB')
ok(round(mb * 2080 / 4096) == 273 and n // 4096 == 32768 and 64*64*4 // 1024 == 16, 'visible scores', '273 MB', '32,768 tables', '16 KB')
ok(16+16+10+16+16+16 == 90 and 16+16+10+16 == 58 and 10+16 == 26, 'paper', '58 of the 90', '10 + 16 = 26')
R = [1.1, 2.1, 1.4]; e = [math.exp(v - 2.1) for v in R]; ok([round(x, 2) for x in e] == [.37, 1, .5] and round(sum(e), 2) == 1.86 and [round(x / sum(e), 2) for x in e] == [.2, .54, .27], 'row 2', '0.37 + 1 + 0.50 + 0 = 1.86', '0.20, 0.54, 0.27, 0')
x = [((16*64 + c) * 7 % 23 - 11) / 8 for c in range(17)]; s = sum(math.exp(v - max(x)) for v in x); a = math.exp(x[5] - max(x)); ok((x[5], max(x), r3(a), round(s, 3), r3(a / s)) == (-.875, 1.375, .1054, 6.245, .0169), 'thread 5', 'exp(−0.875 − 1.375) = exp(−2.25) = 0.1054', '6.245', '0.0169', 'exp(0.5 − 1.375) = 0.417')
ok([round(8*v) for v in x] == [4, 11, -5, 2, 9, -7, 0, 7, -9, -2, 5, -11, -4, 3, 10, -6, 1] and 16*64+5 == 1029 and 1029*7 == 7203 and 7203 % 23 == 4 and r3(math.exp(.5 - 1.375)) == .4169, 'row 16', '4, 11, −5, 2, 9, −7, 0, 7, −9, −2, 5, −11, −4, 3, 10, −6 and 1', '7,203 divided by 23 leaves 4')
b = 2048 * 64 * 4 / 1e6; ok(round(5*b + b*vis/8, 1) == 2.9 and round((5*b + b*vis/8) / 7, 1) == .4 and round(131072*256/1e6, 1) == 33.6 and round(4*131072*256/1e6) == 134 and round(2*131072*256/1e6) == 67, 'sizes', '5.56 × 0.52 = 2.9 MB', '= 0.4 µs', '33.6 MB', '134 MB', '67 MB', '5.56 × 33.6 = 187 MB'); ok(round((5 + vis/8) * 131072*256/1e6) == 187, '187')
g = 268435456 * 4 / 1e6; ok([us(k * g) for k in (1, 2, 7, 12)] == [632, 1263, 4421, 7579] and round(2 * 1024 * 268435456 / 121e12 * 1e6) == 4543 and round(2 * 1024 * 268435456 / 1e9) == 550 and [4543 + 2*1263, 2*4543, 4543 + 1263] == [7069, 9086, 5806], 'case 1 and 3', '1,074 MB, 632 µs', '= 550 billion', '= 7,069 µs', '= 9,086 µs', '5,806', '1,263')
ok(2097152*(64*63//2)//64 == 66060288 and round(66060288/121e12*1e6, 1) == .5, 'hidden scores', '66 million', '0.5 µs')
ok(5 ^ 16 == 21 and 4096 * 256 == 1048576 and 16384 // 32 == 512 and 1048576 // 256 == 4096, 'counts', '512 numbers for each lane', '4,096 thread blocks')
print('FAIL' if bad else 'ok', bad); sys.exit(bool(bad))
