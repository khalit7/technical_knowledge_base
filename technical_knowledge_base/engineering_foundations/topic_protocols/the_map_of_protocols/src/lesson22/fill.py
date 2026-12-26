"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_h22_data.js. With files: prints them with @@OUT name@@ (real output, as text), @@CODE file@@ (a program of this folder)
and @L4@ (a link to lesson 4) filled in. Output is shortened only by leaving out whole lines (LEFT, KEEP); the page says so."""
import html, json, os, re, statistics, sys
H = os.path.dirname(os.path.realpath(__file__)); D = {n[:-5]: json.load(open(f'{H}/out/{n}')) for n in sorted(os.listdir(H + '/out')) if n.endswith('.json')}
DAYS = {'mon': 'connection', 'tue': 'permission', 'wed': 'name', 'thu': 'key', 'fri': 'request'}
IDS = re.findall(r"'([0-9a-f]{32})'", open(H + '/../parts/31_js_h22_lessons.js').read()); assert len(IDS) == 23
KEEP = re.compile(r"\* (Host|  Trying|connect to|Failed|Connection timed|SSL connection|SSL certificate|Connected to|    )|> (POST|GET)|< |curl: \(")
NO = ('< date', '< server', '< content-length', '< content-type', '< alt-svc', '< \r', '< ', '* Host')


def short(cmd):
    """the command as a reader types it: the same options, our folder names left out"""
    c = cmd.replace('/tmp/token.txt', 'token.txt').replace('cd /tmp && /opt/venv/bin/python /mine/ask.py', 'python ask.py').replace(' 2>&1', '').replace('timeout 5 openssl', 'openssl')
    c = re.sub(r'cd /tmp && ', '', c).replace('/opt/venv/bin/python', 'python').replace('/mine/', '')
    return c.replace(' https://chat.test/v1/messages', ' \\\n    https://chat.test/v1/messages').replace(' -H "Auth', ' \\\n    -H "Auth').replace(' --json', ' \\\n    --json')


def whole(case):
    r = D[case]['whole']; e = [l for l in r['err'].splitlines() if KEEP.match(l) and not (l.strip() == '<' or any(l.startswith(x) for x in NO[:5] + NO[7:]))]
    e = [re.sub(r' / TLS_AES.*', '', l).rstrip() for l in e]; last = [l for l in e if l.startswith('curl:')]; e = [l for l in e if not l.startswith('curl:')]
    body = r['out'].rstrip('\n').replace('}took', '}\ntook'); return '\n'.join(e + [body] + last)


def shell(r, drop=()):
    o = (r['out'].rstrip('\n') + '\n' + r['err'].rstrip('\n')).strip('\n'); return '\n'.join(l for l in o.replace('\r', '').splitlines() if not any(l.lower().startswith(x) for x in drop))


def chain(case):
    r = D[case]['key']; o = r['out'].splitlines(); keep = [l for l in o if re.match(r'\s*(\d s:|i:CN)', l) or l.startswith('Verify return code')]
    return '\n'.join(keep) if keep else (r['out'].strip().replace('\n', '\n') or f'(nothing; stopped by hand after {r["s"]:.0f} s)')


HD = ('server', 'date', 'content-length', 'content-type', 'alt-svc')
def look(case, k):
    """what one check printed, for the live box and for the text: [command, output]"""
    r = D[case][k]
    if k == 'whole': return [short(r['cmd']), whole(case)]
    if k == 'key':
        o = chain(case); return [short(r['cmd']), '\n'.join(l for l in o.splitlines() if 'error:8' in l or 'errno' in l) if case == 'name' else o]
    o = shell(r, HD + ('more details', 'curl failed', 'establish', 'how to fix'))
    if k == 'ping': o = '\n'.join(l for l in o.splitlines() if 'icmp_seq' in l)
    return [short(r['cmd']), re.sub(r'\n\n+', '\n\n', o).strip()]


say = lambda c, k: 'laptop$ ' + '\n'.join(look(c, k)); both = lambda c, *k: '\n'.join(say(c, x) for x in k)
first = lambda c, i=0: 'laptop$ ' + short(D[c]['program']['cmd']) + '\n' + D[c]['program']['out'].strip()
only = lambda c: whole(c)
both1 = lambda c, *k: '\n'.join('laptop$ ' + short(D[c][x]['cmd']) + ('\n' + (D[c][x]['out'] + D[c][x]['err']).strip() if (D[c][x]['out'] + D[c][x]['err']).strip() else '') for x in k)


def stream():
    r = D['request']['after']; o = r['out'].rstrip().split('\n'); return 'laptop$ ' + short(r['cmd']) + '\n' + '\n'.join(o[:3] + ['...'] + o[-8:])


T = [[dict(re.findall(r'(name|connection|key|first byte) ([\d.]+)', l)) for l in x['out'].splitlines()] for x in D['times']['two']]; S = [dict(re.findall(r'(name|connection|key|first byte) ([\d.]+)', x['out'])) for x in D['times']['slow']]
med = lambda rows, k: round(1000 * statistics.median(float(r[k]) for r in rows)); P = ('name', 'connection', 'key', 'first byte')
TIMES = dict(new=[med([t[0] for t in T], k) for k in P], open=[med([t[1] for t in T], k) for k in P], slow=[med(S, k) for k in P])
assert '"done"' in json.dumps(D['request']['after']['out']) or 'event: done' in D['request']['after']['out']
OUT = {'sky': first('connection'), 'whole healthy': say('healthy', 'whole'), **{'whole ' + d: only(c) for d, c in DAYS.items()}, **{k + ' ' + d: say(c, k) for d, c in DAYS.items() for k in ('name', 'source', 'ttl', 'connection', 'ping', 'key', 'request', 'permission')},
       'key healthy': say('healthy', 'key'), 'listens': 'front$ ' + D['connection']['listens']['cmd'] + '\n' + '\n'.join(l.rstrip() for l in D['connection']['listens']['out'].splitlines()), 'token': both1('permission', 'token', 'now'), 'ports': both1('final', 'this site', 'other site'), 'list': both1('key', 'on the list'), 'verify': both1('final', 'service.pem', 'verify').replace('</dev/null 2>/dev/null | ', '</dev/null 2>/dev/null \\\n    | '),
       'loud': '\n'.join(D[c]['loud']['out'].strip().splitlines()[0][:74] + (' ...' if len(D[c]['loud']['out'].strip()) > 74 else '') if c == 'request' else D[c]['loud']['out'].strip() for c in DAYS.values()),
       'stream': stream(), 'saturday': 'laptop$ ' + short(D['times']['slow'][1]['cmd']).replace(' -w ', ' \\\n    -w ') + '\n' + D['times']['slow'][1]['out'].strip(),
       'log': D['request']['proxy log'].strip().split(' ', 1)[1].split(', client')[0], 'new place': 'laptop$ ' + short(D['name']['new place']['cmd']) + '\n' + D['name']['new place']['out'].strip(), 'after wed': first('name').split('\n')[0] + '\n' + D['name']['after']['out'].strip(),
       'end fri': D['request']['after']['out'].rstrip().splitlines()[-1]}
def code(m):
    c = open(f'{H}/{m[1]}').read().rstrip(); return html.escape(c[re.search('^' + m[2], c, re.M).start():] if m[2] else c, quote=False)


if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        t = open(f).read(); t = re.sub(r'@@OUT ([^@]+)@@', lambda m: html.escape(OUT[m[1]], quote=False), t); t = re.sub(r'@@CODE ([^@ ]+)(?: from (\w+))?@@', code, t)
        t = re.sub(r'@L(\d+)@', lambda m: '{{lesson %s|n:%s}}' % (m[1], IDS[int(m[1])]), t); sys.stdout.write(re.sub(r'@N(\d+)@', lambda m: '{{%s|n:%s}}' % (m[1], IDS[int(m[1])]), t))
else:
    data = dict(days={d: dict(station=c, after=D[c]['program']['s'], looks={k: look(c, k) for k in ('whole', 'name', 'source', 'connection', 'ping', 'key', 'request', 'permission')}) for d, c in DAYS.items()}, times=TIMES)
    t = json.dumps(data, separators=(',', ':'), ensure_ascii=False).replace('</', '<\\/'); assert not re.search(r'eyJ[\w-]{20,}', t)
    open(H + '/../parts/40_js_h22_data.js', 'w').write('// written by src/lesson22/fill.py from the recorded runs; do not edit by hand\nwindow.H22D=' + t + ';\n')
    if '-v' in os.environ.get('SHOW', ''): print('\n\n'.join(f'## {k}\n{v}' for k, v in OUT.items())); print(TIMES)
