"""The numbers of the lesson that are written by hand in the text, against sums done here. Run from src/ after build.sh: python3 lesson15/check_numbers.py"""
import html, re, struct, sys
page = open('../index.html').read(); bad = 0; flat = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s)))
t = flat(page[page.index('id="t-read"'):page.index('id="t-more"')])
def ok(c, say, *phrases):
    global bad
    for p in phrases:
        if p not in t: bad += 1; print('NOT ON THE PAGE', p)
    if not c: bad += 1; print('WRONG', say)
A = [[3, 1, 4, 2], [5, 9, 7, 6], [8, 0, 10, 11], [12, 13, 15, 14]]; B = [[1, 6], [2, 5], [3, 8], [4, 7]]; C = [[sum(r[k] * B[k][c] for k in range(4)) for c in (0, 1)] for r in A]
ok(C == [[25, 69], [68, 173], [82, 205], [139, 355]] and len({x for r in A for x in r}) == 16 and len({x for r in B for x in r}) == 8, 'small', '30 + 45 + 56 + 42 = 173', '9 × 5 + 6 × 7 = 87', '5 × 6 + 7 × 8')
ok(5 * 6 + 7 * 8 == 86 and [A[r][k] for r in (1, 3) for k in (1, 3)] == [9, 6, 13, 14] and [B[k][1] for k in (1, 3)] == [5, 7], 'thread 3', 'the numbers 9, 6, 13, 14', 'the numbers 5 and 7')
ok(16 * 8 * 16 == 2048 and 2048 / 32 == 64 and 4096 / 16 == 256, 'sizes', '128 × 16 = 2,048', '256 parts of 16'); ok(round(257 / 121, 1) == 2.1, 'peaks', 'a factor of 2.1')
ok(512 * 256 * 1024 == 134217728 and 134217728 // 2048 == 65536, 'GPT', '134,217,728', '65,536 instructions')
# every number of A, B and C has one owner, by the table of section 2
sh = lambda l: ([(l // 4 + 8 * i, l % 4 * 2 + 8 * j + q) for j in (0, 1) for i in (0, 1) for q in (0, 1)], [(l % 4 * 2 + 8 * j + q, l // 4) for j in (0, 1) for q in (0, 1)], [(l // 4 + 8 * i, l % 4 * 2 + q) for i in (0, 1) for q in (0, 1)])
S = [sh(l) for l in range(32)]
for i, (R, K) in enumerate(((16, 16), (16, 8), (16, 8))): ok(sorted(x for s in S for x in s[i]) == [(r, k) for r in range(R) for k in range(K)], f'owners {i}')
ok(sorted({r for r, _ in S[5][0]}) == [1, 9] and sorted({k for _, k in S[5][0]}) == [2, 3, 10, 11] and S[5][1] == [(2, 1), (3, 1), (10, 1), (11, 1)] and (1, 2) in S[5][2], 'lane 5', 'row 9, columns 10 and 11', 'column 1, rows 10 and 11')
ok(sorted({r for r, _ in S[30][0]}) == [7, 15] and sorted({k for _, k in S[30][0]}) == [4, 5, 12, 13], 'lane 30', 'the rows 7 and 15, in each the columns 4, 5, 12 and 13')

n = 4096 ** 3; ok(n == 68719476736 and n // 2048 == 33554432 and 4 * 8 * 4 == 128 and (4096 // 128) ** 2 == 1024, 'products', '68,719,476,736', '33,554,432 products')
f = lambda i: ((i // 16, i % 16), (i // 128, i % 128)); ok(5 * 8 == 40 and 40 + 1024 == 1064 and f(40) == ((2, 8), (0, 40)) and f(1064) == ((66, 8), (8, 40)) and {k // 8 for k in range(16, 32)} == {2, 3}, 'thread 5', '5 × 8 = 40', '1,064', 'threads 2 and 3 ask')
holds = lambda i, x: [l for l in range(32) if x in S[l][i]]; ok({l for k in range(16) for l in holds(0, (1, k))} == {4, 5, 6, 7} and {l for k in range(16) for l in holds(1, (k, 2))} == {8, 9, 10, 11} and holds(2, (1, 2)) == [5] and S[5][2][0] == (1, 2) and S[6][1][:2] == [(4, 1), (5, 1)] and (17 % 16, 17 // 16 * 8) == (1, 8), 'one result', 'the lanes 4, 5, 6 and 7', 'the lanes 8, 9, 10 and 11', 'gets column 1, rows 4 and 5', 'C[1 × 8 + 2]')
b = 64 * 128 * 256 * 1024; ok(b == 2147483648 and round(b / 7e6) == 307 and round(2 * n / 257e12 * 1e6) == 535 and round(2 * n / 121e12 * 1e6) == 1136, 'loads', '2.15 GB', '307 µs', '535 µs', '614 µs'); ok(round(2 * b / 7e6) == 614 and 4096 // 128 == 32 and 3 * 16384 == 49152, 'one warp', '4,096 / 128 = 32'); ok(1 * 16 + 2 == 18 and 2 * 8 + 1 == 17 and 3 * 8 + 1 == 25, 'lane 5 in memory', '1 × 16 + 2 = 18', '2 × 8 + 1 = 17', '3 × 8 + 1 = 25', 'columns 1 and 9'); ok(128 * 64 // 32 == 256, 'registers', '256 floats')
ok(round(n / 2048 / 680 * 32 / 1e6, 2) == 1.58 and 3 * 340 == 1020, 'ticks', '1.58 million ticks', '= 1,020'); ok(round(100 * (1 - 3968 / 4096)) == 3 and round(100 * (1 - (3968 / 4096) ** 3)) == 9, '3,968', '3 % less work', '9 % of the work is gone')
ok(-(-190 // 8) * 8 == 192 and 65536 // (128 * 192) == 2 and 65536 // (128 * 168) == 3 and 3 * 170 == 510 and 2 * 510 + 4 == 1024 and 510 * 128 / 32 == 2040 and 5 // 2 == 2 and 5 % 2 * 2 == 2, 'registers', '24,576', '5 / 2 = 2', '4,080')
ok(512 // 128 * (1024 // 128) == 32, 'GPT blocks', 'only 32 of our thread blocks, for 170 SMs')
cut = lambda x: struct.unpack('f', struct.pack('I', struct.unpack('I', struct.pack('f', x))[0] & 0xffffe000))[0]; ok(round(cut(1.0019), 6) == 1.000977 and round(1 + 2 / 1024, 6) == 1.001953 and abs(1.0019 - 1.001953) < abs(1.0019 - 1.000977), 'TF32', '1.000977', '1.001953')
h = lambda x: struct.unpack('e', struct.pack('e', x))[0]; s = 0
for _ in range(3072): s = h(s + 16)
ok(s == 32768 and h(32768 + 32) == 32800 and 2 ** (23 - 10) == 8192, 'float16 sum', '49,152', 'stops at 32,768', '8,192 times finer')
ok(5440 * 8 * 32768 // 680 == 2097152 and round(3.221e9 / 7e6) == 460 and round(n / 2048 / 1e6) == 34, 'advanced', '2,097,152', '460 µs'); ok(128 * 256 * 16 == 524288 and 64 * 256 * 16 == 262144, 'A1', '262,144', '524,288')
print('FAIL' if bad else 'ok', bad); sys.exit(bool(bad))
