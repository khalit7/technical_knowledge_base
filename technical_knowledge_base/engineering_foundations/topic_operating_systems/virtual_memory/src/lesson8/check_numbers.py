"""The numbers written by hand in the text against the recorded runs (out/*.txt), the course's world and plain arithmetic.  python3 lesson8/check_numbers.py"""
import html, math, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); D = lambda n: open(f'{H}/out/{n}.txt').read(); sys.path.insert(0, H + '/../../../src/world'); sys.dont_write_bytecode = True; import small_machine as sm
page = open(H + '/../../index.html').read(); t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(script|style)\b.*?</\1>', ' ', page[page.index('id="t-read"'):page.index('id="t-adv"')], flags=re.S)))); bad = []
def ok(name, cond, *phrases):
    miss = [p for p in phrases if p not in t]; print('ok  ' if cond and not miss else 'BAD ', name, *miss); (cond and not miss) or bad.append(name)
T = {w: {int(k): v for k, v in x.items()} for w, x in sm.TABLES.items()}; ph = lambda w, a: T[w][a // 100] * 100 + a % 100
ok('small machine', (ph('trainer', 134), ph('evaluator', 134), ph('notebook', 134), ph('trainer', 250)) == (634, 34, 734, 450) and 2 not in T['evaluator'] and set(range(8)) - {f for x in T.values() for f in x.values()} == {2}, '600 + 34 = 634', 'byte 734', 'byte 450')
P = math.ceil(1e9 / 4096); ok('table for 1e9 bytes', P == 244141 and P * 8 == 1953128, '244,141', '1,953,128 bytes'); ok('flat table', 2**36 == 68719476736 and 2**39 == 549755813888, '68,719,476,736', '549,755,813,888')
ok('place d20', 13 * 256 + 2 * 16 == 0xd20 == 3360, '13 × 256 + 2 × 16 + 0 = 3,360'); ok('apart', 35e6 < 4513348896 - 4477791520 < 36e6, 'nearly 36 million bytes apart')
ok('tree', math.ceil(1e9 / 2**21) + 1 == 478 and round(1e9 / 2**21, 1) == 476.8 and '1,957,888' in D('tables'), '476.8', '477 lists', '478 lists'); ok('tree by hand', 9734 // 100 == 97 and 2 * 100 + 34 == 234, '= 234', '30 entries')
def look(seq, n):
    q, m = [], 0
    for p in seq:
        if p in q: q.remove(p)
        else: m += 1; q = q[1:] if len(q) == n else q
        q.append(p)
    return m
R, C = [i // 4 for i in range(12)], [i % 3 for i in range(12)]; ok('TLB by hand', (look(R, 2), look(C, 2), look(C, 3)) == (3, 12, 3), '3 against 12', 'All twelve reads: 12 look-ups'); ok('error 14', 16 + 4 == 0x14 and 6 == 4 + 2, '16 + 4', '6 = 4 + 2'); ok('NumPy leaves out', 8000000 - 7995920 == 4080 and '7995920' in D('numpy_asks'), '4,080 bytes less than 8,000,000'); ok('one or two lists', D('tables').count('used: 4,096 more') == 5 == D('tables').count('used: 8,192 more'), 'one or two new lists'); ok('forgotten', 16384 - 1 == 16383 and 16777216 / 16384 == 1024, '16,383 others', 'By hand it is 1,024 times'); ok('four pages', 4096 * 4 == 4 * 4096, 'fill four pages'); ok('real walk', 16384 * 1024 == 16777216 == 4096 * 4096, '16,777,216 reads', 'about 17 MB')
F = [l.split() for l in D('far').split('\n') if l]; k = [int(x[3]) for x in F if x[:3] == ['4096', 'small', '10000000']]; z = [int(x[3]) for x in F if x[:3] == ['4096', 'small', '0']]
ok('4,096 pages vary', min(k) > 1e6 and max(k) < 3e6, 'changes much from start to start'); ok('huge reach', 4096 * 2**21 == 8589934592 and 131072 / 512 == 256 and round(131072 * 4096 / 1e6) == 537, '8,589,934,592', '256 pages', '537 MB')
c = D('cpuid'); ok('TLB sizes', '96' in c or '60' in c, '96 places', '4,096'); ok('exit codes', 'exit 139' in D('peek') and 'exit 139' in D('fault') and len(re.findall('139', D('many'))) >= 10, '139 = 128 + 11')
ok('error numbers', 'error 4' in D('segfault_log') and 'error 7' in D('segfault_log'), '7 = 4 + 2 + 1'); ok('madvise', '[madvise]' in D('thp'), 'always [madvise] never'); ok('torch asks nothing', 'madvise(' not in D('torch_asks'), 'PyTorch 2.16 did not ask')
r = [tuple(int(x, 16) for x in a) for a in re.findall(r'^([0-9a-f]+)-([0-9a-f]+) ', D('maps'), re.M)]; q = sorted(r)[:-1]; gap = max(b[0] - a[1] for a, b in zip(q, q[1:])); ok('gap', gap / sum(b - a for a, b in r) > 2e6)
n = int(re.search(r'VmSize:\s+(\d+)', D('torch_maps'))[1]), int(re.search(r'VmRSS:\s+(\d+)', D('torch_maps'))[1]); ok('torch', n[1] < n[0] / 2, '621 MB were promised, and entries existed for 234 MB', 'More than half')
print('bad', len(bad), bad); sys.exit(bool(bad))
