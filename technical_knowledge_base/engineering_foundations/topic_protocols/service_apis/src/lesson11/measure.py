"""The runs of lesson 11. Each function returns what the page quotes; main writes out/<name>.json. Without names: all of them (about five minutes, because two of them wait for a slow model and one for a full minute)."""
import json, sys, threading
from world11 import *
U = 'http://chat.test'
def curl(w, args, who='laptop', **k): o = w.run(who, 'curl ' + args, **k); return dict(cmd='curl ' + args, out=o.out.replace('\r', ''), err=o.err, code=o.code)
def py(w, name, code=0, **k): o = w.run('laptop', [PY, f'{H}/{name}.py'], **k); assert (o.code != 0) == bool(code), (name, o.err); return o.out + (o.err.strip().split('\n')[-1] if code else '')
J = lambda o: "--json '" + json.dumps(o) + "'"
KEY = "-H 'Idempotency-Key: order-7' "
balance = lambda w: curl(w, f'-s {U}/v1/credits')

def puzzle(w):
    """the answer to the first try is 3 seconds late, and the program waits 1; five times, to see that it is no accident"""
    runs = []
    for _ in range(5):
        w.set(late=[3000]); mark = len(w.log('app')); at = len(w.log('nginx_access'))
        out = py(w, 'buy_naive'); b = balance(w); time.sleep(2.2); runs.append(dict(out=out, balance=b['out'], app=[l for l in w.log('app')[mark:].split('\n') if 'POST /v1' in l], front=[l for l in w.log('nginx_access')[at:].split('\n') if 'POST /v1' in l]))
    return dict(runs=runs, balance=balance(w))
def five(w):
    w.set(); q = {'question': 'What colour is the sky?'}
    return [curl(w, a) for a in (f'-si {U}/v1/messages {J(q)}', f'-si {U}/v1/chats', f'-si {U}/v1/credits', f'-si {U}/v1/credits {J(dict(amount=20))}', f'-si {U}/v1/jobs {J(q)}')]
def names(w):
    w.set(); before = curl(w, f"-s '{U}/v1/chats?page=1&size=6'"); out = py(w, 'preview'); after = curl(w, f"-s '{U}/v1/chats?page=1&size=6'")
    w.model(first_ms=20000); w.set(); j = curl(w, f"-s {U}/v1/jobs {J(dict(question='What colour is the sky?'))}"); c = [curl(w, f'-s -X POST {U}/v1/jobs/job_1/cancel') for _ in range(2)]; w.model(); time.sleep(.2)
    return dict(before=before, preview=out, after=after, job=j, cancel=c)
def key(w):
    buy = lambda n=20, k=KEY, x='': curl(w, f"-si {x}{U}/v1/credits {k}{J(dict(amount=n))}")
    w.set(late=[3000]); r = dict(late=buy(x='-m 1 '), again=buy(), third=buy(), balance=balance(w), other=buy(50), balance2=balance(w))
    # the clock of the server moved on by 25 hours; the memory stays, so the key is found and is too old
    r['after a day'] = after_a_day(w); return r
def after_a_day(w):
    buy = lambda: curl(w, f"-si {U}/v1/credits {KEY}{J(dict(amount=20))}")
    w.set(); a = buy(); w.run('app', "curl -s -X POST http://127.0.0.1:8000/later"); return [a, buy(), balance(w)]
def twice(w):
    """the second request comes while the first is still at work (2 s of work)"""
    w.set(work=2000); a = {}; T = threading.Thread(target=lambda: a.update(first=curl(w, f"-si {U}/v1/credits {KEY}{J(dict(amount=20))}"))); T.start(); time.sleep(1)
    a['second'] = curl(w, f"-si {U}/v1/credits {KEY}{J(dict(amount=20))}"); T.join(); a['third'] = curl(w, f"-si {U}/v1/credits {KEY}{J(dict(amount=20))}"); a['balance'] = balance(w); return a
def with_key(w):
    runs = []
    for _ in range(5): w.set(late=[3000]); runs.append((py(w, 'buy'), balance(w)['out']))
    w.set(work=2500); slow = [py(w, 'buy'), balance(w)['out']]
    w.stop('app'); T = threading.Timer(1.2, w.start_app); T.start(); down = [py(w, 'buy'), balance(w)['out']]; T.join()       # the first try meets a proxy without an app: 502
    w.set(); w.stop('nginx'); T = threading.Timer(1.2, w.start_front); T.start(); refused = [py(w, 'buy'), balance(w)['out']]; T.join()   # the first try finds no proxy at all: the connection is refused
    return dict(runs=runs, slow=slow, down=down, refused=refused)
def errors(w):
    w.set(); return dict(bad=curl(w, f"-si {U}/old/buy {J(dict(amount=3))}"), good=curl(w, f"-si {U}/v1/credits {J(dict(amount=3))}"), type_=curl(w, f"-si {U}/v1/credits {J(dict(amount='20'))}"), balance=balance(w))
def pages(w):
    new = lambda: curl(w, f"-s {U}/v1/chats {J(dict(title='The moon'))}"); g = lambda q: curl(w, f"-s '{U}/v1/chats?{q}'")
    w.set(); a = [g('page=1&size=3'), new(), g('page=2&size=3'), g('page=3&size=3')]
    w.set(); m = g('limit=3'); mark = json.loads(m['out'])['next']; b = [m, new(), g(f'limit=3&after={mark}')]
    w.set(); g('page=1&size=3'); curl(w, f'-s "{U}/old/delete_chat?id=6"'); gone = g('page=2&size=3')
    w.set(); m = json.loads(g('limit=3')['out'])['next']; curl(w, f'-s "{U}/old/delete_chat?id=4"'); held = g(f'limit=3&after={m}')     # the entry that the mark names is deleted
    w.set(); walk = py(w, 'all_chats'); return dict(held=held, number=a, mark=b, deleted=gone, walk=walk)
def slow(w):
    """a model that needs 70 seconds until its first word: asked directly, and as a job"""
    w.set(); w.model(first_ms=70000); time.sleep(.2); a = curl(w, f"-si -w '\\nafter %{{time_total}} s\\n' {U}/v1/messages {J(dict(question='What colour is the sky?'))}", timeout=100)
    w.set(); b = py(w, 'job', timeout=150); w.model(); return dict(direct=a, job=b)
def failed(w):
    w.set(); w.stop('model'); r = curl(w, f"-s {U}/v1/jobs {J(dict(question='What colour is the sky?'))}"); time.sleep(.5); g = curl(w, f'-si {U}/v1/jobs/job_1'); d = curl(w, f"-si {U}/v1/messages {J(dict(question='What colour is the sky?'))}"); w.start_model(); return dict(job=r, get=g, direct=d)
def limit(w):
    """three questions at two a minute; begun 15 s into a minute, so that the wait is not over at once"""
    w.set(limit=2); time.sleep((75 - time.time() % 60) % 60); a = [curl(w, f"-si {U}/v1/messages {J(dict(question='What colour is the sky?'))}") for _ in range(3)]
    time.sleep(61 - time.time() % 60); w.set(limit=2); time.sleep((75 - time.time() % 60) % 60); return dict(three=a, patient=py(w, 'three_questions', timeout=150))
def changes(w):
    out = []
    for c, code in (('', 0), ('more', 0), ('rename', 1), ('text', 1), ('hundredths', 0), ('required', 1)):
        w.set(change=c); a = curl(w, f"-s {U}/v1/credits {J(dict(amount=20))}"); w.set(change=c); out.append(dict(change=c, answer=a['out'], program=py(w, 'program', code)))
    w.set(); note = curl(w, f"-s {U}/v1/credits {J(dict(amount=20, note='for March'))}"); w.set(); v = [curl(w, f"-s {U}/{x}/credits {J(dict(amount=20))}") for x in ('v1', 'v2')]
    w.model(first_ms=2500); w.set(change='waiting'); strict = py(w, 'job_strict', 1); w.set(change='waiting'); careful = py(w, 'job'); w.model(); return dict(runs=out, note=note, versions=v, strict=strict, careful=careful)
def description(w): w.set(); return dict(check=py(w, 'check_first'), thin=py(w, 'thin'))
RUNS = [puzzle, five, names, key, twice, with_key, errors, pages, slow, failed, limit, changes, description]
if __name__ == '__main__':
    with World11() as w:
        for f in RUNS:
            if len(sys.argv) > 1 and f.__name__ not in sys.argv[1:]: continue
            r = f(w); json.dump(r, open(f'/out/{f.__name__}.json', 'w'), indent=1); print('==', f.__name__); print(json.dumps(r, indent=1).replace('\\n', '\n').replace('\\"', '"')[:int(os.environ.get('LONG', 100000))], flush=True)
