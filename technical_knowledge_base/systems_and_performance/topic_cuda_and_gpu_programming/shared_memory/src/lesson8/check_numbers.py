"""The numbers of the lesson that are written by hand in the text, against sums done here. Run from src/ after build.sh: python3 lesson8/check_numbers.py"""
import html, re, sys
page = open('../index.html').read(); bad = 0; flat = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s)))
t = flat(page[page.index('id="t-read"'):page.index('id="t-adv"')])
def ok(c, say, *phrases):
    global bad
    for p in phrases:
        if p not in t: bad += 1; print('NOT ON THE PAGE', p)
    if not c: bad += 1; print('WRONG', say)
A = [[3,3,0,3,1,3,2],[2,1,1,1,1,1,1],[1,1,0,1,0,2,0],[2,3,0,3,1,1,3]]; B = [[4,3,4,0,3,1],[0,1,2,3,2,0],[4,1,2,0,4,3],[4,3,4,2,4,3],[1,4,4,1,3,2],[2,2,3,1,4,0],[0,3,4,0,3,0]]
part = lambda f, u: [sum(A[r][k] * B[k][c] for k in range(f, u)) for r in range(2) for c in range(3)]
ok([part(0, e) for e in (3, 6, 7)] == [[12,12,18,12,8,12],[31,31,43,19,17,23],[31,37,51,19,20,27]], 'sums after each round', '112121812812', '2313143191723', '3313751192027')
ok([A[0][k] * B[k][0] for k in range(7)] == [12,0,0,12,1,6,0], 'first result', '12 + 0 + 0 + 12 + 1 + 6 + 0 = 31')
ok(4*7*6 + 7*6*4 == 336 and 4 * 35 == 140 and 6 + 9 + 6 + 9 + 2 + 3 == 35, 'paper counts', '2 × 168 = 336', '336 / 140 = 2.4')
n = 512 * 256 * 1024; ok(n == 134217728 and 2 * n == 268435456 and 512*256 + 256*1024 == 393216 and round(2*n/393216) == 683 and round(8*n/1e6) == 1074, 'the GPT layer', '134,217,728', '268,435,456', '393,216', '= 683 times', '1,074', '= 8,388,608 requests', '32 × 256 × 4 = 32,768 bytes', '67 MB')
ok(2*80*80*4 == 51200 == 0xc800 and 0xc000 == 49152 and 2*32*32*4 == 8192 and 2*64*64*4 == 32768, 'sizes of tiles', '51,200', '8,192', '32,768')
ok(5*256 + 3 == 1283 and 5*1024 + 3 == 5123 and 256 // 16 == 16, 'one thread', '= 1,283 of A', '= 5,123 of B')
b = 65536; ok(32*4096*4 == 524288 and round(b*524288/1e9, 1) == 34.4 and round(257*4096*4*b/1e9, 1) == 276.0 and round(64*4096*4*128*128/1e9, 1) == 17.2 and round(16*4096*4*512*512/1e9, 1) == 68.7, 'bytes by shape', '524,288 bytes', '34.4 GB', '276.0 GB', '68.7', '17.2')
ok(2*4096**3 == 137438953472 and round(2*4096**3/121e12*1e6) == 1136 and round(2*n/121e12*1e6, 1) == 2.2 and 2 * n // 32 == 8388608 and round(32768 * 2048 / 1e6) == 67 and 8*16 + 16*32 == 640, 'limits', '137,438,953,472', '1,136 µs', '2.2 µs')
ok(round(257/32) == 8 and 68/32 == 2.125 and round(8.5/1.5, 1) == 5.7, 'ratios', '257 / 32 = 8', '68 / 32 = 2.1', '8.5 / 1.5 = 5.7')
ok([i % 4 for i in (1,5,9,13)] == [1]*4 and [i % 4 for i in (1,6,11,16)] == [1,2,3,0], 'banks', 'places 1, 5, 9, 13', 'Banks 1, 2, 3, 0')
o = [int(x) for x in re.findall(r'without the (?:first|second) barrier, 512 x 256 x 1024: wrong ([\d ]+) of', open('lesson8/out/exact.txt').read()) for x in x.split()]; ok(all(97.5 < 100*x/524288 < 98.5 for x in o[:5]) and all(16 < 100*x/524288 < 18.5 for x in o[5:]), 'missing barriers in the interview', 'about 98 %', 'about 17 %')
print('FAIL' if bad else 'ok', bad); sys.exit(bool(bad))
