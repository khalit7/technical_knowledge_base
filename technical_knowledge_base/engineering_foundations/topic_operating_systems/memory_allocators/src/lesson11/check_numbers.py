"""The numbers written by hand in the text against the recorded runs (out/*.txt), the course's world and plain arithmetic.  python3 lesson11/check_numbers.py"""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); O = lambda n: open(f'{H}/out/{n}.txt').read(); page = open(H + '/../../index.html').read()
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(script|style)\b.*?</\1>', ' ', page[page.index('id="t-read"'):page.index('id="t-adv"')], flags=re.S)))); bad = []
D = json.loads(re.search(r'window\.MAD=(.*);', page)[1]); K = {int(k): v for k, v in D['keep'].items()}; S = D['service']; X = D['other']
def ok(name, cond, *phrases):
    miss = [p for p in phrases if p not in t]; print('ok  ' if cond and not miss else 'BAD ', name, *miss); (cond and not miss) or bad.append(name)
near = lambda a, b, e: abs(a - b) <= e
p = D['puzzle']; ok('puzzle', p == [9, 223, 221, 421, 221] and near(20000 * 1033 / 1e6, 21, .5), '223 − 9 = 214', '9 + 21 = 30 MB', 'We get 221', 'from 421 back to 221')
ok('ways', 10000 * 4096 == 40960000 and 135168 // 1056 == 128 and re.search(r' 7[78] brk', O('two_ways_library')) and '10001 mmap' in O('two_ways_kernel') and '42.5' in O('two_ways_kernel'), '10,001 questions instead of fewer than 80', '10,000 × 4,096 = 41 MB', '= 128 records', '42.5 MB')
r = [int(x, 16) for x in re.findall(r'0x(\w+)', O('reuse'))]; ok('reuse', r[1] - r[0] == 112 == -(-(100 + 8) // 16) * 16 and r[2] == r[0], '112 bytes after the first')
h = D['heap']; ok('heap', h['free'] == 12 and h['largest'] == 5 and not h['fits'] and h['only_names_left']['pages_still_needed'] == [5, 6], '5 + 4 + 3 = 12 units free', 'two pages, 5 and 6'); u = -(-(1033 + 8) // 16) * 16
ok('record', u == 1056 and 9 * u == 9504 and 10000 + 41 > 9504 > 9000 + 49 and near(20000 * 9504 / 1e6, 190, .5), '9 × 1,056 = 9,504', '190 MB', 'a hole of 9,504 bytes')
f = 1 + 1055 / 4096; ok('pages of a survivor', round(f, 2) == 1.26 and near(20000 * 1.26 * 4096 / 1e6, K[20000][2], 1.5) and near(5000 * 1.26 * 4096 / 1e6, K[5000][2], 1.5) and 4 * u == 4224, '20,000 × 1.26 × 4,096 = 103 MB', '4 × 1,056 = 4,224', '= 26 MB, about as measured', '= 26% of the cases')
ok('keep', K[1] == [213, 211, 0] and K[0] == [213, 0, 0] and K[50000][1:] == [212, 212], 'holds 211 MB'); ok('classes', 1056 - 1033 == 23 and round(23 / 1033, 2) == .02 and all(-(-(n + 8) // 16) * 16 == 1056 for n in (1033, 1048)), '1,056 − 1,033 = 23 bytes')
a = [int(x.replace(',', '')) for x in re.findall(r'([\d,]+) faults', O('again_1000000'))]; b = [int(x.replace(',', '')) for x in re.findall(r'([\d,]+) faults', O('again_100000000'))]
ok('again', a == [246, 242, 0] and all(near(x, 24415, 2) for x in b) and 1003520 == 245 * 4096 and 32 * 1048576 == 33554432 and '1003520' in O('again_calls'), '242 faults', '24,415 faults', '245 pages', '33.6 MB')
ok('names', (16384 - 48) // 80 == 204 and 64 * 204 == 13056 and near(1e6 / 13056 * 1.048576, 81, 1) and '+ 81 MB' in O('names') and 'arenas allocated' in O('arenas'), '64 × 204 = 13,056', '100 × 80 = 8,000 bytes', 'They keep 81 MB', '10,000 × 80 = 0.8 MB')
T = D['threads']; ok('threads', T['many'] == [15, 10, 619, 223] and T['one'] == [15, 10, 109, 37] and near(8 * (67.108864 + 8.388608), 604, .5) and 619 - 15 == 604 and near(8 * 26.4, 211, .5), '37 − 10 = 27 MB', '211 MB together')
four = ('glibc', 'tcmalloc', 'mimalloc', 'jemalloc'); full = {k: X[k]['full'][0] for k in four}
ok('other', [X[k]['usable'] for k in four] == [1048, 1152, 1280, 1280] and near(200000 * 224 / 1e6, 45, .5) and min(full.values()) == 212 and max(full.values()) == 258 and all(min(X[k]['nine']) > 210 for k in four) and X['jemalloc']['threads'] > X['glibc']['threads'] and all(.25 < X[k]['threads'] / X['glibc']['threads'] < .36 for k in ('mimalloc', 'tcmalloc')), 'need 212 to 258 MB', '= 45 MB')
ok('all freed', max(X['glibc']['freed']) < 3 and max(X['mimalloc']['working']) < 3 and max(X['jemalloc']['working']) < .1 * 258 and min(X['mimalloc']['asleep']) == full['mimalloc'] and set(X['jemalloc']['asleep']) == {98} and all(min(X['tcmalloc'][c]) == full['tcmalloc'] for c in ('freed', 'working', 'asleep')), 'when it slept, mimalloc kept everything and jemalloc 98 MB')
ap = [int(x) for x in re.findall(r'freed (\d+) MB', O('apart'))]; ok('kept apart', ap == [212, 22, 21], '22 or 21 MB', 'instead of 212')
ok('started late', 'started late: 0.0 MB' in O('late') and 'count=1500' in O('late'), 'it counted 0.0')
q = O('freed_large').split('\n'); ok('border after a large block', 'mmap' in q[0] and 'mmap' not in q[1] and 'brk' in q[1], 'leaves the border where it was')
g = re.search(r'MA_GPU', page); ok('gpu by hand', g and 6 * 3 == 18 and 6 + 2 == 8 and 6 + 8 == 14 and 6 + 9 == 15, 'Allocated 18, reserved 20, free 2', '6 + 8 = 14 MiB', 'Allocated 15, reserved 40')
L = {k: {r[0]: r[1:] for r in v} for k, v in S.items()}; ok('growth', all(57 <= L['leak'][n + 10][0] - L['leak'][n][0] <= 60 for n in (10, 20, 30)) and L['holes'][40] == [231, 2] and D['trim'] == {'leak': 233, 'cache': 67, 'holes': 11} and L['leak'][40] == [233, 208] and near(50000 * 1033 / 1e6, 51.7, .1) and L['cache'][40][1] == 56, 'about 59 MB more', '231 MB in frames, 2 alive', '231 to 11 MB', '51.7 MB', '233 against 208')
ok('who grew', '+49.6 MiB' in O('who_grew') and round(49.6 * 1.048576, 1) == 52.0 and 'py:6:' in O('who_grew'), 'Line 6', '52.0 MB')
ok('combined problem', 409600000 / 4096 == 100000 and near(10 + 409.6 + 213, 633, .5) and 420 + 211 == 631 and 631 - 410 == 221 and 2 * 631 == 1262, '100,000 faults', '631 − 410 = 221 MB', 'together 1,262')
e = re.findall(r"'VmRSS': (\d+)", O('threads_end')); ok('threads that end', len(e) == 9 and set(e[1:]) == {'37'}, 'before the next one began: 37 MB')
m = [int(x) for x in re.findall(r'(\d+) times', O('top_of_heap'))]; ok('end of the heap', m == [99, 5] and 2 * 1003520 == 2007040 and '1900912' in O('top_of_heap'), 'moved 99 times', 'only 5 times, about 1.9 MB', '2,007,040 bytes')
l = {k: int(v) for k, v in re.findall(r'^(\w+) +\+ *(\d+) MB', O('kept_losses'), re.M)}; ok('kept losses', l['keep'] > 100 and max(l[k] for k in ('backward', 'item', 'no_grad')) < 15)
ok('what tracemalloc sees', re.findall(r'([\d.]+) MB', O('what_is_seen')) == ['100.0', '100.0', '0.0'], 'it saw 100, 100 and 0')
ok('steps written out', round(214 / 10) == 21 and 3 * u == 3168 < 4096 and 36 + 41 == 77 and 77 + 4 == 81 and round(1e6 / 13056) == 77 and 9504 - 1056 == 8448 and 8 + 1 + 19 == 28 and 6 + 6 + 9 + 19 == 40, '3 × 1,056 = 3,168', '135,168 / 1,056 = 128', '1,000,000 / 13,056 = 77', '8,448', '6 and 19 instead of 6, 8 and 11')
half = (1056 * 10 / 4096 - f) / (1056 * 10 / 4096); ok('free pages, every tenth kept', .5 < half < .53)
print('bad', len(bad), bad); sys.exit(bool(bad))
