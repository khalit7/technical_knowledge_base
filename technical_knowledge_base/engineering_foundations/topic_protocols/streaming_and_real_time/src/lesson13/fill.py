"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_st_data.js. With files: prints them with @@OUT name@@ (real output, as text), @@CODE file@@ (a program of this folder) and @@V name@@ (one value or table) filled in."""
import html, json, os, re, statistics, sys
H = os.path.dirname(os.path.realpath(__file__)); D = {n[:-5]: json.load(open(f'{H}/out/{n}')) for n in sorted(os.listdir(H + '/out')) if n.endswith('.json')}
P, B, S, E, L, Q, R, T, X, A, N, K, F = (D[k] for k in 'puzzle bytes split ends hold quiet resume stop box patience newer closing legal'.split())
def cmd(o, c='laptop', out=None): return f"{c}$ {o['cmd']}\n{(o['out'] if out is None else out).rstrip()}"
words = lambda o: [int(l.split()[0]) for l in o['out'].split('\n') if '"text"' in l]
near = lambda a, b, d=2: all(abs(x - y) <= d for x, y in zip(a, b)) and len(a) == len(b)
# ---- what the text says is what the runs say
W = [440, 490, 540, 590, 640]
assert all(near(words(o), W) for o in P['before'] + L['cure off'] + L['header passed on']) and all(near(words(o), [640] * 5) for o in P['after'] + [L['header from the app']])
run = B['runs'][0]; assert near([r[0] for r in run], [80, 280, 330, 380, 430, 480, 480, 480]) and [r[1] for r in run] == [218, 54, 55, 54, 56, 52, 39, 5]
assert all(o['code'] == 1 and len(o['out'].split('Traceback')[0].split()) == 75 for o in S['new']['ask_wrong.py']) and all(o['code'] == 0 for k in ('front', 'new') for o in S[k]['ask_right.py'])
assert all(o['out'].strip() == S['story'].strip() for k in ('front', 'new') for o in S[k]['ask_right.py']) and len(S['story'].split()) == 113
assert [sorted({o['code'] for o in E[k]}) for k in ('model', 'app', 'app, new')] == [[0], [18], [0]] and all(o['out'].endswith('status 200') for o in E['model'] + E['app, new'])
assert R['asked the model'] == 1 and R['model after both'] == 1 and N['app dies']['code'] == 18 and near(words(N['words'][0]), [440, 520, 600, 600, 640])
assert all(near([r[0] / 1000 for r in Q['signs'][1:7]], [15.1, 30.1, 45.1, 60.1, 75.1, 90.1], .1) for _ in [0])
assert L['zip']['out'].split('\n')[0] == '[2, 0, 0, 0, 0] and at the end 64'
med = lambda k: round(statistics.median(r['noticed'] for r in T[k])); assert all(r['read'] == 11 and r['pieces_then'] == 14 for k in ('writing, stops', 'writing, works on') for r in T[k]) and abs(med('writing, stops') - 890) < 5
assert F['wrong'] == [] and F['runs'] == 40 and len(F['forms']) == 10
said = lambda o: o['out'].strip(); assert all(said(o).endswith('timed out\n\nfinished: False') for o in A['signs, new'] + [A['silent']]) and all(said(o) == 'The sky is blue.\nfinished: True' for o in A['signs, new, cured'] + [A['signs']]) and len(A['signs, new']) == len(A['signs, new, cured']) == 3
# the 90 s of silence through the colleague's proxy: twice no error, once error 18, and that once his own nginx says that its time ran out; the model writes to the end
Z, G = D['silent_new'], D['clumps']; assert sorted(o['code'] for o in Z['runs']) == [0, 0, 18] and all('status 200 after 60.' in o['out'] for o in Z['runs']) and Z['new says'].count('upstream timed out') == 1 and Z['front says'].count('upstream timed out') == 3 and 'event: done' in Z['kept']['out'] and Q['curl']['code'] == 18
# the long answer through the colleague's proxy: 77 words, then 36; status and headers come with the first
assert all(near(sorted(set(words(o))), [4290, 6040], 3) and words(o).count(min(words(o))) == 77 and len(words(o)) == 113 for o in G['runs']) and near(words(G['front'])[:1], [440]) and G['parts'][0][2] == 77 and G['parts'][0][3].startswith('HTTP/1.1 200')
assert [l.split()[0] for l in D['signs']['run']['out'].split('\n')] == ['15.0', '30.0'] + ['40.0'] * 6 and D['signs']['gzip'] == {'gzip on only': False, 'with the type': True}
# case C: the service closes without a 0, then the front proxy closes towards the new proxy (HTTP/1.0, no lengths), then Ana gets the words as one part and a 0
assert len(K['runs']) == 3 and all('upstream prematurely closed connection' in l for l in K['front says']) and len(K['front says']) == 3 and K['new says'] == ''
for r in K['runs']:
    fin = lambda L: [x['frm'] for x in L if 'FIN' in x['flags']]; txt = lambda L, who: ''.join(x['text'] for x in L if x['frm'] == who)
    assert fin(r['inside']) == ['app', 'front'] and fin(r['outside']) == ['front', 'new'] and '0\r\n\r\n' not in txt(r['inside'], 'app') and 'chunked' in txt(r['inside'], 'app')
    assert ' HTTP/1.0\r\n' in txt(r['outside'], 'new') and 'chunked' not in txt(r['outside'], 'front') and txt(r['outside'], 'front').split('\r\n\r\n')[1].startswith('id: ') and txt(r['ana'], 'new').endswith('\r\n0\r\n\r\n') and '\r\n61\r\nid:' in txt(r['ana'], 'new')
cuts = [r for r in S['new']['parts'][0]]; first = next(r for r in cuts if '/76\n' in r[2] and not r[2].endswith('\n\n\r\n')); after = cuts[cuts.index(first) + 1][2]
assert first[2].endswith('event: piece\ndata: {\r\n') and after.split('\r\n', 1)[1].startswith('"text": " the"}\n\n')
# ---- the texts
lines = S['new']['ask_wrong.py'][0]['out'].split('\n'); part = run[1][2]; assert part == '30\r\nid: msg_2/1\nevent: piece\ndata: {"text": "The"}\n\n\r\n'
conf = re.search(r"CONF = '''(.*?)'''", open(H + '/world13.py').read(), re.S)[1].replace('%s', '')
one = part.split('\r\n', 1)[1][:-2]
OUT = {'before': cmd(P['before'][0]), 'after': cmd(P['after'][0]), 'one part': '30\n' + one.rstrip('\n') + '\n(the empty line)', 'one event': one.rstrip('\n') + '\n(the empty line)',
       'wrong': 'laptop$ python ask_wrong.py\n' + '... ' + lines[0][lines[0].index('On the moon'):].replace('Traceback', '\nTraceback') + '\n  ...\n' + lines[-1], 'new conf': conf, 'quiet': cmd(Q['curl']), 'go on': cmd(R['go on']), 'signs': cmd(D['signs']['run'])}
CODE = {n: open(f'{H}/{n}').read().rstrip() for n in ('ask_wrong.py', 'ask_right.py', 'ask_sure.py', 'sse.py')}; t = open(H + '/signs.py').read(); CODE['signs.py'] = t[t.index('def events'):t.index('# ----')].rstrip()
row = lambda *c: '<tr>' + ''.join(c) + '</tr>'; n = lambda x: f'<td class="n">{x}</td>'; td = lambda x: f'<td>{x}</td>'
WHAT = ['<b>the status and the headers</b>'] + [f'the part with <code>"{w}"</code>' for w in ('The', ' sky', ' is', ' blue', '.')] + ['the part that says <code>done</code>', '<b>the last part: length 0</b>']
rep = lambda o: '<br>'.join(f'<code>{html.escape(l, quote=False)}</code>' for l in o['out'].split('\n') if l)
PL = [('app', 'the front proxy', 'the service'), ('front', "Ana's laptop", 'the front proxy'), ('new', "Ana's laptop", "the colleague's proxy")]; pw = {k: [round(statistics.median(x)) for x in zip(*map(words, L['places'][k]))] for k, _, _ in PL}
assert near(pw['app'], [200, 250, 300, 350, 400]) and near(pw['front'], [360, 410, 460, 510, 560]) and near(pw['new'], [560] * 5)
m = lambda k, i: round(statistics.median(o[i][0] for o in L[k]))
V = {'reads table': '\n'.join(row(n(f'{r[0]:.0f} ms'), n(r[1]), td(w)) for r, w in zip(run, WHAT)), 'box fine': str(X['count']['fine']), 'box missing': str(X['count']['missing']), 'box error': str(X['count']['error']), 'box pairs': f"{X['pairs']:,}",
     'sure table': '\n'.join(row(td(a), td(rep(E[k]))) for a, k in (('A', 'model sure'), ('B', 'app sure'), ('C', 'app, new, sure'), ('nothing broke', 'well sure'))),
     'places table': '\n'.join(f'<tr{" class=on" if k == "new" else ""}>{td(a)}{td(b)}{n(str(pw[k][0]) + " ms")}{n(str(pw[k][4]) + " ms")}{td("one by one" if pw[k][0] < pw[k][4] else "<b>all together</b>")}</tr>' for k, a, b in PL),
     'whole ms': str(m('ask_whole.py', 0)), 'noflush ms': str(m('ask_no_flush.py', 0)), 'right first': str(m('ask_right.py', 0)), 'stop late': f"{med('thinking, stops at the next write'):,}", 'stop looks': '{} to {}'.format(*(f(r['noticed'] for r in T['thinking, looks']) for f in (min, max)))}
if len(sys.argv) > 1:
    esc = lambda s: html.escape(s, quote=False)
    for f in sys.argv[1:]:
        t = open(f).read(); t = re.sub(r'@@OUT ([^@]+)@@', lambda k: esc(OUT[k[1]]), t); t = re.sub(r'@@CODE ([^@]+)@@', lambda k: esc(CODE[k[1]]), t); sys.stdout.write(re.sub(r'@@V ([^@]+)@@', lambda k: V[k[1]], t))
else:
    a = first[2].split('\r\n', 1)[1][:-2]; b = after.split('\r\n', 1)[1]
    data = dict(before=words(P['before'][0]), after=words(P['after'][0]), one=one, box=X['text'], cutA=a[a.rindex('id: '):], cutB=b[:b.index('\n\n') + 2], signs=[round(r[0] / 1000, 1) for r in Q['signs'][1:6]], word=round(Q['signs'][6][0] / 1000, 1))
    open(H + '/../parts/40_js_st_data.js', 'w').write('// written by src/lesson13/fill.py from the recorded runs; do not edit by hand\nwindow.STD=' + json.dumps(data, separators=(',', ':')).replace('</', '<\\/') + ';\n')
