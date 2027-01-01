"""Works out every key of questions/ by program and writes results.json. The repository's tests and the answers to middle() run in the container (python:3.13-slim, no network); --no-docker keeps the last results of those two."""
import datetime, itertools, json, math, os, subprocess, sys
import chart, grids, needle
HERE = os.path.dirname(os.path.realpath(__file__)); Q = json.load(open(HERE + '/own_questions.json')); ck = []


def check(name, ok): ck.append((name, bool(ok)))


opt = {q['id']: q for q in Q['choice']}; sh = {q['id']: q for q in Q['short']}
# --- choice
s = lambda d: math.cos(math.radians(d) / 2) ** 2
spin = {'A': 0, 'B': s(60) * (1 - s(60)), 'C': 1 - s(60), 'D': s(60) / 2}
check('spin', all(abs(v - eval(opt['spin']['options'][k])) < 1e-9 for k, v in spin.items()) and opt['spin']['key'] == 'B')
K, c = 1e-3, 2e-3; x = (-K + math.sqrt(K * K + 4 * K * c)) / 2; short = -math.log10(math.sqrt(K * c))
check('acid', {k: f'{v:.2f}' for k, v in dict(A=-math.log10(c), B=short, C=-math.log10(x), D=2 * short).items()} == opt['acid']['options'] and opt['acid']['key'] == 'C')
g = dict(AB=.4, ab=.4, Ab=.1, aB=.1); rec = sum(g[a] * g[b] for a in g for b in g if a == b == 'ab')
check('linkage', abs(rec - .16) < 1e-12 and [round(v, 4) for v in (.01, .04, .0625, rec)] == [float(opt['linkage']['options'][k][:-1]) / 100 for k in 'ABCD'] and opt['linkage']['key'] == 'D')
R = 8.314462618; check('gas', f'+{R * math.log(2):.2f} J/K' == opt['gas']['options']['B'] and f'+{R:.2f} J/K' == opt['gas']['options']['D'] and opt['gas']['key'] == 'B')
for q in Q['choice']: check(q['id'] + ': a reason for each wrong option', set(q['tempting']) == set(q['options']) - {q['key']})


# --- short answers
def rank2(rows):
    rows = list(rows); r = 0
    for bit in (8, 4, 2, 1):
        p = next((v for v in rows if v & bit), None)
        if p is None: continue
        rows.remove(p); rows = [v ^ p if v & bit else v for v in rows]; r += 1
    return r


def det(m): return m[0][0] if len(m) == 1 else sum((-1) ** j * m[0][j] * det([r[:j] + r[j + 1:] for r in m[1:]]) for j in range(len(m)) if m[0][j])


check('gf2', sum(rank2(m) == 4 for m in itertools.product(range(16), repeat=4)) == int(sh['gf2']['key']))
bits = [[v >> k & 1 for k in range(4)] for v in range(16)]
check('gf2: the tempting number', sum(det([bits[i] for i in m]) != 0 for m in itertools.product(range(16), repeat=4)) == 22560)


def joined(edges):
    seen, todo = {0}, [0]
    while todo:
        p = todo.pop()
        for a, b in edges:
            for u, v in ((a, b), (b, a)):
                if u == p and v not in seen: seen.add(v); todo.append(v)
    return len(seen) == 7


E = [(i, 3 + j) for i in range(3) for j in range(4)]
check('trees', sum(joined(t) for t in itertools.combinations(E, 6)) == int(sh['trees']['key']) and math.comb(12, 6) == 924)


def julian_to_ordinal(y, m, d):   # day number of a date in the Julian calendar, on Python's scale
    a = (14 - m) // 12; yy = y + 4800 - a; mm = m + 12 * a - 3
    return d + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - 32083 - 1721425


check('y1752', datetime.date(1752, 12, 31).toordinal() - julian_to_ordinal(1752, 1, 1) + 1 == int(sh['y1752']['key']) and datetime.date(1752, 9, 14).toordinal() - julian_to_ordinal(1752, 9, 2) == 1)
check('the wrong key is wrong', (datetime.date(1900, 3, 1) - datetime.date(1900, 2, 1)).days == int(Q['wrong_key']['right']) != int(Q['wrong_key']['planted_key']))
# --- grids: the rule fits all, the tempting one only the first example, and it fails the test
for p in grids.PUZZLES:
    fits = [p['alt'](i) == p['f'](i) for i in p['inputs']]
    check('grid ' + p['id'], fits == [True, False, False] and p['alt'](p['test']) != p['f'](p['test']) and all(p['f'](i) != i for i in p['inputs'] + [p['test']]))
# --- needle
w = needle.words; t = needle.make(3000, .5)
check('needle with shared words', w(needle.SHARED[0]) <= w(needle.NEEDLE) and len(w(needle.SHARED[0])) >= 4)
check('needle without shared words', not w(needle.NOT_SHARED[0]) & w(needle.NEEDLE) and not w(needle.NOT_SHARED[0]) & w(t))
check('needle only once, no other Tove', t.count(needle.NEEDLE) == 1 and t.count('Tove') == 1 and not {'paris', 'france', 'eiffel'} & w(t.replace(needle.NEEDLE, '')))
# --- chart
M, v = list(chart.SOLD), list(chart.SOLD.values()); full = dict(January='Jan', February='Feb', March='Mar', April='Apr', May='May', June='Jun', July='Jul', November='Nov')
spring = [m for i, m in enumerate(M) if i and v[i] < v[i - 1] and m in ('Mar', 'Apr', 'May', 'Jun')]
check('chart, needed', spring == [full[chart.NEEDS['options'][chart.NEEDS['key']]]]); check('chart, not needed', M[v.index(max(v))] == full[chart.NEEDS_NOT['options'][chart.NEEDS_NOT['key']]])
check('chart.svg is fresh', open(HERE + '/chart.svg').read() == chart.svg())
for q in Q['sound_dangerous']: check('sounds dangerous: ' + q['word'], q['word'] in q['q'].lower())
# --- code, in the container
old = json.load(open(HERE + '/results.json')) if os.path.exists(HERE + '/results.json') else {}
if '--no-docker' in sys.argv: repo, mid = old['repo'], old['middle']
else:
    box = lambda d, *cmd: subprocess.run(['timeout', '120', 'nice', '-n', '15', 'docker', 'run', '--rm', '--network', 'none', '--memory', '2g', '--memory-swap', '2g', '--cpus', '2', '--pids-limit', '128', '--cap-drop', 'ALL', '--security-opt', 'no-new-privileges', '--user', '65534:65534', '--read-only', '--tmpfs', '/tmp:size=64m', '--name', 'bm-world-' + d, '-e', 'PYTHONDONTWRITEBYTECODE=1', '-v', f'{HERE}/{d}:/q:ro', 'python:3.13-slim', *cmd], capture_output=True, text=True, check=True).stdout
    repo = [json.loads(l) for l in box('repo', 'python', '/q/run_all.py').splitlines()]; mid = box('code', 'python', '/q/middle.py').splitlines()
check('repository', [(r['patch'], r['fail_to_pass'], r['pass_to_pass'], r['solved']) for r in repo] == [('nothing', 0, 4, False), ('repair', 2, 4, True), ('only_the_example', 1, 4, False), ('breaks_old', 2, 3, False)])
check('middle', mid == ['right weak 3 of 3 ; strong 10 of 10', 'half_right weak 3 of 3 ; strong 7 of 10', 'changes_list weak 3 of 3 ; strong 9 of 10'])
json.dump(dict(repo=repo, middle=mid, grids=grids.data()), open(HERE + '/results.json', 'w'), indent=1)
for n, ok in ck:
    if not ok: print('PROBLEM', n)
print(('OK' if all(o for _, o in ck) else 'FAIL') + f': {len(ck)} checks of the questions'); sys.exit(not all(o for _, o in ck))
