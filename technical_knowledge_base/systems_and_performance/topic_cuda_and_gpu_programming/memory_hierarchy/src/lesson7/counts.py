"""The profiler's text on standard input: the program's own line for each case (or 'setting ...'), then the counters of its launch. Prints: case | launch shape | counter value | ... in plain units. argv[1] = how many launches belong to one case (default 1); only the last is printed."""
import re, sys
t = sys.stdin.read(); per = int(sys.argv[1]) if len(sys.argv) > 1 else 1; U = {'Kbyte': 1e3, 'Mbyte': 1e6, 'Gbyte': 1e9, 'byte': 1}
names = [m[1] or m[2] for m in re.finditer(r'^(?:[a-z]+ \| ([^|\n]+) \| [^|\n]+ \| 0\.00|(setting .*))$', t, re.M)]; rows = []
for l in t.split('\n'):
    m = re.match(r'  (\S.*?) \((\d+), (\d+), (\d+)\)x\((\d+), (\d+), (\d+)\), Context', l)
    if m: d = lambda a: ' x '.join(x for x in a if x != '1') or '1'; rows.append([d(m.groups()[1:4]) + ' thread blocks of ' + d(m.groups()[4:7])])
    elif rows and re.match(r'    \w+__\S+ ', l): p = l.split(); rows[-1].append(f'{p[0].rsplit(".", 1)[0]} {float(p[-1].replace(",", "")) * U.get(p[1], 1):.10g}')
if len(rows) != per * len(names): print(f'PROBLEM: launches {len(rows)}, cases {len(names)}'); names = names or ['?'] * len(rows)
for n, r in zip(names, rows[per - 1::per]): print(' | '.join([n] + r))
