"""The numbers of the lesson that are written by hand in the text, against sums done here. Run from src/ after build.sh: python3 lesson18/check_numbers.py"""
import html, math, re, sys
page = open('../index.html').read(); bad = 0; flat = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s)))
t = flat(page[page.index('id="t-read"'):page.index('id="t-adv"')])
def ok(c, say, *phrases):
    global bad
    for p in phrases:
        if p not in t: bad += 1; print('NOT ON THE PAGE', p)
    if not c: bad += 1; print('WRONG', say)
c_ = 4096 ** 3 * 2; n = 2097152 * 64; mb = n * 4 / 1e6
ok(n == 134217728 and [round(x) for x in (mb, 2 * mb, 2 * mb / 1.7)] == [537, 1074, 632], 'bytes of the softmax', '134,217,728', '537 MB', '1,074 MB', '632 µs')
ok(1000 - 768 == 232 and 256 - 232 == 24 and -(-1000 // 256) == 4, 'four tiles', '1,000 − 768 = 232', '24 places stay empty')
ok(round(268435456 * 4 / 1e6) == 1074 and round(2 * 268435456 * 4 / 1.7e6) == 1263, 'large square', '1,263 µs')
x = [1.5, -2, 3, .5, -4, 5, 2.5, -1, 6, -3.5]; ok([v * v for v in x] == [2.25, 4, 9, .25, 16, 25, 6.25, 1, 36, 12.25] and x[4:8] == [-4, 5, 2.5, -1], 'ten numbers', '−4, 5, 2.5, −1', '16, 25, 6.25, 1', '2.25, 4.0, 9.0, 0.25, 16.0, 25.0, 6.25, 1.0, 36.0, 12.25')
ok(-(-100000 // 1024) == 98 and 98 * 1024 == 100352 and round(100000 / 1024, 1) == 97.7, '100,000 numbers', '97.7', '100,352', '352 of them')
e = [math.exp(v - 2.1) for v in (1.1, 2.1, 1.4)]; z = e + [math.exp(-2.1)]; ok([round(v, 2) for v in e] == [.37, 1, .5] and round(sum(e), 2) == 1.86 and [round(v / sum(e), 2) for v in e] == [.2, .54, .27] and round(sum(z), 2) == 1.99 and round(z[3], 2) == .12, 'softmax by hand', '0.37 1 0.50 0', '0.20 0.54 0.27', '= 0.12', '1.99, not 1.86')
ok(n * 100 == 13421772800 and round(n * 100 / 121e6) == 111 and round(2097152 / (632 * 2180), 1) == 1.5, 'the rule for the rows', '13,421,772,800 / 121 million per µs = 111 µs', '= 1.5 rows')
ok(5 + 1 == 6 and 8 * 64 == 512 and 512 // 128 == 4 and 64 // 4 == 16 and 64 * 32 * 2 == 4096 and 4096 * 2 * 2 == 16384, 'section 6', '512 scores', '64 / 4 = 16 lanes', '8,192 bytes', '16,384 bytes', '5 + 1 = 6 shuffles')
ok(round(c_ / 128.5e12 * 1e6, -1) == 1070 and round(100 * (1023 / 1024) ** 1024) == 37 and round(3200 / 1024) == 3, 'TF32, tiles with a slow number', '1,070', '= 37 % have none', '32 / 1,024 = 3 %')
ok(round(1 / 2048 * 1e4, 1) == 4.9, 'float16', '1 / 2,048 = 4.9 × 10−4')
ok(round(2097152 / 2180) == 962 and round(2.18 * 1000) == 2180, 'starts', '2,097,152 / 2,180 per µs = 962 µs', '262,144')
r = [2, 3]; ok([[a * 4 + c for c in range(4)] for a in r] == [[8, 9, 10, 11], [12, 13, 14, 15]], 'place', '[12, 13, 14, 15]')
ok(5 + 12 == 17 and 21 + 32 == 53 and 1*5 + 2*6 + 3*7 + 4*8 == 70, 'one result', '17 + 53 = 70')
ok((512 // 64, 1024 // 64, 256 // 32, 64 * 32) == (8, 16, 8, 2048), 'wide layer', '128 together', '8 times around', '2,048 numbers')
c = 4096 ** 3 * 2; ok(round(c / 1e9) == 137 and round(c / 121e12 * 1e6) == 1136 and round(c / 257e12 * 1e6) == 535, 'least times', '137 thousand million', '1,136', '535')
f = int.from_bytes(__import__('struct').pack('>f', .7), 'big'); cut = __import__('struct').unpack('>f', (f >> 13 << 13).to_bytes(4, 'big'))[0]; ok(f'{cut:.10f}' == '0.6997070312' and round(256 * cut * cut, 3) == 125.335 and abs(256 * .49 - 125.44) < 1e-9 and format(f & (1 << 23) - 1, '023b') == '01100110011001100110011', '0.7', '0.6997070312', '125.335', '125.44')
ok('01100110011001100110011' in page and 23 - 10 == 13, 'bits')
ok((128 * 64 + 64 * 128, 16384 * 4, 2 * 65536) == (16384, 65536, 131072), 'shared memory', '8,192 + 8,192 = 16,384 numbers', '2 × 65,536 = 131,072 bytes', '101,376')
ok(round(2048 * 512 / 1e6, 2) == 1.05 and round(2048 * 512 / 1.7e6, 1) == .6, 'small', '1.05 MB', '0.6 µs'); ok(128 - 100 == 28, 'row of 100', '28 of them')
print('FAIL' if bad else 'ok', bad); sys.exit(bool(bad))
