"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_h17_data.js. With files: prints them with @@OUT name@@ (real output, as text) and @@CODE file@@ (one of these scripts) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); D = {n[:-5]: json.load(open(f'{H}/out/{n}')) for n in sorted(os.listdir(H + '/out')) if n.endswith('.json')}
O, M, S = D['opening'], D['messages'], D['stray']; J = lambda x: json.dumps(x, ensure_ascii=False); L = lambda k: [x['line'] for x in M[k]['lines']]
def run(r, tail=None): return f"laptop$ {r['cmd']}\n{r['out'].rstrip()}"
def back(name): return D['box'][name]['back'][0][1]
def listed():
    """the tools/list answer, the same content with line breaks; the fields that the lesson leaves out are three dots"""
    t = json.loads(L('modern')[3])['result']['tools'][0]; assert set(t) == {'name', 'description', 'inputSchema', 'outputSchema'}
    return '{"jsonrpc": "2.0", "id": 2, "result": {"tools": [\n' + ',\n'.join(f'  {J(k)}: {J(t[k])}' for k in ('name', 'description', 'inputSchema', 'outputSchema')).replace('  "name"', ' {"name"', 1) + '}], ...}}'
def result(line):
    """an answer without _meta, resultType and the copy for programs, as the text says"""
    m = json.loads(line); r = m['result']; return f'{{"jsonrpc": "2.0", "id": {m["id"]}, "result": {{"content": {J(r["content"])}, "isError": {J(r["isError"])}, ...}}}}'
bad = lambda k: S[k]['runs'][0]
def two():
    t = D['two']['list']['out']; return 'laptop$ ' + D['two']['list']['cmd'] + '\n...\n' + t[t.index('tool:        clouds'):].rstrip()
def short_call():
    m = json.loads(D['terminal']['file']); del m['params']['_meta']; return J(m)
def hello():
    """the three lines of the older greeting; the list of what the server offers is cut"""
    q = L('old')[:3]; c = json.dumps(json.loads(q[1])['result']['capabilities'], separators=(',', ':')); assert q[1].count(c) == 1; q[1] = q[1].replace(c, '{...}'); return '\n'.join(q)
OUT = {
    'list': run(O['list']), 'cairo': '\n'.join(run(O['cairo']).split('\n')[-2:]), 'cairo cmd': run(O['cairo']), 'paris': run(O['paris']),
    'host': D['hosting']['out'].rstrip(), 'call file': D['terminal']['file'].strip(), 'by hand': f"laptop$ {D['terminal']['cmd']}\n{D['terminal']['out'].rstrip()}",
    'short call': short_call(), 'short answer': result(D['terminal']['out'].strip()),
    'listed': listed(), 'cairo line': result(L('modern')[5]), 'paris line': result(L('modern')[7]), 'unknown method': back('unknown method'), 'other version': back('other version'), 'unknown tool': result(back('unknown tool')),
    'complaint': next(l for l in bad('half')['err'].split('\n') if 'Invalid JSON' in l).strip().replace(', input_type=str]', ']'),
    'two': two(), 'noon': '\n'.join(l for l in run(D['two']['wrong']).split('\n') if not l.startswith(('tool:', 'description:', 'hour: 0', 'input:'))),
    'more': run(D['more']), 'more code': (lambda s: s[s.index('@mcp.resource'):s.index('if __name__')].rstrip())(open(H + '/sky_more.py').read()), 'old call': L('old')[5], 'new call': L('modern')[4], 'old hello': hello(), 'http': f"laptop$ {D['http']['cmd']}\n" + '\n'.join(l for l in D['http']['out'].split('\n') if not l.startswith(('date:', 'server:'))),
}
CODE = {n: open(f'{H}/{n}').read().strip() for n in os.listdir(H) if n.endswith(('.py', 'clouds.txt'))}
if len(sys.argv) > 1:
    esc = lambda s: html.escape(s, quote=False)
    for f in sys.argv[1:]:
        t = open(f).read(); t = re.sub(r'@@OUT ([^@]+)@@', lambda m: esc(OUT[m[1]]), t); sys.stdout.write(re.sub(r'@@CODE ([^@]+)@@', lambda m: esc(CODE[m[1]]), t))
else:
    size = lambda k: [[x['dir'], x['bytes'], (json.loads(x['line']).get('method') or 'answer ' + str(json.loads(x['line'])['id']))] for x in M[k]['lines']]
    box = {k: [v['sent'][0], v['back'][0][1] if v['back'] else ''] for k, v in D['box'].items()}
    open(H + '/../parts/40_js_h17_data.js', 'w').write('// written by src/lesson17/fill.py from the recorded runs; do not edit by hand\nwindow.H17D=' + json.dumps(dict(old=size('old'), new=size('modern')[:6], box=box), ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + ';\n')
if __name__ == '__main__' and os.environ.get('SHOW'): [print('==', k + '\n' + v) for k, v in OUT.items()]
