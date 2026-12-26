"""Every number and claim that the text of lesson 21 states by hand, from the runs in out/ or by calculation (fill.py asserts the rest while building).  python3 lesson21/check_numbers.py"""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); D = {n[:-5]: json.load(open(f'{H}/out/{n}')) for n in os.listdir(H + '/out')}; bad = 0
page = open(H + '/../../index.html', encoding='utf8').read(); a = page.index('id="t-read"'); t = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', re.sub(r'<svg.*?</svg>', '', page[a:page.index('id="t-adv"', a)], flags=re.S))))
def ok(name, c):
    global bad
    if not c: bad += 1; print('WRONG', name)
def says(*S):
    for s in S: ok('text: ' + s, s in t)
C, G, T, F, U, K, B, Q, M, A = (D[k] for k in ('channel', 'config', 'tunnel', 'small', 'thousand', 'cut', 'breaks', 'quiet', 'morning', 'again')); med = lambda L: sorted(L)[len(L) // 2]
ok('five runs', all(len(C[k]) == 5 for k in ('new jump', 'new cluster', 'channel jump', 'channel cluster'))); ok('two trips', all(160 <= v <= 170 for k in ('channel jump', 'channel cluster') for v in C[k])); says('Two trips are 160 ms')
ok('ten', len(G['ten']) == 10); ok('persist', G['without persist']['first_ends'] > 6); says('Ours needed 2 seconds, another one 5')
cap = T['captures'][0]; get = next(r for r in cap if r['what'].startswith('GET')); ans = next(r for r in cap if '200 OK' in r['what']); ok('connected at once', get['t'] < .1); ok('second trip', 158 < ans['t'] < 170); says('After less than 0.1 ms it is connected', 'The second trip: 160 ms')
ok('scp sum', 100 * 4 * 80 == 32000 and 1.5 < med(F['100']['scp']) / 1000 - 32 < 2.6); says('32,000 ms = 32 s', 'The login takes 1.6 s, and starting the copy a few trips more', '100,000 × 4 × 0.08 s = 32,000 s, almost nine hours'); ok('nine hours', 8.8 < 32000 / 3600 < 9)
asked = [l for l in F['requests'] if re.match(r'open "|write|debug1: request \d+: (write|fsetstat)|close "', l) and 'f0000' in l or 'fsetstat handle' in l]; ok('four requests', len([l for l in F['requests'] if l == 'sent status Success']) == 3 * 3 + 2)
big = [b for b in D['onefile']['bursts'] if b['from'] == 'laptop' and b['bytes'] > 10000]; ok('one file: 1.6 + .3 + .24 + .5', len(big) == 6 and .45 < (big[-1]['at'] - big[0]['at'] + 80) / 1000 < .55 and abs(D['onefile']['ms'] / 1000 - 1.6 - .3 - .24 - .5) < .08); says('three trips to open the file, set its size and close it (0.24 s), and six trips for the bytes (about 0.5 s)'); ok('login 1.6', 1.55 < med(F['login']) / 1000 < 1.65); says('each time includes a login, 1.6 s'); ok('1000', 320 < U['scp'] / 1000 < 326)
ok('rsync again', A['first'] == 400000 and A['second'] == 0); ok('stopped at 2.8', 2700 < K['stopped scp']['ms'] < 3000)
ok('tmux', B['tmux']['seconds'] == 3 and B['line cut']['seconds'] == 10); ok('quiet', Q['quiet']['ms'] > 25000); ok('box', len(D['box']) == 32); says('All 32 combinations')
ok('first pays', M['commands'][0]['ms'] > 1550 and all(c['ms'] < 200 for c in M['commands'][2:]) and M['commands'][1]['ms'] < 800)
print('wrong', bad); sys.exit(bad > 0)
