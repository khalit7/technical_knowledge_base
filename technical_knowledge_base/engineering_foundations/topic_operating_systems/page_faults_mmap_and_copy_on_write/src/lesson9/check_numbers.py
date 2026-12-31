"""The numbers written by hand in the text against the recorded runs (out/*.txt), the course's world and plain arithmetic.  python3 lesson9/check_numbers.py"""
import html, json, math, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); D = lambda n: open(f'{H}/out/{n}.txt').read(); I = lambda s: int(s.replace(',', ''))
page = open(H + '/../../index.html').read(); t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(script|style)\b.*?</\1>', ' ', page[page.index('id="t-read"'):page.index('id="t-adv"')], flags=re.S)))); bad = []
def ok(name, cond, *phrases):
    miss = [p for p in phrases if p not in t]; print('ok  ' if cond and not miss else 'BAD ', name, *miss); (cond and not miss) or bad.append(name)
P = json.loads(re.search(r'window\.PFD=(.*);', page)[1]); F = P['fork']; z = P['ten']
ok('10 GB', z[1][0] - z[0][0] == 10000 and z[1][1] == z[0][1] and abs(z[2][1] - z[1][1] - 500) < 3 and abs(z[3][1] - z[2][1] - 500) < 3, '10,000 MB more', '500 MB written, 500 MB more')
ok('after import torch', 621 - 234 == 387, '621 − 234 = 387'); ok('GiB', round(1e12 / 2**30) == 931 and '931. GiB' in D('promise_too_much'), '1,073,741,824')
ok('fork by hand', F['faults'] == 4 and F['copies'] == 2 and F['still_shared'] == [0, 2] and [r['frames'] for r in F['rows']] == [4, 5, 5, 6, 6] and [r['copied'] for r in F['rows']] == [None, 0, None, 1, None], '4 writes, 4 faults, 2 copies', 'would have needed 8 frames')
last = F['rows'][-1]['tables']; free = set(range(8)) - {f for x in last.values() for f in x.values()}; ok('check yourself, fork', free == {3, 7} and last['trainer']['0'] == last['worker 0']['0'] == 5, '(3 or 7)')
ok('first touch by hand', 2 * 100 + 20 == 220, '2 × 100 + 20 = byte 220'); f = [I(x) for x in re.findall(r'([\d,]+) faults', D('first_touch'))]; ok('first touch', f == [0, 1, 2499, 0, 7500] and 40960000 / 4096 == 10000, '2,499 faults', '7,500 faults')
q = [float(x) for x in re.findall(r'write ([\d.]+) ns', D('times'))]; w = lambda n: [int(x) for x in re.findall(n + r'[^:]*: (\d+) ns', D('parts'))]; hi = [x for x in q if x > 100]; lo = [x for x in q if x < 100]
ok('times', min(hi) > 500 and max(hi) < 850 and max(lo) < 13 and all(500 < x < 800 for x in w('first write')) and all(180 < x < 200 for x in w('first read')) and all(100 < x < 230 for x in w('memset')) and round(1e9 / 4096) == 244141 and round(244141 * .6e-6, 2) == .15, '0.5 to 0.8 microseconds', '0.01', '0.15 s')
ok('huge pieces', set(re.findall(r'^(\d+) faults', D('huge_pieces'), re.M)) == {'290', '801'} and 271 + 19 == 290 and 783 + 18 == 801, '271 + 19 = 290 faults', '783 + 18 = 801')
ok('read-ahead', 145000 < 100e6 / 680 < 149000 and '680 major faults' in D('torch_faults'), 'about 147,000 bytes'); ok('fixed counts', D('walk_small').count(' 0.2 MB') == 2 and '32.3 MB' in D('walk_small'))
ok('tensor', re.findall(r'forkserver own MB: (\d+)', D('tensor_data')) == ['255', '155'] and min(P['grow']['list'][2]) >= 0, '255 MB for each worker as an array, 155 as a tensor'); fs = [int(x) for k in ('list', 'array') for x in re.findall(r'worker 0 +(\d+)', D('workers_' + k + '_forkserver'))]; ok('own Python and PyTorch', 153 <= 191 - 36 <= 157 and 190 < min(fs) < 193 and 243 < max(fs) < 246, '155 MB for its own Python and PyTorch')
ok('a tenth', 4096 // 80 == 51 and round(.9 ** 51, 3) == .005 and 200 * 1000 / 2 == 100000, '4,096 / 80 = 51', '0.005', '995')
g = D('read_zeros'); ok('zeros', all(x in g for x in ('10,004 faults', '+0.1 MB', '9,999 faults', '+41.0 MB')), '10,004 faults', '9,999 faults more, and 41.0 MB')
ok('rows', 5000 * 1024 == 5120000 == 1250 * 4096 and 9999 * 1024 == 10238976 and 10238976 / 4096 == 2499.75 and 10000 * 1024 == 10240000 == 2500 * 4096, '10,238,976', '2,499.75', '5,120,000 / 4,096 = 1,250')
al = {int(x) for x in re.findall(r'(\d+) faults', D('all_rows'))}; ok('neighbours', min(al) >= math.ceil(2500 / 16) == 157 and max(al) < 160, '2,500 / 16 = 156.3', 'at least 157 groups')
ok('copied pages', 2500 * 4096 == 10240000 and 'of its own   0.5 MB' in D('fork_copy') and '11.1 MB' in D('fork_copy'), '10.24 MB', '0.5 MB of its own'); ok('floats', '32.3 MB' in D('read_a_list') and '24 bytes' in D('name_sizes'), '1,000,000 × 32 = 32 MB')
G = P['grow']; ok('names', 52 + 80 == 132 and G['list'][-1][1] == 133 and {x[1] for x in G['array']} == {52} and '77 bytes' in D('name_sizes') and '36 bytes' in D('name_sizes') and 8 * 10e6 * 80 == 6.4e9, 'climbs to 133 MB', '52 + 80 = 132', '8 × 800 MB = 6.4 GB')
ok('worker 1', max(abs(a - b) for v in G.values() for _, a, b in v) <= 3, 'within 3 MB'); ok('pickle', '10240162' in D('pickled'), '10,240,162 bytes'); m = D('modes'); ok('modes', 'r+ the table 0.0 the file 0.0' in m and 'c the table 0.0 the file 3.0' in m and 'read-only' in m, 'NumPy refuses the line')
L = P['load']; ok('weights', L[0][1] <= 1 and [x[1] for x in L[1:]] == [54, 204, 155] and L[3][0] == 51 and P['read'][0][0] == 200 and P['read'][3][1] <= 5 and 'MAP_PRIVATE' in D('load_calls'), 'PyTorch maps privately', '8 × 200 = 1,600 MB')
R = P['rows']; ok('rows from the disk', R['told'] == R['read'] == 992 * 4096 and R['map'] == 108498944 and 131072 / 4096 == 32 and '131,072' in D('rows'), '992 × 4,096 = 4,063,232', '108 MB to deliver 1 MB', '32 pages')
ok('import torch', set(re.findall(r'(\d+) major', D('torch_faults'))) == {'680', '0'}, '680 and 0 major faults'); ok('cut', 'exit 135' in D('cut'), '135 = 128 + 7'); ok('eight servers', 8 * 14 == 112, '8 × 14 = 112 GB')
print('bad', len(bad), bad); sys.exit(bool(bad))
