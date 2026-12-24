"""Round 3 of the review, from saved lists only: of the questions that lack a needed table among the first five, how many are complete when the tables are added that a found table names in its FOREIGN KEY lines, and those that name a found one (one step, no model)?"""
from common import *
K = json.load(open(OUT + '/tables_rank.json')); P = [tuple(p) for p in K['pool']]; at = {(d, t.lower()): i for i, (d, t) in enumerate(P)}; names = {i: set() for i in range(len(P))}
for d in {d for d, _ in P}:
    for t, x in tables(d).items(): names[at[d, t.lower()]] |= {at[d, f[1].lower()] for f in x['fk']}
named_by = {i: {j for j in names if i in names[j]} for i in names}; r = dict(lacking=0, with_named=0, with_named_and_naming=0); more = []
for v in K['rank'].values():
    five = set(v['bge'][:5]); need = set(v['need'])
    if need <= five: continue
    a = five.union(*(names[i] for i in five)); b = a.union(*(named_by[i] for i in five)); more.append(len(b)); r['lacking'] += 1; r['with_named'] += need <= a; r['with_named_and_naming'] += need <= b
r['tables_shown_then_mean'] = round(sum(more) / len(more), 1); json.dump(r, open(OUT + '/named_tables.json', 'w'), indent=1); print(r)
