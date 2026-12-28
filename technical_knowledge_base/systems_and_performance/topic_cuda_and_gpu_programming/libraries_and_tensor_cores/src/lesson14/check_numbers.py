"""The numbers of the lesson that are written by hand in the text, against sums done here and the recorded runs. Run from src/ after build.sh: python3 lesson14/check_numbers.py"""
import html, math, re, sys
page = open('../index.html').read(); bad = 0; flat = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s)))
t = flat(page[page.index('id="t-read"'):page.index('id="t-adv"')]); rd = lambda n: open(f'lesson14/out/{n}.txt').read()
def ok(c, say, *phrases):
    global bad
    for p in phrases:
        if p not in t: bad += 1; print('NOT ON THE PAGE', p)
    if not c: bad += 1; print('WRONG', say)
A, Bm = [[1, 2, 3], [4, 5, 6]], [[1, 0, 2, 1], [0, 1, 1, 3], [2, 1, 0, 1]]; mul = lambda a, b: [[sum(x * y for x, y in zip(r, c)) for c in zip(*b)] for r in a]
ok(mul(A, Bm) == [[7, 5, 4, 10], [16, 11, 13, 25]] and 1*1 + 2*0 + 3*2 == 7, 'C', '1 × 1 + 2 × 0 + 3 × 2 = 7', '1 × 1 + 3 × 0 + 5 × 2 = 11')
col = lambda m, r, c: [[m[j * r + i] for j in range(c)] for i in range(r)]; fa, fb = sum(A, []), sum(Bm, []); w = mul(col(fa, 2, 3), col(fb, 3, 4)); ok(col(fa, 2, 3) == [[1, 3, 5], [2, 4, 6]] and [w[i][j] for j in range(4) for i in range(2)] == [11, 14, 6, 8, 20, 26, 6, 8], 'the wrong call', 'the rows 1 3 5 and 2 4 6', '11 14  6  8'.replace('  ', ' '))
ok([1, 2, 3, 9, 9, 4, 5, 6, 9, 9][1*5+2] == 6 and 2*64+3 == 131, 'leading dimension', '1 × 5 + 2 = 7', '2 × 64 + 3 = 131')
c = 2 * 4096**3; ok(c == 137438953472 and round(c/121e6) == 1136 and round(c/257e6) == 535 and round(4096**3/32/1e6) == 2147 and round(100*1136/1500) == 76 and 1500-1136 == 364, 'limits', '137,438,953,472', '1,136 µs', '535 µs', '2,147 million', '1,136 / 1,500 = 76 %', '364 µs')
ok(512//128 * 1024//128 == 32 and 512//64 * 1024//64 == 128 and round(2*512*256*1024/121e6, 1) == 2.2 and 2*4096 == 8192, 'GPT layer', '4 × 8 = 32 thread blocks', '8 × 16 = 128 thread blocks', '2 × 512 × 256 × 1,024 / 121 million million per second = 2.2 µs')
ok(2*170 == 340 and 32*32 == 1024 and 1024-3*340 == 4 and round(1024/340, 2) == 3.01 and 5504//128 == 43 and 43*32 == 1376 and round(1376/340, 2) == 4.05 and 1376-4*340 == 16, 'rounds', '1,024 / 340 = 3.01', '4 thread blocks alone', '1,376 / 340 = 4.05', 'for 16 thread blocks')
ok(16*32*4 == 2048 and 4096//256 == 16 and 4096//128 == 32, 'the library\'s pieces', '2,048 = 12 × 170 + 8', '12.05', '33.6 million', '67.1 million', '43,520 for each tick')
ok(12*170+8 == 2048 and round(2048/170, 2) == 12.05 and round(128*256*1024/1e6, 1) == 33.6 and round(128*128*4096/1e6, 1) == 67.1 and 170*128*2 == 43520 and round(4000000/65535, 2) == 61.04 and 32*128 == 4096, 'blocks and ticks', '4,000,000 / 65,535 = 61.04', '32 × 128 = 4,096 numbers')
ok(5//1 == 5 and [4*5+0, 4*5+3, 4*261] == [20, 23, 1044], 'who fetches what', '5 × 4 = 20', '20 / 32 = 0, rest 20', '20 / 128 = 0, rest 20', 'to 1,044', 'row 32, k = 20 to 23 again; for B k = 8, columns 20 to 23')
ok(1*4+2 == 6 and 32*128 == 4096 and round(4096**2*4/1e6) == 67 and round(8*4096**2*4/1e6) == 537 and 5*8 == 40, 'folding', '6 = 1 × 4 + 2', '32 × 128 = 4,096 rows', 'columns 40 to 47')
ok([round(x, 4) for x in (1.23*.71, .57*1.36, 2.9*.44, 1.23*.71-.57*1.36+2.9*.44)] == [.8733, .7752, 1.276, 1.3741], 'types by hand', '= 0.8733 − 0.7752 + 1.276 = 1.3741')
q = lambda x, k: round(x / 2.0**(math.floor(math.log2(abs(x))) - k)) * 2.0**(math.floor(math.log2(abs(x))) - k)
for k, say_, s in ((7, '1.2266, 0.5703, 2.9062 and 0.7109, −1.3594, 0.4395', 1.3739), (3, '1.25, 0.5625, 3 and 0.6875, −1.375, 0.4375', 1.3984)):
    a, b = [q(x, k) for x in (1.23, .57, 2.9)], [q(x, k) for x in (.71, -1.36, .44)]; ok(round(sum(x*y for x, y in zip(a, b)), 4) == s and all(abs(float(u) - v) < 6e-5 for u, v in zip(re.findall(r'−?[\d.]+', say_.replace('−', '-').replace('-', '−'))and [x.replace('−', '-') for x in re.findall(r'−?\d[\d.]*', say_)], a + b)), f'{k} bits', say_, str(s))
ok(786*64 == 50304 and 50304-50257 == 47 and math.ceil(50257/64) == 786 and round(257/121, 1) == 2.1, 'vocabulary', '786 × 64 = 50,304', 'The 47 extra', '257 / 121 = 2.1')
v = lambda p: float(re.search(p, t)[1].replace(',', '')); x, b16, f32 = v(r'bfloat16 ([\d.]+) times faster than float32 and'), v(r'peak: (\d+) % of it, against'), v(r'% of it, against (\d+) % for 32'); ok(abs(257/121*b16/f32 - x) < .1, f'the factor {x} from {b16} and {f32}: {257/121*b16/f32:.2f}')
m = 4000000*64/1e6; ok(m == 256 and round(3*m/1.7) == 452, 'tiny products', '768 MB / 1.70 TB per second = 452 µs')
ok(16*1024*1024 == 16777216 == 4096**2 and 1024**2 == 1048576, 'counts', '16,777,216', '1,048,576 bytes', '30 %')
ok(max(float(x) for x in re.findall(r'\| ([\d.e+-]+)$', rd('ladder'), re.M)) <= 3.5e-4, 'largest difference', '0.00035')
ok(1044//32 == 32 and 1044%32 == 20 and 1044//128 == 8 and 1044%128 == 20 and 4096*4096//32 == 524288 and 4*524288+2048 == 2099200 and 3*524288+24*2048 == 1622016 and '1,622,016' in rd('busy') and '2,099,200' in rd('busy') and 512//32 * 1024//32 == 512, 'round 2', '524,288', '2,099,200', '1,622,016', '32 × 16 = 512')
ok(all(len(re.findall(x, rd('batch'))) == 3 for x in ('65535 products of 4 x 4: 1 l', '65536 products of 4 x 4: 2 l')), 'launches')
ok('lambda a, b: (a.unsqueeze(3) * b.unsqueeze(1)).sum(2)' in open('lesson14/own.py').read(), 'the compiled line', 'f = torch.compile(lambda a, b: (a.unsqueeze(3) * b.unsqueeze(1)).sum(2))')
print('FAIL' if bad else 'ok', bad); sys.exit(bool(bad))
