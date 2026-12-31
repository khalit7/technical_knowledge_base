"""The numbers written by hand in the text and the figures against the recorded runs (out/*.txt), the course's world and plain arithmetic; and that the listings on the page are the programs of this folder.  python3 lesson16/check_numbers.py"""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); D = lambda n: open(f'{H}/out/{n}.txt').read(); page = open(H + '/../../index.html').read(); bad = []
raw = page[page.index('id="t-read"'):page.index('id="t-adv"')]; t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(script|style)\b.*?</\1>', ' ', raw, flags=re.S))))
def ok(name, cond, *phrases):
    miss = [p for p in phrases if p not in t]; print('ok  ' if cond and not miss else 'BAD ', name, *miss); (cond and not miss) or bad.append(name)
# possible disks, counted here again from the rule "each change on its way has arrived or not"
from itertools import product
def place(k):
    c = {'old': 0, 'broken': 0, 'new': 0}
    for cut, *b in product((0, 1), repeat=1 + k):
        f = [('n' if i < k and b[i] else ('' if cut else 'o')) for i in range(3)]; c['old' if f == ['o'] * 3 else 'new' if f == ['n'] * 3 else 'broken'] += 1
    return tuple(c.values())
ok('in place', [place(k) for k in range(4)] == [(1, 1, 0), (1, 3, 0), (1, 7, 0), (1, 13, 2)], '4 disks: 1 old, 3 broken', '8 disks: 1 old, 7 broken', '16 disks: 1 old, 13 broken, and for the first time 2 that are wholly new', '2 × 2 = 4 possible disks')
W = json.load(open(H + '/../../../src/world/numbers.json'))['by_hand (the small machine)']['lesson 16']
ok('world: beside without fsync', W['beside, without fsync'][-1]['possible'] == {'broken': 7, 'new': 1}, '2 × 2 × 2 = 8 possible disks, 1 whole and 7 broken')
ok('world: beside', all('broken' not in s['possible'] for s in W['beside, with fsync']), 'In no step is ckpt broken')
ok('speed', 10_000_000 / 10_000_000 == 1 and 100 * 100 == 10_000 and 10_000_000 + 31_104 == 10_031_104, '10,000,000 bytes / 10,000,000 bytes a second = 1 s', '100 lines, 10,000 bytes', '10,031,104')
pc = sorted(int(re.search(r'fsync [\d,]+ ([\d,]+)', l)[1].replace(',', '')) for l in D('pcsync').strip().split('\n'))[1]; ok('PC', round(pc / 1000, 1) == 5.5 and round(1e6 / 5500, -1) == 180 and abs(50 * .0055 - .275) < 1e-9, 'took 5.5 ms', '1 / 0.0055 s = about 180', '50 × 0.0055 s = about 0.27 s')
c = D('cost'); f = lambda what: sorted(tuple(map(int, x)) for x in re.findall(re.escape(what) + r'[^\n]*?writes (\d+), flushes (\d+)', c))
ok('orders', all(x[1] == 200 for x in f('100 lines, fsync after each')) and set(f('100 lines, one fsync')) <= {(3, 2), (4, 3)} and all(x[1] == 100 for x in f('100 overwrites, fdatasync')) and f('100 overwrites, fdatasync'), '100 instead of 200 for 100 overwrites', 'about three write requests and two such orders')
half = open(H + '/../../../src/world/runs/b4_half_a_checkpoint.txt').read(); ok('half a checkpoint', "{'ckpt.pt': 3001472}" in half and 'old checkpoint: 10003221' in half, 'Of 10,003,221 bytes 3,001,472 were there')
cr = D('crashes'); st = D('steps'); ok('cuts', len(re.findall('PUZZLE', cr)) == 12 and len(re.findall('THREE', cr)) == 27 and len(re.findall(r'^beside +wait \S+ +defaults', st, re.M)) == 39, 'Three calls and three crashes make nine cases', 'the other 11 cuts', '39 cuts')
ok('clean', cr.count('e2fsck exit 0') == 12 and cr.count('recovery complete') == 12, 'It found no fault')
ok('help', len(re.findall('zeros', D('help'))) == 10, '10 of 10')
bk = D('background'); ok('background', len(re.findall(r'\[100\.0, 101\.0\]', bk)) == 3 and 10e6 / 10e6 == 1, 'some layers are from step 100 and the others from step 101', '10 MB at 10 MB a second is 1 s')
ok('large file', 60e6 / 10e6 == 6 and len(re.findall('14,649 old!', D('big'))) == 3 and len(re.findall(' 14,649 new!', D('big'))) == 3 and len(re.findall('zeros', D('big'))) == 3, '60 MB need 6 seconds', '10 to 18 MB are zeros')
ok('trace', 'zeros' in open(H + '/expert/a2.txt').read() and round((2.345498 - 2.345097) * 1000, 1) == .4 and open(H + '/expert/a.txt').read().count("{'new!': 245}") == 3 and '2.345498' in open(H + '/expert/a.txt').read(), '0.4 thousandths')
ok('XFS', open(H + '/expert/b.txt').read().count('XFS way,wait,MB=D 0.2 1\nrename') == 3, 'XFS left 0 bytes')
ok('full disk', D('full').count('iostream error') >= 2 and D('full').count('step 100 loads') == 3, 'basic_ios::clear: iostream error'); ok('sum of cuts', (7 + 6) * 3 == 39, '7 + 6 = 13 cuts')
ok('60 GB', 60 / 1 == 60 and 60 / 600 == .1, '60 s of every 600 s, so 10%')
ok('journal', 3 + 1 + 3 == 7, 'Seven writes instead of three', 'after 0, 1, 2 or 3 writes nothing has happened; after 4, 5, 6 or 7')
pres = [html.unescape(re.sub(r'<[^>]+>', '', p)).strip() for p in re.findall(r'<pre[^>]*>(.*?)</pre>', raw, re.S)]
for n in ('save.py', 'three.py', 'safe_save.py', 'again.py', 'job_save.py'): ok('listing ' + n, any(p.endswith(open(f'{H}/{n}').read().strip()) for p in pres))
print('bad', len(bad), bad); sys.exit(bool(bad))
