"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_h19_data.js. With files: prints them with @@OUT name@@ (real output, as text) and @@CODE file@@ (one of these scripts) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); D = {n[:-5]: json.load(open(f'{H}/out/{n}')) for n in sorted(os.listdir(H + '/out')) if n.endswith('.json')}
J = lambda x: json.dumps(x, ensure_ascii=False)
def run(r): return f"laptop$ {r['cmd']}\n{r['out'].rstrip()}"
def body(r): return json.loads(re.search(r"--json '(.*)'", r['cmd'])[1])
def events(r): return [json.loads(l[6:])['result'] for l in r['out'].split('\n') if l.startswith('data: ')]
def short(x): return re.sub(r'([0-9a-f]{8})-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', r'\1...', x)
R, L = D['raw'], D['login']
def card():
    """the card of the run with line breaks; only the fields that the lesson explains"""
    c = json.loads(D['card']['out']); s = c['skills'][0]
    return ('{"name": %s,\n "description": %s,\n "supportedInterfaces": [{"url": %s,\n                          "protocolBinding": "JSONRPC", "protocolVersion": "1.0"}],\n "capabilities": {"streaming": true},\n "skills": [{"id": %s,\n             "description": %s,\n             "examples": %s, ...}], ...}'
            % (J(c['name']), J(c['description']), J(c['supportedInterfaces'][0]['url']), J(s['id']), J(s['description']), J(s['examples'])))
def asked(r):
    b = body(r); m = b['params']['message']; t = f', "taskId": "{m["taskId"]}"' if 'taskId' in m else ''
    return short(f'{{"jsonrpc": "2.0", "id": 1, "method": {J(b["method"])},\n "params": {{"message": {{"messageId": {J(m["messageId"])}{t},\n   "role": "ROLE_USER", "parts": {J(m["parts"])}}}}}}}')
def got():
    a, b = events(R['first']); t = a['task']; u = b['statusUpdate']; assert u['taskId'] == t['id']
    return short(f'data: {{"result": {{"task": {{"id": "{t["id"]}",\n   "status": {{"state": "{t["status"]["state"]}"}}, ...}}}}, ...}}\n\ndata: {{"result": {{"statusUpdate": {{"taskId": "{u["taskId"]}",\n   "status": {{"state": "{u["status"]["state"]}",\n     "message": {{"parts": {J(u["status"]["message"]["parts"])}, ...}}, ...}}}}}}, ...}}')
def piece():
    a = events(R['second'])[2]['artifactUpdate']; return short(f'data: {{"result": {{"artifactUpdate": {{"taskId": "{a["taskId"]}",\n   "artifact": {{"artifactId": "{a["artifact"]["artifactId"]}", "parts": {J(a["artifact"]["parts"])}}},\n   "append": true}}}}, ...}}')
def err(s): e = json.loads(s)['error']; return short(f'{{"error": {{"code": {e["code"]},\n           "message": {J(e["message"])}, ...}}, ...}}')
def execute():
    """the painter's function without the lines about the album (section 7)"""
    t = re.search(r'^    async def execute.*?(?=\n\n    async def cancel)', open(H + '/painter.py').read(), re.S | re.M)[0]
    return re.sub(r'        said = .*?Ana said no\."\)\)', '        # ... the lines about the album stand here: section 7', t, flags=re.S)
fin = D['others']['finished']; album = D['album']
OUT = {'opening': run(D['opening']), 'whole': run(D['whole']['runs'][0]), 'tools': D['tools']['out'].rstrip(), 'card': card(), 'ask 1': asked(R['first']), 'got 1': got(), 'ask 2': asked(R['second']), 'piece': piece(),
       **{k: run(D['others'][k]) for k in ('refused', 'failed', 'alone')}, 'finished': err(fin['err']), 'leave': run(D['leave'][2]), 'not hers': err(L['ben asks']['out']), 'album': short(run(album)),
       'code event': re.search(r'^def events.*?(?=\n\n)', open(H + '/talk.py').read(), re.S | re.M)[0], 'first': run(D['first']), 'code allow': re.search(r'^PAGE = .*?^async def allow.*?(?=\n\ndef )', open(H + '/painter.py').read(), re.S | re.M)[0], 'code execute': execute(), 'code album': re.sub('^        ', '', re.search(r'^        said = .*?Ana said no\."\)\)', open(H + '/painter.py').read(), re.S | re.M)[0], flags=re.M)}
assert L['ben asks']['out'] == L['ben asks for nothing']['out']
CODE = {n: open(f'{H}/{n}').read().strip() for n in os.listdir(H) if n.endswith('.py')}
def tiny(e):
    """an event or an answer as [kind, state, words, pieces], an error as ['error', code, text, 0]"""
    if isinstance(e, str): return ['open', '', '', 0]
    if 'error' in e: return ['error', e['error']['code'], short(e['error']['message']), 0]
    r = e['result']; k, w = ('GetTask' if 'status' in r and 'id' in r else next(iter(r))), r if 'status' in r and 'id' in r else next(iter(r.values())); s = w.get('status', {})
    words = ' / '.join(p['text'].strip() for p in (s.get('message') or w.get('artifact') or {'parts': []})['parts']); return [k, s.get('state', '')[11:], short(words), sum(len(a['parts']) for a in w.get('artifacts', []))]
if len(sys.argv) > 1:
    esc = lambda s: html.escape(s, quote=False)
    for f in sys.argv[1:]:
        t = open(f).read(); t = re.sub(r'@@OUT ([^@]+)@@', lambda m: esc(OUT[m[1]]), t); sys.stdout.write(re.sub(r'@@CODE ([^@]+)@@', lambda m: esc(CODE[m[1]]), t))
else:
    B = D['box']; new = {k: [tiny(e) for e in v] for k, v in B['new'].items()}; known = {s: {d: [tiny(e) for e in v] for d, v in q.items() if not d.endswith(' after')} for s, q in B['known'].items()}
    after = {s: {d[:-6]: tiny({'result': v}) for d, v in q.items() if d.endswith(' after')} for s, q in B['known'].items()}
    open(H + '/../parts/40_js_h19_data.js', 'w').write('// written by src/lesson19/fill.py from the recorded runs; do not edit by hand\nwindow.H19D=' + json.dumps({'new': new, 'known': known, 'after': after, 'yes': [tiny(e) for e in B['yes']]}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + ';\n')
if __name__ == '__main__' and os.environ.get('SHOW'): [print('==', k + '\n' + v) for k, v in OUT.items()]
