"""Reads the profiler's text on standard input and prints one line per launch: kernel, launch shape, then every counter with its unit.
A repeated launch with nearly the same counts (within a twentieth) and PyTorch's small helper kernels are left out."""
import re, sys
name, rows = None, []
for l in sys.stdin:
    m = re.match(r'  (\S.*?) \((\d+), (\d+), (\d+)\)x\((\d+), (\d+), (\d+)\), Context', l)
    if m:
        dim = lambda a: ' x '.join(x for x in a if x != '1') or '1'
        rows.append([re.sub(r'\(.*', '', m[1]).replace('void ', ''), f'{dim(m.groups()[1:4])} thread blocks of {dim(m.groups()[4:7])}', []])
    elif rows and re.match(r'    \w+__\S+ ', l):
        rows[-1][2].append(re.sub(r'\s+', ' ', l.strip()).replace('(!) n/a', 'not available'))
    elif re.search(r'==ERROR==|used by somebody', l): print(l.strip())
UNIT = {'Kbyte': 1e3, 'Mbyte': 1e6, 'Gbyte': 1e9}
def value(c): p = c.split(); return float(p[-1].replace(',', '')) * UNIT.get(p[1], 1) if re.match(r'[\d.,]+$', p[-1]) else 0
near = lambda a, b: len(a) == len(b) and all(abs(x - y) <= .05 * max(x, y) + 1000 * (x < 1e5 and x > 40) for x, y in zip(a, b))
seen = {}
for name, launch, counters in rows:
    if name.startswith(('at::', '<unnamed>')): continue
    v, old = [value(c) for c in counters], seen.setdefault((name, launch), [])
    if any(near(v, o) for o in old): continue
    old.append(v); print(f'count | {name} | {launch} | ' + ' | '.join(counters))
