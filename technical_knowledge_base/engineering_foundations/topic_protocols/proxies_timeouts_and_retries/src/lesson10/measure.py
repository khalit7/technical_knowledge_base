"""Every run of lesson 10. In the world's container (see run.sh beside this file):  python measure.py [names]  prints what the page shows and writes /out/<name>.json"""
import statistics, threading
from world10 import *
RUNS = {}
def run(f): RUNS[f.__name__] = f; return f
AFTER = r"""-w '\nstatus %{http_code} after %{time_total} s\n'"""
def show(w, cmd, timeout=400, c='laptop'):
    t = time.time(); o = w.show(c, cmd, timeout=timeout); return dict(cmd=cmd if isinstance(cmd, str) else ' '.join(cmd), out=str(o), code=o.code, ms=round(o.ms, 1), t0=t)
def ask(body=BODY, o='-sS', url='http://chat.test/v1/messages'): return f"curl {o} {AFTER} {url} --json '{body}'"
def seen(w, o, wait=.5):
    time.sleep(wait); o.update(w.logs(o['t0'])); print('\n'.join(f'   {t:7.2f}  {x}' for t, x in o['programs']), *o['front'][-6:], *o['front_errors'][-3:], sep='\n'); return o
LONG = dict(first_ms=1000, gap_ms=1000, pieces=WORDS)          # 90 words, one each second


@run
def puzzle():
    """90 seconds of work behind the proxy's 60; the program would wait 600; then who goes on working"""
    with World10() as w: w.model(**LONG); o = show(w, ask(o='-sS -m 600')); return dict(asked=seen(w, o, 33))
@run
def three_times():
    """the same question from a program that repeats like the LLM libraries"""
    with World10() as w: w.model(**LONG); o = show(w, [PY, H + '/as_library.py', '600']); return dict(asked=seen(w, o, 33))
@run
def speakers():
    """the same question, five errors, each from another cause"""
    out = {}
    def one(k, f, **front):
        with World10(**front) as w: f(w); out[k] = seen(w, show(w, ask('{"question":"What colour is the sky?"}', '-sS -i')))
    one('good', lambda w: None); one('bug', lambda w: w.app10(fault='bug')); one('full', lambda w: w.app10(refuse=[503, 5, 9])); one('off', lambda w: w.stop('app')); one('model fails', lambda w: w.model(fail=True)); one('late', lambda w: w.model(first_ms=5000), read_timeout=3); one('dies', lambda w: w.app10(fault='dies'))
    return out
@run
def clocks():
    """the proxy waits 3 s: for what? and curl's own limits"""
    out, sky = {}, '{"question":"What colour is the sky?"}'; st = sky.replace('?"', '?","stream":true')
    with World10(read_timeout=3) as w:
        w.run('laptop', 'dig chat.test')
        w.model(first_ms=5000); out['silent 5'] = seen(w, show(w, ask(sky)))
        w.model(first_ms=2000, gap_ms=2000); out['drip 2'] = seen(w, show(w, ask(st, '-sSN'))); out['drip 2, curl 5'] = seen(w, show(w, ask(st, '-sSN -m 5')))
        out['collected'] = seen(w, show(w, ask(sky)))
        w.model(first_ms=2000, gap_ms=4000); out['drip 4'] = seen(w, show(w, ask(st, '-sSN')))
        w.model(first_ms=5000); out['keepalive'] = seen(w, show(w, ask(sky, '-sS --keepalive-time 1')))
        w.model(first_ms=2000, gap_ms=2000); out['httpx 3'] = show(w, [PY, '-c', "import httpx,time\nt=time.time()\nwith httpx.stream('POST','http://chat.test/v1/messages',json={'question':'x','stream':True},timeout=3) as r: n=sum(l.startswith('data: {\"text') for l in r.iter_lines())\nprint(r.status_code, n, 'pieces after', round(time.time()-t,1), 's')"])
    return out
def sits(name, *cases):
    """[label, app's limit, proxy's limit, Ana's, model, body]: one stated case, and what each station sits through"""
    out = {}
    for label, app, front, ana, model, body in cases:
        with World10(read_timeout=front) as w: w.app10(model_limit=app); w.model(**dict(LONG, **model)); out[label] = seen(w, show(w, ask(body, f'-sSNi -m {ana}')), 1)
    return out
@run
def case():
    """90 words, one a second, held back to the end; healthy, and with a model that goes silent after word 80"""
    return sits('case', ['healthy', 10, 120, 150, {}, BODY], ['stops', 10, 120, 150, dict(halt=80), BODY], ['stops, app 300', 300, 120, 150, dict(halt=80), BODY])
@run
def moved():
    """the two variations: 40 s of thinking first; each word at once behind the usual 60 s"""
    T = dict(first_ms=41_000)
    return sits('moved', ['thinks', 50, 200, 240, T, BODY], ['thinks, stops', 50, 200, 240, dict(T, halt=89), BODY], ['stream, stops', 10, 60, 150, dict(halt=80), STREAM])
@run
def careful():
    """an app that looks whether somebody is still waiting; hung up on by the proxy and by the program"""
    out = {}
    with World10() as w: w.app10(careful=True); w.model(**LONG); out['proxy'] = seen(w, show(w, ask(o='-sS -m 600')), 5); out['program 30'] = seen(w, show(w, ask(o='-sS -m 30')), 5)
    return out
@run
def words():
    """the same 90 seconds, word by word; and a model that is silent for 90 s first, without and with signs of life"""
    out = {}
    with World10() as w:
        w.model(**LONG); out['stream'] = seen(w, show(w, ask(STREAM, '-sSN -m 600')))
        w.model(first_ms=90_000); out['silent'] = seen(w, show(w, ask(STREAM, '-sSN -m 600')), 1); w.app10(signs=15); out['signs'] = seen(w, show(w, ask(STREAM, '-sSN -m 600')))
    return out
@run
def job():
    """hand in, ask every 10 seconds"""
    with World10() as w:
        w.model(**LONG); out = dict(hand_in=show(w, ask(url='http://chat.test/v1/jobs', o='-sS')), asks=[])
        for i in range(12):
            time.sleep(max(0, out['hand_in']['t0'] + 10 * (i + 1) - time.time())); a = show(w, 'curl -sS http://chat.test/v1/jobs/1'); a['at'] = round(a['t0'] - out['hand_in']['t0'], 1); out['asks'].append(a)
            if '"done"' in a['out']: break
        return out
@run
def twice():
    """the same 502 with nothing done and with everything done"""
    with World10() as w:
        a = show(w, ask('{"question":"What colour is the sky?"}')); w.stop('app'); b = show(w, ask('{"question":"What colour is the sky?"}')); w.start_app(); w.app10(fault='dies'); c = show(w, ask('{"question":"What colour is the sky?"}')); w.app10(); d = show(w, ask('{"question":"What colour is the sky?"}')); return dict(before=a, off=b, dies=c, after=seen(w, d))
@run
def patient():
    """the service is away for 6 s; then a 429 with Retry-After"""
    out = {}
    with World10() as w:
        for i in range(4): w.stop('app'); threading.Timer(6, w.start_app).start(); out[f'away {i + 1}'] = show(w, [PY, H + '/patient.py']); time.sleep(6)
    with World10() as w:
        w.app10(refuse=[429, 3, 2]); out['later'] = show(w, ask('{"question":"What colour is the sky?"}', '-sS -i'))
        w.app10(refuse=[429, 3, 1]); w.stop('app'); w.start_app(); out['obeys'] = show(w, [PY, H + '/patient.py']); w.app10(refuse=[429, 3600, 9]); w.stop('app'); w.start_app(); out['an hour'] = show(w, [PY, H + '/patient.py'])
        w.app10(); out['curl retry'] = None; w.stop('app'); threading.Timer(4, w.start_app).start(); out['curl retry'] = show(w, "curl -sS --retry 5 -w '\\nstatus %{http_code} after %{time_total} s\\n' http://chat.test/v1/chats/1")
    return out
@run
def first():
    """when does the status of a streamed answer leave? the proxy waits 3 s; pieces at 2 s and then every 4 s; and the line that the proxy adds for the app"""
    out = {}
    with World10(read_timeout=3) as w:
        w.model(first_ms=2000, gap_ms=4000); out['times'] = []
        for _ in range(5): out['times'].append(show(w, "curl -sSN -w '\\nstatus %{http_code}, first byte after %{time_starttransfer} s, end after %{time_total} s\\n' http://chat.test/v1/messages --json '{\"question\":\"What colour is the sky?\",\"stream\":true}'"))
        w.stop('app'); p = w.spawn('app', 'nc -l -p 8000'); time.sleep(.5); show(w, 'curl -sS -m 1 http://chat.test/v1/chats/1'); p.kill(); out['at the app'] = p.communicate()[0]; print(out['at the app'])
    return out
@run
def two():
    """the front proxy's two connections while Ana waits; what the app is told; and what a proxy does with signs of life of the connection"""
    out = {}
    with World10() as w:
        w.model(first_ms=3000); p = w.spawn('laptop', f"curl -sS http://chat.test/v1/messages --json '{BODY}'"); time.sleep(1); out['ss'] = show(w, 'ss -tn', c='front'); out['laptop'] = show(w, 'ss -tn'); out['app'] = show(w, 'ss -tn', c='app'); print(p.communicate()[0])
    return out
@run
def nine():
    """two layers of three tries"""
    with World10() as w: w.app10(fault='bug'); o = seen(w, show(w, [PY, H + '/nine.py'])); o['count'] = len(o['front']); print(o['count']); return dict(asked=o)
@run
def crowd():
    """100 programs, room for 10 at a time"""
    out = {}
    for how in ('exact', 'full', 'half', 'library'):
        out[how] = []
        for seed in range(1, 6):
            with World10() as w:
                w.app10(room=10); r = json.loads(w.run('laptop', [PY, H + '/crowd.py', how, '5', str(seed)], timeout=120).out); out[how].append(r); print(how, seed, r['served'], r['questions'], r['last'], flush=True)
    return out


if __name__ == '__main__':
    for n in sys.argv[1:] or RUNS:
        print(f'\n######## {n}: {RUNS[n].__doc__}', flush=True); json.dump(RUNS[n](), open(f'/out/{n}.json', 'w'), indent=0)
