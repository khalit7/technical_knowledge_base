"""The numbers of the lesson that are written by hand in the text, against sums done here. Run from src/ after build.sh: python3 lesson17/check_numbers.py"""
import html, re, sys
page = open('../index.html').read(); bad = 0; flat = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s)))
t = flat(page[page.index('id="t-read"'):page.index('id="t-more"')])
def ok(c, say, *phrases):
    global bad
    for p in phrases:
        if p not in t: bad += 1; print('NOT ON THE PAGE', p)
    if not c: bad += 1; print('WRONG', say)
n = 262144 * 4096; mb = lambda b: n * b / 1e6; us = lambda b: mb(b) / 1.7
ok(n == 1073741824 and [round(mb(b)) for b in (4, 2, 1.125, .625)] == [4295, 2147, 1208, 671] and [round(us(b)) for b in (4, 2, .625)] == [2526, 1263, 395], 'the matrix', '1,073,741,824', '4,295', '671 MB', '2,526', '1,263')
ok([round(28e9 / 1.7e12 * 1e3, 1), round(14e9 / 1.7e12 * 1e3, 1), round(1.7e12 / 28e9), round(1.7e12 / 14e9)] == [16.5, 8.2, 61, 121] and round(14e9 / 121e12 * 1e3, 2) == .12 and .12 / 16.5 < .01, '7 billion', '16.5 ms', '61 tokens per second', '0.12 ms', '8.2 ms, or 121 tokens per second')
ok(round(1.7e12 / (7e9 * .625), -1) == 390 and round(7e9 * .625 / 1e9, 1) == 4.4 and round(14.14 / 1.7, 1) == 8.3 and round(1000 / 9.71) == 103 and round(1000 / 4.09) == 244, 'real model', 'about 390', '4.4 GB', '8.3 ms', '103 tokens per second', '244 tokens per second')
ok(round(9.71 / 4.09, 1) == 2.4, '2.4', '2.4 times faster')
ok(round(6 / 1.7, 1) == 3.5 and round(1.7e12 / 6e9, -1) == 280, 'check yourself 2', '3.5 ms', 'about 280'); ok(1024 * 256 == 262144 and round(262144 * 4 / 7e6, 2) == .15, 'GPT', '1.05 MB', '0.15 µs')
W = [-.52, .41, .03, .68, -.79, -.18, .22, -.31]; X = [1, 4, 2, 3, 5, 9, 6, 8]; r = [round(w / .1) for w in W]; c = [v + 8 for v in r]; h = ''.join(f'{v:x}' for v in c[::-1])
ok(r == [-5, 4, 0, 7, -8, -2, 2, -3] and c == [3, 12, 8, 15, 0, 6, 10, 5] and h == '5a60f8c3' and int(h, 16) >> 4 == 0x5a60f8c and int(h, 16) & 15 == 3, 'packing', '5a60f8c3', '0x5a60f8c.')
s = sum(a * b for a, b in zip(r, X)); ok(s == -38 and round(sum(a * b for a, b in zip(W, X)), 2) == -3.51 and [a * b for a, b in zip(r, X)] == [-5, 16, 0, 21, -40, -18, 12, -24], 'by hand', '−3.51', 'The sum is −38')
ok(16 * 512 + 5 == 8197 and 8197 // 4 == 2049 and 16 * 128 == 2048 and 512 // 32 == 16, 'thread 5', '8,197', '2,049')
ok(round(mb(.625) + 2 * mb(4)) == 9261 and round(us(8.625)) == 5448, 'unpack first', '9,261 MB', '5,448')
v = 2 * n / 121e12 * 1e6; ok(round(v, 1) == 17.7 and [int(us(b) / v) for b in (4, 2, .625)] == [142, 71, 22], 'vectors', '17.7', '142 vectors', 'at 71 in 16 and at 22 in 4', '22 vectors')
ok(round(2 * n / 257e12 * 1e6, 1) == 8.4 and round(us(2) / (2 * n / 257e12 * 1e6)) in (151, 150), 'tensor cores', '1,263 / 8.4', '151 vectors')
tn = 262144 * 16 / 170; x1 = 16 * round(tn) / 2900; ok(round(tn) == 24672 and 16 * 24672 == 394752 and round(x1) == 136 and [round(x1 * v) for v in (2, 3)] == [272, 408] and 22 * 136 == 2992 and [round(v * k) for k in (1, 2, 3, 22)] == [18, 35, 53, 390] or [round(17.7 * k) for k in (1, 2, 3, 22)] == [18, 35, 53, 389], 'three times', '394,752 ticks', '136 µs × V', '408')
ok(8 * 32 * 4 == 1024 and 1024 // 128 == 8 and 136 / 8 == 17 and int(us(.625) / 8.36) == 47, 'look-ups, sharing, 47', '8 × 8 = 64 look-ups', '2 × 8 = 16 look-ups', '136 / 8 = 17 µs', '395 / 8.4 = 47 vectors')
ok(0xc3 & 15 == 3 and f'{0xc3:08b}' == '11000011', 'and', '1100 0011', '0000 0011 = 3'); ok(round(3.39 + 1.09, 1) == 4.5 and round(14.14 / 4.48, 1) == 3.2 and round(.545 * 2, 1) == 1.1, 'Qwen', '4.5 GB in place of 14.1, 3.2 times fewer', '0.545 billion', '6.53 billion'); ok(round(6.53 * (.5 + 2 / 128), 1) == 3.4, 'Qwen, 4 bits', '0.52 bytes each')
ok(64 * 24672 == 1579008 and round(1579008 / 2900) == 544 and [round(m * 1e6 / 680, -2) for m in (130, 225)] == [191200, 330900] and round(330900 / 2900) == 114 and round(100 * 95 / 130) == 73, 'look-ups and instructions as time', '1,579,008 ticks = 544 µs', '191,200 ticks', '330,900 ticks')
ok(4096 * .5 * 4 == 8192 and round(1e-6 * 8192, 3) == .008 and .14 * 4 == .56 and 65 < .56 / .008 <= 70.1, 'one wrong code', '8,200', '0.56')
ok([round(136 * a / b) for a, b in ((16, 8), (32, 4), (64, 2))] == [272, 1088, 4352] and 2 * 5 - 6 == 4 and 3 * 5 + 4 * 6 == 39, 'section 7', '1,088', '4,352', '= 39')
g = [(w, round(w / .2) * .2) for w in W if w != -.79]; ok([round(abs(a - b), 2) for a, b in g] == [.08, .01, .03, .08, .02, .02, .09] and round(-1.55 / .2) == -8, 'coarse', '−1.55'); ok(round(100 * (4 / 256) / (.5 + 4 / 256)) == 3, 'scales at 256', '3 % of the bytes')
tr = 262144 * 16; ok(tr == 4194304 and round(tr / 170) == 24672 and round(24672 * 66 / 1e6, 2) == 1.63 and round(24672 * 66 / 2.9e3) in (561, 562) and round(24672 * 18 / 2.9e3) == 153, 'A2', '24,672', '561 µs', '153 µs')
print('FAIL' if bad else 'ok', bad); sys.exit(bool(bad))
