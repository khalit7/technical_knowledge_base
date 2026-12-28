"""The numbers of the lesson that are written by hand in the text, against the runs (out/) and against sums done here. Run from src/ after build.sh: python3 lesson1/check_numbers.py"""
import html, re, sys
H = 'lesson1/'; page = open('../index.html').read(); t = page[page.index('id="t-read"'):page.index('id="t-adv"')]
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', t))); bad = 0; T = open(H + 'out/times.txt').read(); rows = [l.split() for l in open(H + 'out/blocks.txt').read().split('\n')[1:] if l]
def ok(c, say, *phrases):
    global bad
    for p in phrases:
        if p not in t: bad += 1; print('NOT ON THE PAGE', p)
    if not c: bad += 1; print('WRONG', say)
mid = lambda w: sorted(float(x) for x in re.findall(re.escape(w) + r' \| median ([\d.]+)', T)); back, done, card, copy, proc, again = (mid(w)[1] for w in ('the launch has returned', 'the kernel is done', 'numbers: address on the card', 'cudaMemcpy, then the kernel', 'address of the processor, first launch', 'the same array, second launch'))
S = open(H + 'out/small.txt').read(); assert 170 * 1536 == 261120; src = open(H + 'square.cu').read().rstrip().split('\n')
ok(len(src) == 27 and src[3].startswith('__global__') and src[6] == '}' and 'main' in src[8] and '<<<' in src[17] and 'DeviceToHost' in src[18] and 'wrong++' in src[21], 'line numbers', '27 lines', 'lines, 4 to 7')
ok(1000 - 3 * 256 == 232 and 'wrong: 232 of 1000' in S and 4 * 256 - 1000 == 24, 'rounding', '1,000 − 768 = 232', '1,024 − 1,000 = 24')
for b, th, x, y in ((0, 5, 2.5, 6.25), (1, 5, 130.5, 17030.25), (3, 231, 499.5, 249500.25), (2, 10, 261, 68121)): i = b * 256 + th; ok(i * .5 == x and x * x == y, (b, th), f'{b} × 256 + {th} = {i:,}', f'{y:,g}' if y < 1000 else f'{y:,}')
ok((1000 + 255) // 256 == 4 == (1024 + 255) // 256 and 1279 / 256 < 5 and (257 + 255) // 256 == 2 and 512 - 257 == 255, 'round up', '1279 / 256', '512 − 257 = 255')
n = 1 << 28; ok(n == 268435456 and round(n * 8 / 1e9, 2) == 2.15 and round(n * 8 / done / 1e6, 2) == 1.53 and abs(done - 1405) < .5, 'memory speed', '268,435,456 × 8 = 2.15 GB', '1.53 TB per second', '0.001405 s')
ok(max(mid('the kernel is done')) / min(mid('the kernel is done')) < 1.01 and 500 < done / back < 1500, 'spread', 'agreed within 1 %', 'about a thousandth')
m = 1 << 24; ok(proc / card > 500 and 11.5 < proc / copy < 12.5 and round(m * 4 / 1e6) == 67 and abs(round(copy - card) - 3670) < 1 and round(m * 4 / (copy - card) / 1e3) == 18 and round(m * 4 / proc / 1e3, 1) == 1.4 and 95 < again < 106, ('wrong memory', proc / card, proc / copy), 'more than 500 times slower', 'about 12 times slower', '3,670', 'about 100 µs', '261,120')
ok(len(rows) == 63 and all(int(r[2]) == (int(r[0]) + int(r[1]) - 1) // int(r[1]) and r[4] == r[0] and r[5] == '0' and int(r[6]) == int(r[3]) - int(r[0]) and r[8] == '0' for r in rows), 'live box', '63 pairs')
late = open(H + 'out/late.txt').read(); ok(late.count('correct launch: an illegal memory access') == 6 and 'out of memory' in late, 'late', 'asked after the next, correct launch: an illegal memory access'); ok(6 * .5 == 3 and 9 * .5 == 4.5, 'figure B', 'x[6] is 6 × 0.5 = 3, so y[6] becomes 9'); ok(min(float(x) for x in re.findall(r"first launch \| median [\d.]+ \| least ([\d.]+)", T)) > 45000, 'scatter', '45,000 to 55,000')
ok('invalid argument' in S and 'exit code 139' in S, 'errors', 'Segmentation fault', 'invalid argument'); ok(32607 * 2**20 > 32e9, 'memory', '32 GB on this card')
adv = html.unescape(re.sub(r'<[^>]+>', '', page[page.index('id="t-adv"'):page.index('id="t-more"')])); A = open(H + 'out/adv.txt').read(); num = lambda p: re.search(p, A)[1]
for p, s in ((r'blocks of 32: (\d+) us', '32 threads take {} µs'), (r'as many: (\d+) us\ny = 2x, 2\^28 floats, thread blocks of 64', 'does nothing takes {} µs'), (r'1024 \(how many: us\).* 171: (\d+)', '171 take {}'), (r'256 \(how many: us\).* 1021: (\d+)', '1,021 take {}'), (r'launch and wait each time: ([\d.]+)', 'each time {} µs'), (r'one wait: ([\d.]+)', 'one wait {} µs'), (r'int index -(\d+)', '−{}')):
    v = num(p); s = s.format(v if '.' in v else f'{int(v):,}'); bad += s not in adv; s in adv or print('NOT IN ADVANCED', s)
print('FAIL' if bad else 'ok', bad); sys.exit(bool(bad))
