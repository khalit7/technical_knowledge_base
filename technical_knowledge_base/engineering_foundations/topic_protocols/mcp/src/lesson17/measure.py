"""The runs of lesson 17, all on one computer, in the course's container (run.sh). No model is called.  measure.py [names]  writes /out/<name>.json"""
import asyncio, json, os, shutil, statistics, subprocess, sys, time
PY, W = sys.executable, '/tmp/w'; shutil.copytree('/mine', W, ignore=shutil.ignore_patterns('out', '__pycache__'), dirs_exist_ok=True); os.chdir(W)
TEE = '/world/stages/tee_stdio.py'
META = {'io.modelcontextprotocol/protocolVersion': '2026-07-28', 'io.modelcontextprotocol/clientCapabilities': {}}
SRC = open('sky_server.py').read()


def run(*a, stdin=None, limit=60):
    """one command: what it printed, on both channels, and how long it took"""
    t = time.time()
    try: p = subprocess.run([PY, *a], input=stdin, text=True, capture_output=True, timeout=limit); o, e, c = p.stdout, p.stderr, p.returncode
    except subprocess.TimeoutExpired as x: o, e, c = (x.stdout or b'').decode(), (x.stderr or b'').decode(), 'stopped by us'
    r = dict(cmd='python ' + ' '.join(f"'{q}'" if '{' in q else q for q in a), out=o, err=e, code=c, s=round(time.time() - t, 2)); print('$', r['cmd'], f"({r['s']} s, {c})\n" + o + ('  [errors channel] ' + e[-900:] if e else '')); return r


def message(method, id=1, meta=META, **params):
    if meta is not None: params['_meta'] = meta
    m = {'jsonrpc': '2.0', 'method': method, 'params': params}
    if id is not None: m = {'jsonrpc': '2.0', 'id': id, 'method': method, 'params': params}
    return json.dumps(m, separators=(',', ':'))


def by_hand(lines, server='sky_server.py', wait=1.5):
    """types lines into a server's standard input, keeps it open for `wait` seconds, and notes each line that comes back with its time"""
    import threading
    p = subprocess.Popen([PY, server], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True); back, errs = [], []; t0 = [None]
    threading.Thread(target=lambda: [back.append((round(time.time() - (t0[0] or time.time()), 3), l.rstrip('\n'))) for l in p.stdout], daemon=True).start()
    threading.Thread(target=lambda: [errs.append(l.rstrip('\n')) for l in p.stderr], daemon=True).start()
    p.stdin.write(message('server/discover', 'warm') + '\n'); p.stdin.flush()          # wait until the server is up, so that times count from the question
    while not back: time.sleep(.01)
    back.clear(); t0[0] = time.time()
    for l in lines: p.stdin.write(l + '\n')
    p.stdin.flush(); time.sleep(wait); p.stdin.close(); p.wait(10); time.sleep(.1)
    r = dict(sent=lines, back=back, err=errs); print(json.dumps(r, indent=1)); return r


def wire(server, calls, mode='auto'):
    """a client with the SDK, and every line that crossed (bytes with the line end)"""
    log = '/tmp/wire.log'
    code = f'''import asyncio, json, sys
from mcp import Client, StdioServerParameters
async def main():
    async with Client(StdioServerParameters(command=sys.executable, args=[{TEE!r}, {log!r}, sys.executable, {server!r}]), mode={mode!r}) as c:
        await c.list_tools()
        for t, a in {calls!r}: await c.call_tool(t, a)
asyncio.run(main())'''
    r = run('-c', code); r['cmd'] = f'client, mode {mode}'
    r['lines'] = [dict(dir=d, bytes=len(t.encode()), line=t.rstrip('\n')) for d, t in map(json.loads, open(log))]
    for l in r['lines']: print(l['dir'], l['bytes'], l['line'])
    return r


def variant(name, old, new): assert SRC.count(old) == 1; open(name, 'w').write(SRC.replace(old, new)); return name


def opening(): return dict(list=run('ask_any.py', 'sky_server.py'), cairo=run('ask_any.py', 'sky_server.py', 'look_at_sky', '{"city": "Cairo"}'), paris=run('ask_any.py', 'sky_server.py', 'look_at_sky', '{"city": "Paris"}'), sky_in_client=open('ask_any.py').read().lower().count('sky'))
def messages(): return dict(modern=wire('sky_server.py', [('look_at_sky', {'city': 'Cairo'}), ('look_at_sky', {'city': 'Paris'})]), old=wire('sky_server.py', [('look_at_sky', {'city': 'Cairo'})], 'legacy'), plain=wire('sky_server.py', [('look_at_sky', {'city': 'Cairo'})], '2026-07-28'))
def hosting(): return run('host.py')
def more(): return run('look_around.py')


def order():
    """two questions on one line; the first one's camera is slow"""
    variant('slow_sky.py', '    return CAMERAS', '    if city == "Berlin": time.sleep(0.5)\n    return CAMERAS'); t = open('slow_sky.py').read(); open('slow_sky.py', 'w').write('import time\n' + t)
    return by_hand([message('tools/call', 1, name='look_at_sky', arguments={'city': 'Berlin'}), message('tools/call', 2, name='look_at_sky', arguments={'city': 'Cairo'})], 'slow_sky.py')


def stray():
    """a print in the server's program, in four places"""
    P = 'print("starting ...", flush=True)\n'; H = 'print("starting ... ", end="", flush=True)\n'
    V = dict(none='sky_server.py', line=variant('print_line.py', 'CAMERAS =', P + 'CAMERAS ='), half=variant('print_half.py', 'CAMERAS =', H + 'CAMERAS ='), tool=variant('print_tool.py', '    if city', '    print("looking at", city, flush=True)\n    if city'), late=variant('print_late.py', '    if city', '    print("looking at", city)\n    if city'))
    call = ['look_at_sky', '{"city": "Cairo"}']; r = {}
    for k, f in V.items():
        q = [run('ask_any.py', f, *call) for _ in range(5)]; r[k] = dict(file=f, runs=q, median=statistics.median(x['s'] for x in q))
    r['half wire'] = wire('print_half.py', [('look_at_sky', {'city': 'Cairo'})])
    t = open('ask_any.py').read().replace('Client(start)', 'Client(start, mode="2026-07-28")'); open('ask_plain.py', 'w').write(t); r['half, no first question'] = run('ask_plain.py', 'print_half.py', *call, limit=60)
    r['medians'] = {k: v['median'] for k, v in r.items() if isinstance(v, dict) and 'median' in v}; print(r['medians']); return r


CHOICES = {
    'discover': message('server/discover'), 'list': message('tools/list'),
    'Cairo': message('tools/call', name='look_at_sky', arguments={'city': 'Cairo'}), 'Berlin': message('tools/call', name='look_at_sky', arguments={'city': 'Berlin'}), 'Paris': message('tools/call', name='look_at_sky', arguments={'city': 'Paris'}),
    'number': message('tools/call', name='look_at_sky', arguments={'city': 7}), 'no city': message('tools/call', name='look_at_sky', arguments={}), 'town': message('tools/call', name='look_at_sky', arguments={'town': 'Cairo'}),
    'unknown tool': message('tools/call', name='look_at_sea', arguments={'city': 'Cairo'}), 'unknown method': message('tools/teleport'), 'no name': message('tools/call', arguments={'city': 'Cairo'}),
    'no version': message('tools/list', meta=None), 'other version': message('tools/list', meta={**META, 'io.modelcontextprotocol/protocolVersion': '1900-01-01'}), 'no id': message('tools/list', id=None), 'not json': 'What colour is the sky?'}
def box(): return {k: by_hand([l]) for k, l in CHOICES.items()}


def terminal():
    """the by-hand run of the page, exactly as printed there"""
    open('call.json', 'w').write(message('tools/call', name='look_at_sky', arguments={'city': 'Cairo'}) + '\n')
    c = '(cat call.json; sleep 1) | python sky_server.py'; p = subprocess.run(c, shell=True, text=True, capture_output=True); q = [subprocess.run('python sky_server.py < call.json', shell=True, text=True, capture_output=True).stdout for _ in range(10)]
    r = dict(file=open('call.json').read(), cmd=c, out=p.stdout, err=p.stderr, answered_without_waiting=sum(bool(x) for x in q)); print(json.dumps(r, indent=1)); return r


def http():
    """the same message as one HTTP request, on the same computer"""
    open('sky_http.py', 'w').write(SRC.replace('mcp.run("stdio")', 'mcp.run("streamable-http", host="127.0.0.1", port=8000)')); s = subprocess.Popen([PY, 'sky_http.py'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(2)
    body = message('tools/call', name='look_at_sky', arguments={'city': 'Cairo'}); open('call.json', 'w').write(body)
    H = ['Accept: application/json, text/event-stream', 'MCP-Protocol-Version: 2026-07-28', 'Mcp-Method: tools/call', 'Mcp-Name: look_at_sky']
    def go(h, b='@call.json'): return subprocess.run(['curl', '-si', 'http://127.0.0.1:8000/mcp', *sum((['-H', x] for x in h), []), '--json', b], text=True, capture_output=True).stdout
    r = dict(cmd="curl -si http://127.0.0.1:8000/mcp --json @call.json \\\n  " + ' \\\n  '.join(f"-H '{x}'" for x in H), out=go(H), body=body, less={x.split(':')[0]: go([y for y in H if y != x]) for x in H}, wrong_name=go(H[:3] + ['Mcp-Name: look_at_sea'])); s.terminate(); print(json.dumps(r, indent=1)); return r


def edges():
    """two small ones: a note on the errors channel at the start, and an exception that is not a ToolError"""
    n = variant('note_right.py', 'CAMERAS =', 'import sys\nprint("starting ...", file=sys.stderr, flush=True)\nCAMERAS =')
    e = variant('other_error.py', 'raise ToolError(', 'raise ValueError(')
    return dict(right=run('ask_any.py', n, 'look_at_sky', '{"city": "Cairo"}'), other=run('ask_any.py', e, 'look_at_sky', '{"city": "Paris"}'))


def two():
    """a second tool with an input that may be left out; and what starting the server costs against one call"""
    n = variant('sky_two.py', 'if __name__', open('clouds.txt').read().strip() + '\n\nif __name__')
    c = ['clouds_tomorrow']; r = dict(list=run('ask_any.py', n), short=run('ask_any.py', n, *c, '{"city": "Cairo"}'), full=run('ask_any.py', n, *c, '{"city": "Cairo", "hour": 18}'), wrong=run('ask_any.py', n, *c, '{"city": "Cairo", "hour": "noon"}'))
    code = '''import asyncio, statistics, sys, time
from mcp import Client, StdioServerParameters
async def main():
    t = time.time()
    async with Client(StdioServerParameters(command=sys.executable, args=["sky_server.py"])) as c:
        await c.list_tools(); print(round((time.time() - t) * 1000)); q = []
        for _ in range(100): t = time.time(); await c.call_tool("look_at_sky", {"city": "Cairo"}); q.append(time.time() - t)
        print(round(statistics.median(q) * 1000, 2))
asyncio.run(main())'''
    r['start and call, ms'] = [run('-c', code)['out'].split() for _ in range(5)]; return r


def trouble():
    """no answer: a server that dies in the tool, one that hangs, and a lost answer with and without a time limit; the client's exception, the time, every line sent"""
    r = {}
    def client(server, mode='auto', limit=None, tool=True):
        log = '/tmp/wire.log'
        code = f'''import asyncio, sys, time
from mcp import Client, StdioServerParameters
async def main():
    t = time.time()
    try:
        async with Client(StdioServerParameters(command=sys.executable, args=[{TEE!r}, {log!r}, sys.executable, {server!r}]), mode={mode!r}, read_timeout_seconds={limit!r}) as c:
            await c.list_tools(); t = time.time()
            if {tool!r}: print((await c.call_tool("look_at_sky", {{"city": "Cairo"}})).content[0].text)
    except BaseException as e:
        while isinstance(e, BaseExceptionGroup): e = e.exceptions[0]
        print(type(e).__name__, "|", e, "|", round(time.time() - t, 2))
asyncio.run(main())'''
        q = run('-c', code, limit=40); q['cmd'] = f'client of {server}, mode {mode}, time limit {limit}'; q['lines'] = [dict(dir=d, line=x.rstrip('\n')) for d, x in map(json.loads, open(log))]
        for l in q['lines']: print(l['dir'], l['line'][:200])
        return q
    r['dies'] = [client(variant('dies.py', '    if city', '    import os; os._exit(1)\n    if city')) for _ in range(3)]
    r['dies, ask_any'] = [run('ask_any.py', 'dies.py', 'look_at_sky', '{"city": "Cairo"}') for _ in range(5)]
    r['hangs, limit 3'] = client(variant('hangs.py', '    if city', '    import time; time.sleep(3600)\n    if city'), limit=3)
    H = 'print("starting ... ", end="", flush=True)\n'; h = variant('print_half.py', 'CAMERAS =', H + 'CAMERAS =')
    r['glued, no discover, limit 3'] = client(h, '2026-07-28', 3, False)
    n = variant('print_half_late.py', 'CAMERAS =', H.replace(', flush=True', '') + 'CAMERAS ='); r['half without flush'] = [run('ask_any.py', n, 'look_at_sky', '{"city": "Cairo"}') for _ in range(5)]
    r['half without flush, wire'] = wire(n, [('look_at_sky', {'city': 'Cairo'})])
    r['glued, limit 3'] = client(h, 'auto', 3)
    return r


def forms():
    """what the check of the input lets through, and a range in the form itself"""
    n = variant('sky_two.py', 'if __name__', open('clouds.txt').read().strip() + '\n\nif __name__'); c = 'clouds_tomorrow'
    t = open(n).read().replace('from mcp.server import', 'from typing import Annotated\nfrom pydantic import Field\nfrom mcp.server import').replace('hour: int = 12', 'hour: Annotated[int, Field(ge=0, le=23)] = 12'); open('sky_range.py', 'w').write(t)
    return dict(text=run('ask_any.py', n, c, '{"city": "Cairo", "hour": "7"}'), high=run('ask_any.py', n, c, '{"city": "Cairo", "hour": 99}'), extra=run('ask_any.py', n, c, '{"city": "Cairo", "colour": "red"}'), range=run('ask_any.py', 'sky_range.py', c, '{"city": "Cairo", "hour": 99}'))


def versions():
    import importlib.metadata as m
    return dict(python=sys.version.split()[0], **{p: m.version(p) for p in ('mcp', 'mcp-types', 'pydantic', 'starlette', 'uvicorn')}, curl=subprocess.run(['curl', '--version'], text=True, capture_output=True).stdout.split()[1])


ALL = dict(opening=opening, messages=messages, hosting=hosting, more=more, order=order, stray=stray, box=box, terminal=terminal, http=http, edges=edges, two=two, trouble=trouble, forms=forms, versions=versions)
for n in sys.argv[1:] or ALL:
    print(f'\n==== {n}'); d = ALL[n](); json.dump(d, open(f'/out/{n}.json', 'w'), indent=1)
