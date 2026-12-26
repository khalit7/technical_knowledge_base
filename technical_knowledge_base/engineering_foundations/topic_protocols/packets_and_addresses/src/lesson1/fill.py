"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_pk_data.js. With files: prints them with @@OUT name@@ (real output, as text) and @@V name@@ (one value) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); D = {n[:-5]: json.load(open(f'{H}/out/{n}')) for n in sorted(os.listdir(H + '/out')) if n.endswith('.json')}
clean = lambda s: re.sub(r'\n\s+cache\s*$', '', s.rstrip()).replace(' uid 0', '').rstrip()
def cut(s): return '\n'.join(re.sub(r', time \d+ms$', '', l) for l in clean(s).split('\n') if l.strip() and not re.match(r'PING |--- |rtt |traceroute to ', l))      # what the text does not explain; the page says that outputs are cut
def cmd(c, s, a='laptop'): return f'{a}$ {c}\n{clean(s)}'
def arp():
    who = {}; out = []
    for l in D['next_step']['arp'].strip().split('\n'):
        for m in re.findall(r'(?:[0-9a-f]{2}:){5}[0-9a-f]{2}', l): who.setdefault(m, m)
        out.append(re.sub(r', length \d+$', '', re.sub(r', ethertype .*?, length \d+: ', ': ', re.sub(r', id \d+, seq \d+', '', re.sub(r'^\S+ ', '', l)))))
    return '\n'.join(out)
S, N, R, C, T = D['seeing'], D['next_step'], D['routine'], D['circle'], D['translation']
inside, phone = [re.search(rf'src={a} .*? id=\d+ .*?id=(\d+)', T['table'])[1] for a in ('192.168.1.20', '192.168.1.21')]
assert inside == '7'
OUT = {
    'address': cmd('ip -br address show eth0', re.sub(r'@if\d+', '     ', D['puzzle']['address laptop'])),
    'table laptop': cmd('ip route', N['table laptop']), 'get near': cmd('ip route get 192.168.1.21', N['laptop to 192.168.1.21']), 'get far': cmd('ip route get 203.0.113.10', N['laptop to 203.0.113.10']),
    'table router': cmd('ip route', N['table router'], 'router'), 'arp': arp(),
    'ping': cmd('ping -c 5 203.0.113.10', cut(S['ping'])), 'trace': cmd('traceroute -n -q 1 203.0.113.10', cut(S['trace'])),
    'silent router': S['silent router'].split('\n', 1)[1], 'silent server': S['silent server'].split('\n', 1)[1],
    'circle ping': cmd('ping -c 1 -W 6 203.0.113.10', cut(C['ping']).split('\n')[0]), 'circle trace': cmd('traceroute -n -q 1 -m 8 203.0.113.10', cut(C['trace'])),
    'lossy': cmd('ping -c 10 -i .02 -W 1 203.0.113.10', cut(D['no_promise']['ping'])), 'no line': cmd('ip route get 192.168.1.20', T['middle to the laptop'].replace('RTNETLINK answers: ', 'RTNETLINK answers: '), 'middle'),
    'conntrack': T['table'].strip(), 'label': ' '.join(D['label']['bytes'].split()[:20]),
    'uninvited': cmd('ping -c 2 -W 1 192.168.1.20', cut(T['uninvited, to the laptop']), 'server'),
}
V = {'phone': phone, 'seen laptop': re.search(r'IP (\S+) >', D['puzzle']['tcpdump'])[1], 'seen ben': re.findall(r'IP (\S+) >', D['puzzle']['tcpdump'])[1]}
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        t = open(f).read(); t = re.sub(r'@@OUT ([^@]+)@@', lambda m: html.escape(OUT[m[1]], quote=False), t); sys.stdout.write(re.sub(r'@@V ([^@]+)@@', lambda m: V[m[1]], t))
else:
    q = D['no_promise']; asks = [r['t'] for r in q['capture'] if r['what'] == 'echo request']; ans = [r['t'] for r in q['capture'] if r['what'] == 'echo reply']; assert len(asks) == 10 and len(ans) == len(q['order'])
    data = dict(presets=json.load(open(H + '/presets.json')), asks=asks, answers=[[n, t] for n, t in zip(q['order'], ans)], phone=phone, pieces=[[p['bytes'], p['data']] for p in D['label']['question of 4000']])
    open(H + '/../parts/40_js_pk_data.js', 'w').write('// written by src/lesson1/fill.py from the recorded runs; do not edit by hand\nwindow.PKD=' + json.dumps(data, separators=(',', ':')) + ';\n')
