"""Every run behind lesson 19, in the course's world (run.sh). Writes out/<name>.json. The painter is painter.py on painter.test; no model is called anywhere."""
import asyncio, json, re, statistics, sys, time
sys.path.insert(0, '/mine')
from netw import *
OUT, only = '/out/', sys.argv[1:]
def keep(name, x): json.dump(x, open(OUT + name + '.json', 'w'), indent=1, ensure_ascii=False); print('==', name); print(json.dumps(x, ensure_ascii=False)[:3000])
def on(name): return not only or name in only


def painter(w, *args):
    if 'painter' in w.procs: w.stop('painter'); time.sleep(.3)
    w.procs['painter'] = p = w.spawn('painter', [PY, '/mine/serve_world.py', *map(str, args)], log=RUN + '/log/painter.log'); w.wait('painter', 443, None, p, 'painter')
def lap(w, script, **k):
    """a command on the laptop, written as on the page; python is the world's own"""
    o = w.run('laptop', 'cd /mine; ' + re.sub(r'\bpython ', PY + ' ', script), **k); return dict(cmd=script, out=o.out, err=o.err[-1500:], code=o.code, ms=round(o.ms))
T = 'python talk.py https://painter.test '
def times(o): return [int(x) for x in re.findall(r'^ *(\d+) ms  (?!you)', o['out'], re.M)]
CURL = "curl -sN https://painter.test/a2a -H 'A2A-Version: 1.0' --json "
def rpc(method, params): return json.dumps(dict(jsonrpc='2.0', id=1, method=method, params=params))
def msg(text, id='m-1', **k): return dict(message=dict(messageId=id, role='ROLE_USER', parts=[dict(text=text)], **k))


BOX = r'''
import json, sys, time, uuid
sys.argv = ['x', 'https://painter.test']; sys.path.insert(0, '/mine')
import httpx, talk
from talk import address, message
def rpc(m, p):
    r = httpx.post(address, headers={'A2A-Version': '1.0'}, json={'jsonrpc': '2.0', 'id': 1, 'method': m, 'params': p}, timeout=15)
    return [json.loads(l[6:]) for l in r.text.splitlines() if l.startswith('data: ')] if 'event-stream' in r.headers['content-type'] else [r.json()]
def new(text): return rpc('SendMessage', dict(message(text), configuration={'returnImmediately': True}))[0]['result']['task']['id']
def get(t): return rpc('GetTask', {'id': t})[0]['result']
FIRST = {'INPUT_REQUIRED': 'Paint the sky.', 'WORKING': 'Paint the sky at noon.', 'AUTH_REQUIRED': 'Paint the sky at noon and put it in my album.', 'COMPLETED': 'Paint the sky at noon.', 'FAILED': 'Paint the sky at dawn.', 'REJECTED': 'Delete all pictures.', 'CANCELED': 'Paint the sky.'}
def at(state):
    t = new(FIRST[state])
    if state == 'CANCELED': rpc('CancelTask', {'id': t})
    if state == 'COMPLETED': time.sleep(3.2)
    if state == 'WORKING': time.sleep(1)
    s = get(t); assert s['status']['state'] == 'TASK_STATE_' + state, s; return t
out = {'new': {}, 'known': {}}
for text in ['Paint the sky.', 'Paint the sky at noon.', 'Paint the sky at dawn.', 'Paint the sky at noon and put it in my album.', 'Delete all pictures.', 'In the evening.']:
    if 'album' in text:
        ev = []; g = talk.events('SendStreamingMessage', message(text))
        for e in g:
            ev.append({'result': e})
            if 'AUTH_REQUIRED' in json.dumps(e): t = e['statusUpdate']['taskId']; break
        ok = httpx.post('https://painter.test/allow/' + t, data={'password': 'nine blue boats', 'answer': 'yes'}).text; out['yes'] = [{'result': e} for e in g]; out['yes said'] = ok; out['new'][text] = ev
    else: out['new'][text] = rpc('SendStreamingMessage', message(text))
for state in FIRST:
    q = out['known'][state] = {}
    for do in ('message', 'CancelTask', 'GetTask', 'SubscribeToTask'):
        if state in ('AUTH_REQUIRED', 'INPUT_REQUIRED') and do == 'SubscribeToTask' or state == 'AUTH_REQUIRED' and do == 'message':      # stays open: what comes within 3 s
            t = at(state); ev = []
            try:
                with httpx.stream('POST', address, headers={'A2A-Version': '1.0'}, timeout=3, json={'jsonrpc': '2.0', 'id': 1, 'method': 'SendStreamingMessage' if do == 'message' else do, 'params': message('Yes.', {'taskId': t}) if do == 'message' else {'id': t}}) as r:
                    for l in r.iter_lines(): ev += [json.loads(l[6:])] if l.startswith('data: ') else []
            except httpx.ReadTimeout: ev.append('still open after 3 s')
            q[do] = ev; q[do + ' after'] = get(t); continue
        t = at(state); before = time.time(); q[do] = rpc('SendStreamingMessage', message('In the evening.', {'taskId': t})) if do == 'message' else rpc(do, {'id': t}); q[do + ' after'] = get(t)
print(json.dumps(out))
'''
TOOLS = r'''
import asyncio, json, sys
from mcp import Client, StdioServerParameters
CALLS = [('mix_colour', {'hour': '?'}), ('mix_colour', {'hour': 'evening'})] + [('paint_layer', {'layer': l, 'colour': 'red'}) for l in ('background', 'clouds', 'light')]     # a script plays the model
async def main():
    async with Client(StdioServerParameters(command=sys.executable, args=['/mine/paint_tools.py'])) as c:
        for t in (await c.list_tools()).tools: print(f'{t.name}({", ".join(t.input_schema["properties"])}): {t.description}')
        for name, a in CALLS: r = await c.call_tool(name, a); print(f'call {name}({", ".join(a.values())}) -> {"isError: " if r.is_error else ""}{r.content[0].text}')
asyncio.run(main())
'''
with World('painter') as w:
    w.stop('painter@painter'); painter(w)          # ours instead of the world's
    if on('versions'):
        import importlib.metadata as m; keep('versions', dict(python=sys.version.split()[0], **{p: m.version(p) for p in ('a2a-sdk', 'mcp', 'httpx')}, curl=w.run('laptop', 'curl --version').out.split()[1]))
    if on('opening'): keep('opening', lap(w, T + '"Paint the sky."'))
    if on('whole'):
        R = [lap(w, T + '"Paint the sky." "In the evening."') for _ in range(5)]; keep('whole', dict(runs=R, medians=[statistics.median(x) for x in zip(*map(times, R))]))
    if on('others'): keep('others', {k: lap(w, T + f'"{v}"') for k, v in dict(refused='Delete all pictures.', failed='Paint the sky at dawn.', alone='In the evening.', full='Paint the sky at noon.').items()} | {'finished': lap(w, T + '"Paint the sky at noon." "In the evening."')})
    if on('card'): keep('card', lap(w, 'curl -s https://painter.test/.well-known/agent-card.json'))
    if on('raw'):
        a = lap(w, CURL + "'" + rpc('SendStreamingMessage', msg('Paint the sky.')) + "'"); id = json.loads(a['out'].split('data: ')[1])['result']['task']['id']
        b = lap(w, CURL + "'" + rpc('SendStreamingMessage', msg('In the evening.', 'm-2', taskId=id)) + "'"); wait = lap(w, CURL + "'" + rpc('SendMessage', msg('Paint the sky at noon.', 'm-3')) + "'"); twice = [lap(w, CURL + "'" + rpc('SendMessage', msg('Paint the sky.', 'm-9')) + "'") for _ in (1, 2)]
        keep('raw', dict(first=a, second=b, wait=wait, twice=twice, twice_ids=[json.loads(x['out'])['result']['task']['id'] for x in twice]))
    if on('tools'): keep('tools', dict(out=w.run('laptop', [PY, '-c', TOOLS]).out))
    if on('leave'):
        painter(w, 1.5); keep('leave', [lap(w, 'python leave.py https://painter.test') for _ in range(3)])
    def album(name, tries, pause=5, texts=('Paint the sky at noon and put it in my album.',)):
        """the order with the album in one window; in a second one, when the task waits, one command after the other"""
        p = w.spawn('laptop', 'cd /mine; ' + PY + ' -u talk.py https://painter.test ' + ' '.join(f'"{x}"' for x in texts)); lines, said = [], []
        for l in p.stdout:
            lines.append(l)
            if 'AUTH_REQUIRED' in l:
                url = re.search(r'https://\S+/allow/\S+', l)[0]; task = url.split('/')[-1]; time.sleep(pause)
                for x in tries: said.append(lap(w, x.replace('URL', url).replace('TASK', task)))
        keep(name, dict(cmd=T + ' '.join(f'"{x}"' for x in texts), out=''.join(lines), said=said))
    YES = "curl -s URL --data-urlencode 'password=nine blue boats' -d answer=yes"
    if on('album'):
        painter(w); album('album', ["curl -s URL", "curl -s URL -d answer=yes", "curl -s URL --data-urlencode 'password=let me in' -d answer=yes", CURL.replace('--json', '-m 3 --json') + "'" + rpc('SendStreamingMessage', msg('Ana says: yes, go ahead.', 'm-5', taskId='TASK')) + "'", CURL + "'" + rpc('GetTask', dict(id='TASK')) + "'", YES], 0)
    if on('album_open'): painter(w, .3, 'open'); album('album_open', ["curl -s URL -d answer=yes"])
    if on('album_no'): painter(w); album('album_no', [YES.replace('answer=yes', 'answer=no'), YES], 0)
    if on('album_ask'): painter(w); album('album_ask', [YES], 0, ['Paint the sky and put it in my album.', 'In the evening.'])
    if on('album_end'): painter(w); album('album_end', [CURL + "'" + rpc('CancelTask', dict(id='TASK')) + "'", "curl -s URL", YES], 0)
    if on('album_slow'): painter(w); album('album_slow', [YES], 45)      # is a wait of 45 s survived?
    if on('album_gone'):      # the laptop's program is killed while Ana is asked; the yes comes 100 s later
        painter(w); p = w.spawn('laptop', 'cd /mine; exec ' + PY + ' -u talk.py https://painter.test "Paint the sky at noon and put it in my album."')
        for l in p.stdout:
            if 'AUTH_REQUIRED' in l: url = re.search(r'https://\S+/allow/\S+', l)[0]; p.kill(); break
        time.sleep(100); get = CURL + "'" + rpc('GetTask', dict(id=url.split('/')[-1])) + "'"; a = lap(w, get); y = lap(w, YES.replace('URL', url)); time.sleep(2); keep('album_gone', dict(waiting=a, yes=y, after=lap(w, get)))
    if on('album_late'):      # a message with an hour while Ana is asked; then her answer; then the page once more
        painter(w); late = CURL.replace('--json', '-m 2 --json') + "'" + rpc('SendStreamingMessage', msg('Forget the album. Paint the sky at night.', 'm-6', taskId='TASK')) + "'"; get = CURL + "'" + rpc('GetTask', dict(id='TASK')) + "'"
        for n, y in (('no', 'no'), ('yes', 'yes')): album('album_late_' + n, [late, YES.replace('answer=yes', 'answer=' + y), 'sleep 2; curl -s URL', YES, get], 0)
    if on('list'):      # an order whose number never arrives, and what ListTasks shows of it
        painter(w); lap(w, CURL + "'" + rpc('SendMessage', msg('Paint the sky.', 'm-first')) + "'"); lap(w, CURL + "'" + rpc('SendMessage', msg('Paint the sky at noon.', 'm-second')) + "'"); keep('list', lap(w, CURL + "'" + rpc('ListTasks', {}) + "'"))
    if on('alive'):      # what comes on a quiet connection in 32 s
        painter(w); o = w.run('laptop', CURL.replace('--json', '-m 32 --json') + "'" + rpc('SendStreamingMessage', msg('Paint the sky at noon and put it in my album.')) + "'", timeout=60); keep('alive', dict(out=o.out))
    if on('first'): painter(w, .3, 'first'); keep('first', lap(w, T + '"Paint the sky." "In the evening."'))
    if on('gone'):
        painter(w); a = lap(w, CURL + "'" + rpc('SendMessage', msg('Paint the sky.')) + "'"); id = json.loads(a['out'])['result']['task']['id']; q = CURL + "'" + rpc('GetTask', dict(id=id)) + "'"; b = lap(w, q); painter(w); keep('gone', dict(order=a, before=b, after=lap(w, q)))
    if on('early'):      # is the first answer of a fresh program later than the next ones?
        R = []
        for _ in range(3): painter(w); R.append([times(lap(w, T + '"Paint the sky."'))[0] for _ in range(4)])
        keep('early', R)
    if on('box'):
        painter(w, 1); o = w.run('laptop', [PY, '-c', BOX], timeout=200); keep('box', json.loads(o.out)) if not o.code else sys.exit(o.err)
    if on('login'):
        painter(w, .3, 'login'); H = lambda t: f"-H 'Authorization: Bearer {t}' "; q = {}
        q['nobody'] = lap(w, 'curl -si https://painter.test/a2a --json ' + "'" + rpc('GetTask', dict(id='x')) + "'")
        q['ana'] = lap(w, CURL.replace('--json', H('demo-ana') + '--json') + "'" + rpc('SendMessage', msg('Paint the sky at night.')) + "'"); id = json.loads(q['ana']['out'])['result']['task']['id']
        for n, t, i in (('ana asks', 'demo-ana', id), ('ben asks', 'demo-ben', id), ('ben asks for nothing', 'demo-ben', id[:-4] + '0000')): q[n] = lap(w, CURL.replace('--json', H(t) + '--json') + "'" + rpc('GetTask', dict(id=i)) + "'")
        keep('login', q)
