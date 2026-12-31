"""The numbers written by hand in the text against the recorded runs (out/*.txt), the small machine and plain arithmetic.  python3 lesson12/check_numbers.py"""
import html, os, re, sys
from itertools import combinations
H = os.path.dirname(os.path.realpath(__file__)); D = lambda n: open(f'{H}/out/{n}.txt').read(); sys.dont_write_bytecode = True
s = open(H + '/../../index.html').read(); s = s[s.index('id="t-read"'):s.index('id="t-sim"')]; s = re.split(r'<div class="tab" id="t-adv"', s)[0]
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'</(td|th|p|li|h\d)>', ' ', re.sub(r'<(script|style)\b.*?</\1>', ' ', s, flags=re.S))))); bad = []
def ok(name, cond, *phrases):
    miss = [p for p in phrases if p not in t]; print('ok  ' if cond and not miss else 'BAD ', name, *miss); (cond and not miss) or bad.append(name)
N = lambda n: [int(x.replace(',', '')) for x in D(n).split()]
ok('more than half a million missing each time', all(2e6 - x > 5e5 for x in N('count')), 'more than half a million steps are missing each time')
R = {}   # every order of read, add, write of two threads
for c in combinations(range(6), 3):
    m, reg, at = 20, [0, 0], [0, 0]
    for i in range(6):
        k = 0 if i in c else 1
        if at[k] == 0: reg[k] = m
        elif at[k] == 1: reg[k] += (8, 5)[k]
        else: m = reg[k]
        at[k] += 1
    R[m] = R.get(m, 0) + 1
ok('20 orders', R == {33: 2, 28: 9, 25: 9}, 'only 2 of them give 33', 'Of the 20 orders, 2 give 33, 9 give 28 and 9 give 25')
r = N('race'); ok('race: three wrong, two right', sum(x != 2000000 for x in r) == 3 and len(r) == 5 and sum(x < 1000000 for x in r) == 1, 'Three starts are wrong. Two are right', 'One start gave less than 1,000,000')
m = 0; a = m; m += 1; m += 1; m = a + 1; b = m; m += 1; m += 1; three = m; m = b + 1; ok('six additions give 2', three == 3 and m == 2, 'Six additions, and the result is 2')
q = [(int(a), int(b)) for a, b in re.findall(r'(\d+) additions each: +(\d+) of 3000', D('rare'))]; ok('rare', q[0] == (10, 0) and q[-1][1] > 2700, 'With 10 additions each, not a single one', 'nearly every round is wrong')
o = D('onecpu').split('- 1,000 million'); ok('one CPU', o[0].count('\n2000000') == 5 and [x for x in re.findall(r'^\d+$', o[1], re.M)].count('2000000000') == 1, 'All five starts printed 2000000', '4 of our 5 starts were wrong')
T = [(int(a), k, float(z), float(y)) for a, k, z, y in re.findall(r'threads (\d), ([^:]+): sleeps (\d+) .*?time ([\d.]+) ms', D('times'))]
g = lambda a, k: sorted(y for x, j, z, y in T if x == a and k in j)[1]; ok('price', round(g(4, 'for each')) == 70 and g(1, 'no lock') / g(2, 'own') == 2 and g(1, 'for each') / 2 == 8.5 and all(1 <= z <= 2 for x, j, z, y in T if x == 1 or 'own' in j), 'the 17.0 ms of one thread. They needed 70', '17.0 ms / 2,000,000 = 8.5 billionths', 'The 1 or 2 sleeps', 'this was twice as fast as one thread without a lock')
ok('a million additions, 0.2 ms', g(1, 'no lock') / 2 == .2, 'A million additions take about 0.2 ms', 'can make all of its million additions')
f = D('futex'); ok('futex without strace', f.count('threads 1, steps 2000000: calls 0,') == 7 and all(int(x) > 3e5 for x in re.findall(r'threads 2, steps 2000000: calls (\d+)', f)) and f.count('steps 2000000') == 21, 'The free lock never needs the kernel', 'hundreds of thousands of calls')
q = re.split('- one thread', D('futex_guest')); ok('futex in the guest', all(int(x) > 3e5 for x in re.findall(r'(\d+) +syscalls', q[0])) and re.findall(r'(\d+) +syscalls', q[1]) == ['1'])
z = D('starts') + D('starts_busy'); L = re.findall(r'^ +(\d+) (right|wrong) (\S+) (\S+)', D('starts'), re.M); ok('overlap', all(d == 'two-cpus' and o == 'overlap' for k, w, o, d in L if w == 'wrong') and sum(int(k) for k, w, o, d in L if w == 'right' and d == 'same-cpu' and o != 'overlap') > .9 * sum(int(k) for k, w, o, d in L if w == 'right') and all(155 < int(x) for x in re.findall(r'(\d+) of 300', D('starts'))), 'In all these wrong starts the threads ran on two CPUs at the same time', 'between about half and nearly all')
a, b = D('starts').split('- one CPU')[1].split('- two CPUs'); w = [int(x) for x in re.findall(r'^(\d+) wrong', b, re.M)]; ok('single add instruction', a.count('right') == 5 and 'wrong' not in a and w and all(1e5 < 2e6 - x < 1e6 for x in w), 'it lost hundreds of thousands out of two million')
ok('fresh starts', D('starts').count('of 300 starts wrong') == 3, 'We then started the program 300 times', 'only 2 of 300 starts were wrong')
ok('order', len(re.findall(r'(?:LOCK|SC): both read 0 in 0 of 1000000', D('order'))) == 6, 'in 0 of three million rounds', 'in their default order, also 0')
f = D('free'); y = [int(x.replace(',', '')) for x in re.findall(r'GIL=0 count_one ([\d,]+)', f)]; ok('free-threaded += 1 loses about half', all(.9e6 < x < 1.1e6 for x in y) and len(y) == 3, 'even steps += 1 loses about half', 'officially supported since 3.14')
c = re.findall(r'^(.+?) +2 thread\(s\): .*, ([\d.]+) CPUs busy', D('cpus'), re.M); ok('CPUs busy', all((float(v) < 1.05) == ('loop' in k) for k, v in c if 'sleep' not in k))
ok('crash', D('crash').split('\n')[:2] == ['Segmentation fault (core dumped)', 'exit code 139'] and 'goes on' not in D('crash') and 128 + 11 == 139, 'exit code 139')
ok('python lock', 'FUTEX_WAIT' in D('pylock'), 'its waiting threads sleep in the same system call'); ok('versions', all(x in D('versions') for x in ('3.13.5', '14.2.0', '2.41', '6.8.0')), 'glibc 2.41, the C library here')
print('problems', len(bad)); raise SystemExit(bool(bad))
