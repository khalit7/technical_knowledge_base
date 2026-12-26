"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_h8_data.js. With files: prints them with @@OUT name@@ (real output, as text), @@CODE file@@ (one of these scripts) and @@V name@@ (one value) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); D = {n[:-5]: json.load(open(f'{H}/out/{n}')) for n in sorted(os.listdir(H + '/out')) if n.endswith('.json')}
SKIP = ('Server', 'Date', 'Connection', 'alt-svc')                                   # the page says so: headers that the lesson leaves out
def cut(s, skip=SKIP, html_too=False):
    s = s.replace('\r', ''); s = '\n'.join(l for l in s.split('\n') if l.split(':')[0] not in skip).rstrip()
    return s if html_too else re.sub(r'<html>.*', '<html> ... </html>', s, flags=re.S)
def curl(r, skip=SKIP, a='laptop'): return f"{a}$ {r['cmd']}\n{cut(r['out'], skip)}"
def split2(s): i = s.index('HTTP/1.1', 5); return cut(s[:i]), cut(s[i:])
P, B, E, Q, M, X, HD, F, K, T, O, L = (D[k] for k in 'puzzle by_hand ends pieces methods paths headers families keeping two_people one_connection looking'.split())
two = lambda r: ''.join(re.findall(r'^(HTTP/1\.1 .*)$', r, re.M))
heads, body = cut(Q['out'], SKIP + ('Cache-Control',)).split('\n\n', 1); parts = re.findall(r'^([0-9a-f]+)\n(id: .*?|event: done.*?)\n\n\n', body + '\n\n\n', re.M | re.S); assert [p[0] for p in parts] == ['30', '31', '30', '32', '2e', '21'], parts
script, after = re.search(r'^(.*?)\n\nwhat httpx sent:\n(.*)$', L['python'], re.S).groups()
verbose = [l for l in re.sub(r'\n+', '\n', L['curl']).split('\n') if l]; assert verbose[-1].startswith('{"id"')
drop = re.compile(r'\* (IPv6|IPv4|Host|using)|< (Server|Date|Connection|alt-svc)')
OUT = {
    'puzzle answer': cut(P['out']), 'hand answer': cut(B['out']), 'hand whole': cut(B['out'], ()), 'hand typed': B['typed'].replace('\r', ''), 'puzzle typed': P['typed'].replace('\r', '').rstrip(),
    'too short 1': split2(E['30']['out'])[0], 'too short 2': split2(E['30']['out'])[1], 'none 1': split2(E['none']['out'])[0],
    'pieces head': heads, 'piece 1': parts[0][0] + '\n' + parts[0][1], 'piece 5': parts[4][0] + '\n' + parts[4][1], 'piece done': parts[5][0] + '\n' + parts[5][1],
    'post1': curl(M['post1'], SKIP + ('Content-Type', 'Content-Length', 'ETag')), 'query': X['query'].strip(), 'pinned': X['pinned']['cmd'].join(['laptop$ ', '\n']) + X['pinned']['out'].strip(),
    'wrong': HD['wrong'].strip(), 'refused': curl(HD['refused'], SKIP + ('Content-Length',)), 'nohost': cut(HD['nohost']['out']),
    '301': curl(F['c301'], SKIP + ('Content-Length', 'Content-Type')), '404': curl(F['c404'], SKIP + ('Content-Length',)), '401': curl(F['c401'], SKIP + ('Content-Length',)), '429': curl(F['c429'], SKIP + ('Content-Length',)), '502': curl(F['c502'], ('Date', 'Connection', 'alt-svc', 'Content-Length')),
    '100': curl(F['c100'], SKIP + ('Content-Length',)), 'python': F['python'].strip(), 'first': curl(K['first']), 'again': curl(K['again'], SKIP), 'keep': K['script'].rstrip(),
    'lost 412': curl(T['with_'][2], SKIP + ('Content-Length', 'Content-Type')), 'change': T['script'].strip(), 'demanded': curl(T['demanded'], SKIP + ('Content-Length', 'Content-Type')), 'read': curl(T['with_'][0], SKIP + ('Content-Length', 'Content-Type')),
    'verbose': "laptop$ curl -v http://chat.test/v1/messages --json '{\"question\":\"What colour is the sky?\"}'\n" + '\n'.join(l for l in verbose if not drop.match(l)), 'ask': script.strip(), 'sent': after.strip(),
}
CODE = {n: open(f'{H}/{n}.py').read().strip() for n in ('ask', 'status', 'wrong_type', 'query', 'keep', 'change')}
rows = lambda r: [[x['t'], x['frm'], x['data'], x['bytes']] for x in r]
at = lambda r, frm, n=0: [x['t'] for x in r if x['frm'] == frm and x['data']][n]
V = {'combos': str(len(D['box']['index'])), 'etag': T['etag'], 'typed bytes': str(len(P['typed'])), 'full': f"{K['down'][0]:,}", 'small': f"{K['down'][1]:,}"}
assert (len(P['typed']), len(B['typed'])) == (43, 137) and K['down'] == [100227, 187] and T['etag'] == '"eebe029e"'
if len(sys.argv) > 1:
    esc = lambda s: html.escape(s, quote=False)
    for f in sys.argv[1:]:
        t = open(f).read(); t = re.sub(r'@@OUT ([^@]+)@@', lambda m: esc(OUT[m[1]]), t); t = re.sub(r'@@CODE ([^@]+)@@', lambda m: esc(CODE[m[1]]), t); sys.stdout.write(re.sub(r'@@V ([^@]+)@@', lambda m: V[m[1]], t))
else:
    b = D['box']; data = dict(puzzle=rows(P['rows']), three=rows(O['three']['rows']), queue=rows(O['queue']['rows']), down=K['down'], spec=b['spec'], answers=b['answers'], index=b['index'])
    open(H + '/../parts/40_js_h8_data.js', 'w').write('// written by src/lesson8/fill.py from the recorded runs; do not edit by hand\nwindow.H8D=' + json.dumps(data, separators=(',', ':')).replace('</', '<\\/') + ';\n')
if __name__ == '__main__' and os.environ.get('SHOW'): [print('==', k + '\n' + v) for k, v in OUT.items()]
