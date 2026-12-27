"""The profiler's text on standard input: the program's own line of each case, then the counters of its launch. Prints: case | launch | instructions | lanes' instructions | lanes per instruction"""
import re, sys
t = sys.stdin.read(); names = re.findall(r'^([^=\n|]+) \| 0\.0 \| (\d+)$', t, re.M)
rows = re.findall(r'^  (\S.*?) \((\d+), 1, 1\)x\((\d+), 1, 1\), Context[\s\S]*?thread_inst_executed\.sum\s+(?:inst)?\s*([\d,]+)', t, re.M)
inst = re.findall(r'smsp__inst_executed\.sum\s+inst\s+([\d,]+)', t); ratio = re.findall(r'per_inst_executed\.ratio\s+([\d.]+)', t)
assert len(names) and len(inst) == len(ratio), (len(names), len(rows), len(inst), len(ratio))
for k, (n, _) in enumerate(names):      # a case of two launches: add the two, and take the lanes' instructions over the warps' for the ratio
    if n.startswith('two launches'): a, b = int(inst[k].replace(',', '')), int(inst[k + 1].replace(',', '')); c, d = (int(rows[j][3].replace(',', '')) for j in (k, k + 1)); rows[k] = (rows[k][0], str(int(rows[k][1]) + int(rows[k + 1][1])), rows[k][2], str(c + d)); inst[k], ratio[k] = str(a + b), f'{(c + d) / (a + b):.4g}'; del rows[k + 1], inst[k + 1], ratio[k + 1]
if len(rows) != len(names): print(f'launches {len(rows)}, cases {len(names)}')
for (n, wrong), r, i, q in zip(names, rows, inst, ratio): assert wrong == '0'; print(' | '.join([n, f'{r[1]} thread blocks of {r[2]}', i.replace(',', ''), r[3].replace(',', ''), q]))
