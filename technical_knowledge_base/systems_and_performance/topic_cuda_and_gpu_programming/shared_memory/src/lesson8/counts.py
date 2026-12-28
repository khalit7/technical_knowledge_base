"""The profiler's text on standard input: the program's line 'count | name' after each launch, and the counters. Prints: name | launch shape | counter value | ... in plain units."""
import re, sys
t = sys.stdin.read(); U = {'Kbyte': 1e3, 'Mbyte': 1e6, 'Gbyte': 1e9}; rows = []
names = re.findall(r'^count \| (.*)$', t, re.M)
for l in t.split('\n'):
    m = re.match(r'  (\S.*?) \((\d+), (\d+), (\d+)\)x\((\d+), (\d+), (\d+)\), Context', l)
    if m: d = lambda a: ' x '.join(x for x in a if x != '1') or '1'; rows.append([m[1].split('(')[0], d(m.groups()[1:4]) + ' thread blocks of ' + d(m.groups()[4:7])])
    elif rows and re.match(r'    \w+__\S+ ', l): p = l.split(); rows[-1].append(f'{p[0].rsplit(".", 1)[0]} {float(p[-1].replace(",", "")) * U.get(p[1], 1):.10g}')
ours = [r for r in rows if 'gemm' not in r[0].lower() and 'cublas' not in r[0].lower()]; names = [n for n in names if 'cuBLAS' not in n]
if len(ours) != len(names): print('PROBLEM', len(ours), len(names))
for n, r in zip(names, ours): print(' | '.join([n] + r))
