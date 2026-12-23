"""Independent checks of every number and claim the page quotes, from the raw measurement files in inputs/ and the root's
data. Plain python3, no dependencies. Writes recompute_out.json, which src/check_page.mjs compares with the page's
JavaScript (the hero's counts).
Run: python3 recompute.py   (exit code 1 if any claim fails)"""
import os, sys, json, re
HERE = os.path.dirname(os.path.abspath(__file__)); INP = os.path.join(HERE, 'inputs')
J = lambda n: json.load(open(os.path.join(INP, n)))
D = json.load(open(os.path.join(HERE, '..', '..', 'src', 'sql', 'data.json')))
E = J('examples.json')['runs']; N1 = J('n1.json'); N1b = J('n1_repeat.json')
ok = []
def check(name, cond): ok.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name)
rows = lambda k, eng='pg': [r for r in E[k][eng] if 'cols' in r]
errs = lambda k, eng='pg': [r['error'] for r in E[k][eng] if 'error' in r]
val = lambda k, i, eng='pg': rows(k, eng)[i]['rows'][0][0]

# ---- examples: the facts the Reading tab states ----
check('q_alias: Postgres refuses the alias in WHERE, SQLite accepts it', errs('q_alias') and not errs('q_alias', 'sqlite_py'))
check('j_left_trap: filter in WHERE keeps fewer users than in ON (which keeps all 50)', val('j_left_trap', 0) < val('j_left_trap', 1) == 50)
check('j_semi: the JOIN returns more rows than EXISTS', val('j_semi', 0) > val('j_semi', 1))
check('j_anti: the three anti joins agree on 6 users', [val('j_anti', i) for i in range(3)] == [6, 6, 6])
team = [u for u in D['users'] if u[3] == 'team']
check('two of the five team-plan users have no country', len(team) == 5 and sum(u[4] is None for u in team) == 2)
check('j_notin_null: NOT IN returns 0, NOT EXISTS more (both engines)', val('j_notin_null', 0) == 0 < val('j_notin_null', 1) and val('j_notin_null', 0, 'sqlite_py') == 0)
fw, fr = rows('j_fanout')[0]['rows'], rows('j_fanout')[1]['rows']
check('j_fanout: the single join overcounts chats', any(a[1] > b[1] for a, b in zip(fw, fr)) and [a[2] for a in fw] == [b[2] for b in fr])

# ---- N+1 ----
for R_ in (N1, N1b):
    for r in R_['runs']:
        w = r['ways']
        check(f"n1 {r['path']} N={r['n']}: queries 1+N, 2, 1, 1 and lazy slowest", w['lazy']['queries'] == r['n'] + 1 and w['selectinload']['queries'] == 2 and w['joinedload']['queries'] == 1 and w['one_sql']['queries'] == 1 and w['lazy']['median_ms'] == max(v['median_ms'] for v in w.values()))

# ---- the 3D scenes of 2026-11-06 (Fig. 1 to 3): the numbers they draw and their step lists quote, from the root's data ----
PLANS = {u[0]: u[3] for u in D['users']}
mini = [c for c in D['chats'] if c[3] == 'mini']
hero = {'pairs': len(D['users']) * len(D['chats']), 'on': sum(1 for c in D['chats'] if c[1] in PLANS), 'kept': len(mini),
        'groups': [[p, sum(1 for c in mini if PLANS[c[1]] == p)] for p in ('free', 'pro', 'team')]}
check('Fig. 1: 10,000 pairs, 200 true, 90 mini, free 47 pro 37 team 6', hero == {'pairs': 10000, 'on': 200, 'kept': 90, 'groups': [['free', 47], ['pro', 37], ['team', 6]]})
check('Fig. 1: six users have no chat', len(set(PLANS) - {c[1] for c in D['chats']}) == 6)
c11r = sorted([m for m in D['messages'] if m[1] == 11])
grp = {r: (sum(1 for m in c11r if m[2] == r), sum(m[4] for m in c11r if m[2] == r)) for r in ('user', 'assistant')}
check('Fig. 3: chat 11 groups user 8 rows 477 tokens, assistant 8 rows 3,826', grp == {'user': (8, 477), 'assistant': (8, 3826)})
check('Fig. 3: the user rows\' running total 103, 204, 223 ... 477', [sum(m[4] for m in [x for x in c11r if x[2] == 'user'][:i + 1]) for i in range(8)] == [103, 204, 223, 239, 283, 310, 400, 477])
json.dump({'hero': hero}, open(os.path.join(HERE, 'recompute_out.json'), 'w'), indent=1)
bad = [n for n, c in ok if not c]
print(f'{len(ok) - len(bad)} of {len(ok)} checks pass'); sys.exit(1 if bad else 0)
