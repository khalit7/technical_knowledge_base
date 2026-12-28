"""The work of the card in guard.py, from Nsight Systems' file: totals, and a stretch of three turns of the loop."""
import sqlite3, sys
d = sqlite3.connect(sys.argv[1]); q = lambda s: d.execute(s).fetchall()
k = [(a, b, n) for a, b, n in q('select k.start, k.end, s.value from CUPTI_ACTIVITY_KIND_KERNEL k join StringIds s on k.shortName = s.id')]
c = [(a, b, f'copy {n}') for a, b, n in q('select start, end, bytes from CUPTI_ACTIVITY_KIND_MEMCPY') if n == 1]
f = [(a, b, f'fill {n}') for a, b, n in q('select start, end, bytes from CUPTI_ACTIVITY_KIND_MEMSET')]
j = sorted(k + c + f); j = j[len(j) - 5000:]                 # the last of the three loops: 1,000 turns x 5 jobs
span = j[-1][1] - j[0][0]; print('jobs', len(j), 'span us', round(span / 1000))
for name in dict.fromkeys(x[2] for x in j): v = [b - a for a, b, n in j if n == name]; print('total |', name, '|', len(v), '| us', round(sum(v) / 1000), )
for x in j[2000:2015]: print('span |', x[2], '|', round((x[0] - j[2000][0]) / 1000, 2), '|', round((x[1] - j[2000][0]) / 1000, 2))
