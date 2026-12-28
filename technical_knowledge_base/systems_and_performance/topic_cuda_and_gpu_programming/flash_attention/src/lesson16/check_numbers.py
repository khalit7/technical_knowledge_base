"""The numbers of the lesson that are written by hand in the text, against sums done here. Run from src/ after build.sh: python3 lesson16/check_numbers.py"""
import html, math, re, sys
page = open('../index.html').read(); bad = 0
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', page[page.index('id="t-read"'):page.index('id="t-more"')])))
def ok(c, say, *phrases):
    global bad
    for p in phrases:
        if p not in t: bad += 1; print('NOT ON THE PAGE', p)
    if not c: bad += 1; print('WRONG', say)
r = lambda x, n=0: round(x, n); N = 32 * 4096 ** 2; qkv = 32 * 4096 * 64
ok(4096 ** 2 == 16777216 and r(4096 ** 2 * 4 / 1e6) == 67 and 32 * 64 * 64 == 131072 and r(131072 * 4 / 1e6, 1) == .5 and N == 536870912 and r(N * 4 / 1e6) == 2147 and r(N * 2 / 1e6) == 1074, 'table', '16,777,216 scores, 67 MB', '131,072 scores, 0.5 MB', '536,870,912', '2,147 MB', '1,074 MB')
hid = 32 * (4096 * 4095 // 2) * 4; B = [(qkv * 4, N * 4), (0, hid), (N * 4, N * 2), (N * 2 + qkv * 2, qkv * 4)]
ok([(r(a / 1e6), r(b / 1e6)) for a, b in B] == [(34, 2147), (0, 1073), (2147, 1074), (1091, 34)] and [r((a + b) / 1.7e6) for a, b in B] == [1283, 631, 1895, 661] or [r((a + b) / 1.7e6) for a, b in B] == [1283, 632, 1895, 661], [((a + b) / 1.7e6) for a, b in B])
ok(r(sum(a for a, _ in B) / 1e6) == 3272 and r(sum(b for _, b in B) / 1e6) == 4328 and r(sum(a + b for a, b in B) / 1.7e6) in (4470, 4471), 'sum', '3,272', '4,328', '4,471'); ok(r((qkv * 6 + qkv * 4) / 1e6) == 84 and r(7600 / 84) == 90 and r(100 * (1 - 84 / 7600)) == 99, 'share', '84 MB in place of 7,600', '90 times less')
ok(r(N * 256 / 1e9) == 137 and r(N * 256 / 257e12 * 1e6) == 535 and 4471 // 535 == 8, 'calc', '535 µs', 'eight times as long'); ok(32768 ** 2 == 1073741824 and r(32768 ** 2 * 4 / 1e9, 1) == 4.3 and r(32768 ** 2 * 128 / 1e9) == 137, '32,768', '4.3 GB', '137 GB')
E, V = [2, 1, 5, 10, 7, 3], [18, 12, 8, 23, 28, 6]; ok(sum(E) == 28 and sum(a * b for a, b in zip(E, V)) == 532 and 532 / 28 == 19, 'row', '532 / 28 = 19'); P = [sum(E[i + j] * V[i + j] for j in (0, 1)) / (E[i] + E[i + 1]) for i in (0, 2, 4)]; ok([r(x, 1) for x in P] == [16, 18, 21.4] and r(sum(P) / 3, 1) == 18.5, 'pieces', '16, 18 and 21.4', '18.5')
def run(E, V, fix=True):
    m = s = x = 0; seen = []
    for i in range(0, len(E), 2): n = max(m, *E[i:i + 2]); f = m / n if fix else 1; w = [e / (n if fix else max(E[i:i + 2]) if i == 0 else n) for e in E[i:i + 2]]; s = s * f + sum(w); x = x * f + sum(a * b for a, b in zip(w, V[i:i + 2])); m = n; seen.append((r(s, 3), r(x, 3)))
    return seen
ok(run(E, V) == [(1.5, 24), (1.8, 31.8), (2.8, 53.2)] and r(53.2 / 2.8, 6) == 19, run(E, V), '53.2 / 2.8 = 19', '1.5 × 0.2 = 0.3', '24 × 0.2 = 4.8'); ok(run(E, V, False)[-1] == (4, 72.4) and r(72.4 / 4, 1) == 18.1, run(E, V, False), '24 + 27 + 21.4 = 72.4', '18.1'); ok(run(E + [20, 4], V + [3, 10])[-1] == (2.6, 31.6) and r(31.6 / 2.6, 2) == r(632 / 52, 2) == 12.15, 'fourth', '12.15')
ok(4096 // 64 * 32 == 2048 and 128 + 1 == 129 and 128 + 9 == 137 and [64 + 8 * n + 2 for n in (0, 1, 7)] == [66, 74, 122], 'thread 5', '2,048 thread blocks', 'queries 129 and 137', '66 and 67, 74 and 75, and so on to 122 and 123')
own = {(row, k) for n in range(8) for row in (1, 9) for k in (n * 8 + 2, n * 8 + 3)}; A = {(row, 16 * n + c) for n in range(4) for row in (1, 9) for c in (2, 3, 10, 11)}; ok(own == A and len(own) == 32, 'the scores of lane 5 are its share of A for the second matmul')
ok(abs(math.exp(1.9499 - 3.6123) - .1897) < 1e-4 and r(11.0348 * .1897, 2) == 2.09 and r(6.7684 - 2.0933, 2) == 4.68, 'watch', '= 2.09', 'add 4.68'); ok(5 * 8 == 40 and divmod(1064, 64) == (16, 40), 'fetch', '1,064 / 64 = 16, rest 40')
T = 32 * 64 * 65 // 2; ok(T == 66560 and 64 * 65 // 2 == 2080 and r((T * 16384 + qkv * 2) / 1e9, 2) == 1.11 and r((T * 16384 + qkv * 2) / 7e6) == 158 and r(T * 2 * 64 ** 3 * 2 / 1e6, -2) == 69800 and r(T * 4 * 64 ** 3 / 257e12 * 1e6) == 272, 'limits', '66,560', '158 µs', '272 µs', '69,800 million'); ok(r(32 * 4096 ** 2 / 1e9, 2) == .54, 'mask', '0.54 GB')
ok(65536 // 4096 == 16 and 3 * 8192 == 24576 and 101376 // 24576 == 4 and 65536 // (128 * 128) == 4, 'fits', '24,576 bytes'); ok(r(T * 64 * 32 / 170 / 1e6, 2) == .80, 'ticks', '0.80 million ticks')
ok(math.exp(89) > 3.4028235e38 > math.exp(88) and 0 < math.exp(-103) and math.exp(-104) < 2 ** -150, 'exp', 'exp(89)')
def line(J, places=4):   # each thread block goes to the place that is free first
    f = [0] * places
    for j in J: k = f.index(min(f)); f[k] += j
    return max(f)
ok(line([1, 2, 3, 4] * 2) == 7 and line([4, 4, 3, 3, 2, 2, 1, 1]) == 5, 'order', '7 turns, with the longest first 5'); ok(128 * 4096 == 524288 and r(.57e9 / 7e6) == 81 and 32 * 4 // 4 == 32, 'sizes', '524,288 numbers', '3,272 + 4,328 = 7,600 MB', '1 + 2 + ... + 64 = 2,080', 'take 81 µs')
print('FAIL' if bad else 'ok', bad); sys.exit(bool(bad))
