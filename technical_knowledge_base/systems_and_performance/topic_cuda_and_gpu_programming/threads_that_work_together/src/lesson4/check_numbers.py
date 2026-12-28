"""The numbers of the lesson that are written by hand in the text, against the runs (out/) and against sums done here. Run from src/ after build.sh: python3 lesson4/check_numbers.py"""
import html, re, sys
R = lambda f: open('lesson4/out/' + f).read(); page = open('../index.html').read(); bad = 0
flat = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s)))
t = flat(page[page.index('id="t-read"'):page.index('id="t-adv"')]); adv = flat(page[page.index('id="t-adv"'):page.index('id="t-more"')])
def ok(c, say, *phrases, where=t):
    global bad
    for p in phrases:
        if p not in where: bad += 1; print('NOT ON THE PAGE', p)
    if not c: bad += 1; print('WRONG', say)
n = 1048576; loss = [i * 7 % 23 * .25 for i in range(n)]; S = [sum(loss[b * 256:b * 256 + 256]) for b in range(10)]
T = R('times.txt'); mid = lambda w: sorted(float(x) for x in re.findall(r'time \| ' + re.escape(w) + r' +\| +([\d.]+)', T))[1]
at = max(float(x) for x in re.findall(r'time \| [^|]*\| +([\d.]+)', T.split('134,217,728')[0]))
ok(loss[:6] == [0, 1.75, 3.5, 5.25, 1.25, 3] and loss[261] == 2.5 and sum(loss) == 2883582.25, 'the losses', '0, 1.75, 3.5, 5.25, 1.25, 3', 'loss[261] = 2.5', '2883582.25')
ok(S[:3] == [701, 705.25, 703.75] and sum(S[:2]) == 1406.25 and sum(S) == 7040.25 and sum(loss[:200]) == 549.25, 'sums of thread blocks', '701 + 705.25', '1,406.25', '7,040.25', '549.25')
ok(loss[256] + loss[384] == 10.25 and loss[256] == 5.25 and 5.25 + 1.75 == 7, 'one wrong pair', '5.25 + 5 = 10.25', 'It got 7')
ok(1.15 < at * 1000 / n < 1.25, ('nanoseconds each', at), '1.2 nanoseconds for each'); ok(1900 < at / (n * 4 / 7.0e6) < 2200, 'two thousand times', '= 4.2 MB', 'is 0.6 µs')
ok(round(25.25 / 2.75) == 9, 'additions kept', '25.25 / 2.75 ≈ 9'); ok(256 * 4 == 1024 and n // 256 == 4096, 'sizes', '256 × 4 = 1,024', '1,048,576 / 256 = 4,096')
ok(170 * 1536 // 256 == 1020 and 1020 * 256 == 261120, 'the chain', '170 × 6 = 1,020', '1,020 × 256 = 261,120')
ok(170 * 48 == 8160 and 2**22 == 4194304 and 2**28 < 369098752 < 2**29 and 369098752 % 32 == 0 and abs(369098752 - 369098750) < 16, 'float32 and warps', '170 × 48 = 8,160', '4,194,304', '32 apart')
ok(sum(loss[100:132]) == 91.25 and loss[100] == 2.5, 'one warp', 'together 91.25', 'came out was 2.50'); ok(4.5 < at * 1000 / 256 / 1000 < 5.5, '256 places', '/ 256 = 5 µs')
x = [2, 5, 11, 4, 1, 9, 8, 17]; r1 = [x[i] + x[i + 4] for i in range(4)]; r2 = [r1[0] + r1[2], r1[1] + r1[3]]
ok(r1 == [3, 14, 19, 21] and r2 == [22, 35] and sum(x) == 57, 'halving by hand', '3, 14, 19, 21', '3 + 19 = 22 and 14 + 21 = 35', '22 + 35 = 57')
ok([5 + h for h in (128, 64, 32, 16, 8)] == [133, 69, 37, 21, 13], 'thread 5', 's[133], then s[69], s[37], s[21], s[13]')
O = R('orders.txt').split('\n')
for l, (k, r, lo, hi) in zip(O, ((2520, 24, 3, 42), (24, 24, 42, 42), (420, 80, 22, 130), (48, 48, 42, 42))): ok(f'orders {k} right {r} smallest {lo} largest {hi}' in l, l)
ok(True, '', '+=2,520243 and 42', 'no barrier4208022 and 130', 'with barriers484842', '3 + 60 + 60 = 123', '15 + 27 = 42'); C = R('order.txt'); ok(C.count(' 705.25') == 10 and C.count(' 1406.25') == 12, 'the closed box of section 8', 'ten of ten launches')
ok(loss.count(5.5) == 45590 and max(loss[:n]) == 5.5, 'losses of 5.5', '45,590 are 5.5', where=adv) if max(loss) == 5.5 else ok(loss.count(5.5) == 45590, 'losses of 5.5', '45,590 are 5.5', where=adv)
ok(sum(v > 5 for v in loss[:256]) == 22 and n // 32 == 32768 and round(3501444 / n, 1) == 3.3, 'counters', '22 in block 0', '= 3.3 cycles', where=adv)
W = R('listings.txt'); runs = lambda n: re.findall(r'== ' + re.escape(n) + r' ?\n([\s\S]*?)exit (\d+)', W); RT = 'sum 2883582.25,'   # the listings as printed (check_listings.py)
ok(all(len(runs(k)) == c and all((RT in x) == r and e == '0' for x, e in runs(k)) for k, c, r in (('race as printed', 5, 0), ('race with the line of section 2', 5, 1), ('right as printed', 5, 1), ('right without its barrier (Your turn)', 5, 0), ('right with the barrier inside the if (section 7)', 5, 1), ('the same, one more barrier before the last line', 5, 1), ('right with return at the top, 1,000,000 losses', 5, 0))), 'listings')
ok([e for _, e in runs('the same, one more barrier behind the last line')] == ['124'] * 3 and all(len(runs(k)) == 5 and all('ended, wrong 0' in x and e == '0' for x, e in runs(k)) for k in ('small quarter', 'small fourth')), 'section 7', 'it never ends', 'two whole, six finished', 'right, 5 of 5. The cure')
print('FAIL' if bad else 'ok', bad); sys.exit(bool(bad))
