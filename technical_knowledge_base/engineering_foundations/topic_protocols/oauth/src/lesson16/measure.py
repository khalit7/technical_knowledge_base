"""Every run that the lesson quotes. sh lesson16/run.sh [names]: writes out/<name>.json and prints it. The run `life` takes ten minutes, because its 300 seconds are real."""
import json, re, shlex
from urllib.parse import parse_qsl, urlsplit
from world16 import *
C, L, K = 'https://chat.test', 'https://login.test', 'https://calendar.test'; WORD = {'ana': 'demo-login-word', 'ben': 'demo-login-word-2'}; CHATWORD = {'ana': 'demo-password', 'ben': 'demo-password-2'}      # her account at login.test, and her other one at the chat service
def ask(w, cmd, who='laptop', **env):
    """runs one curl; the page prints cmd, long values stand in variables of the shell"""
    o = w.run(who, 'cd /tmp; ' + ''.join(f'{k}={shlex.quote(v)}; ' for k, v in env.items()) + re.sub(r'\bcurl ', 'curl --http1.1 ', cmd)); return dict(cmd=cmd, out=o.out.replace('\r', ''), err=o.err, code=o.code)
params = lambda u: dict(parse_qsl(urlsplit(u).query)); js = lambda r: json.loads(r['out'].split('\n\n', 1)[-1])
def head(r, name): return next((l.split(' ', 1)[1] for l in r['out'].split('\n') if l.lower().startswith(name + ':')), None)
def visit(w, url, jar, more=''): r = ask(w, f"curl -si -b {jar} -c {jar} {more} '{url}'"); return dict(r, to=head(r, 'location'), status=r['out'].split('\n')[0])
def chat(w, who): j = who + '.jar'; w.run('laptop', f'rm -f /tmp/{j}'); visit(w, C + '/login', j, "--json '" + json.dumps(dict(name=who, password=CHATWORD[who])) + "'"); return j
def allow(w, url, jar, who='ana', choice='allow'): return visit(w, url, jar, f'-d name={who} -d password={WORD[who]} -d choice={choice}')
def lines(w, name, start): return [l[len(start) + 1:] for l in w.log(name).splitlines() if l.startswith(start)]
def connect(w, jar, who='ana'): a = visit(w, C + '/connect-calendar', jar); b = visit(w, a['to'], jar); return a, b, allow(w, a['to'], jar, who)
def raw(w, scope='calendar.read', resource=K, client='laptop-agent', back='http://127.0.0.1:9999/callback', who='ana', pkce=True, secret='', **more):
    """the way by hand, without an app: gives the answer of /token, the code and the verifier"""
    import hashlib, secrets; v = secrets.token_urlsafe(32); q = {'response_type': 'code', 'client_id': client, 'redirect_uri': back, 'scope': scope, **({'resource': resource} if resource else {}), 'state': 's', **more, **({'code_challenge': base64.urlsafe_b64encode(hashlib.sha256(v.encode()).digest()).decode().rstrip('='), 'code_challenge_method': 'S256'} if pkce else {})}
    from urllib.parse import urlencode; b = allow(w, L + '/authorize?' + urlencode(q), 'x.jar', who); code = params(b['to']).get('code')
    return code, v, lambda **o: ask(w, f"curl -s {L}/token {secret} -d grant_type=authorization_code -d client_id={client} -d code=$CODE" + (' -d code_verifier=$VERIFIER' if pkce else ''), **dict(dict(CODE=code, VERIFIER=v), **o))

def password(w):
    """the simple way: the app has Ana's password; then the same three wishes with an access token"""
    u = '-u ana:demo-login-word'; r = [ask(w, f'curl -s {K}/events {u}'), ask(w, f'curl -s -X DELETE {K}/events/2 {u}'), ask(w, f'curl -s {L}/password -d name=ana -d password=demo-login-word -d new=mine-now'), ask(w, f'curl -s {K}/events {u}')]; w.reset()
    t = js(raw(w)[2]())['access_token']; b = '-H "Authorization: Bearer $TOKEN"'; return dict(password=r, token=[ask(w, f'curl -s {K}/events {b}', TOKEN=t), ask(w, f'curl -si -X DELETE {K}/events/1 {b}', TOKEN=t), ask(w, f'curl -s {L}/password -d name=ana -d password=$TOKEN -d new=mine-now', TOKEN=t)])
def flow(w):
    """every message from the button to the calendar, and who saw which secret"""
    j = chat(w, 'ana'); n = len(lines(w, 'app', 'token request')); a, b, c = connect(w, j); d = visit(w, c['to'], j); q = json.loads(lines(w, 'app', 'token request')[n]); s = json.loads(lines(w, 'app', 'token answer')[n][4:]); t = s['access_token']
    log = [l for l in open(RUN + '/log/nginx_access.log').read().splitlines() if 'callback' in l][-1]; secret = dict(password='demo-login-word', client_secret='demo-client-secret-not-real', code=params(c['to'])['code'], verifier=q['code_verifier'], access_token=t, refresh_token=s['refresh_token'])
    got = '\n'.join(x['out'] for x in (a, b, c, d)) + '\n'.join([C + '/connect-calendar', a['to'], c['to']]); chatlog = open(RUN + '/log/received.log', errors='replace').read() + w.log('app') + open(RUN + '/log/nginx_access.log').read(); assert 'demo-password' in chatlog      # all that the app received (its bytes), wrote, and its proxy wrote; the chat service's own password proves that the search finds one
    return dict(steps=[a, b, c, d], asked=params(a['to']), back=params(c['to']), request=q, answer=s, header=unpack(t.split('.')[0]), content=unpack(t.split('.')[1]), log=log, browser_got={k: v in got for k, v in secret.items()}, app_got={k: v in chatlog for k, v in secret.items()}, keys=ask(w, f'curl -s {L}/keys'),
                write=ask(w, f'curl -si -X POST {K}/events -d "17:00 a surprise" -H "Authorization: Bearer $TOKEN"', TOKEN=t), chat=ask(w, f'curl -s {C}/v1/me -H "Authorization: Bearer $TOKEN"', TOKEN=t))
def refuse(w):
    """Ana says no; a changed return address; a right that does not exist"""
    j = chat(w, 'ana'); a = visit(w, C + '/connect-calendar', j); n = allow(w, a['to'], j, choice='refuse'); r = dict(no=n, app=visit(w, n['to'], j)); a = visit(w, C + '/connect-calendar', j)['to']
    r['address'] = visit(w, a.replace('chat.test%2Fcallback', 'prize.test%2Fcallback'), j); r['scope'] = visit(w, a.replace('scope=calendar.read', 'scope=calendar.everything'), j); return r
def stolen(w):
    """an app without a secret: Ben has the code first. Without and with PKCE; then the right agent"""
    w.login(pkce=False); code, v, x = raw(w, pkce=False); a = x(); e = ask(w, f'curl -s {K}/events -H "Authorization: Bearer $TOKEN"', TOKEN=js(a)['access_token']); w.login(); code, v, x = raw(w); ben = ask(w, f'curl -s {L}/token -d grant_type=authorization_code -d client_id=laptop-agent -d code=$CODE -d code_verifier=a-guess', CODE=code); return dict(without=[a, e], with_pkce=ben, agent=x(), verifier=v, again=x())
def injected(w):
    """an app with a secret: Ben puts Ana's code into his own visit"""
    R = {}
    for p in (False, True):
        w.login(pkce=False); w.app(pkce=p); ana, ben = chat(w, 'ana'), chat(w, 'ben'); code = params(connect(w, ana)[2]['to'])['code']; own = params(visit(w, C + '/connect-calendar', ben)['to'])['state']
        R['with' if p else 'without'] = visit(w, f'{C}/callback?state={own}&iss=https%3A%2F%2Flogin.test&code={code}', ben)
    w.login(); w.app(); return R
def state(w):
    """Ben starts, allows with his own account, and lets Ana's browser finish"""
    R = {}
    for careful in (True, False):               # the careful one first: the careless one leaves a connection behind
        w.app(state=careful); ana, ben = chat(w, 'ana'), chat(w, 'ben'); link = connect(w, ben, 'ben')[2]['to']; R['careful' if careful else 'careless'] = [visit(w, link, ana), visit(w, C + '/calendar', ana)]
    w.app(); return R
def agent_run(w, text):
    f = ST + '/agent.py'; open(f, 'w').write(text); p = w.spawn('laptop', [PY, '-u', f]); url = p.stdout.readline().split('page opens: ')[1].strip(); u = url
    if 'prize.test' in url: u = visit(w, url, 'y.jar')['to']
    page = visit(w, u, 'y.jar'); b = allow(w, u, 'y.jar'); last = visit(w, b['to'], 'y.jar'); o, e = p.communicate(timeout=10); return dict(url=url, page=page, back=b['to'], last=last, out=o, err=e)
def agent(w):
    """the printed program; then the same program, which believes that prize.test is its login server: without and with the check of iss"""
    t = open(H + '/agent.py').read(); good = agent_run(w, t); bad = t.replace('LOGIN = "https://login.test"', 'LOGIN = "https://prize.test"'); check = 'if got.get("iss") != LOGIN:\n    raise SystemExit("another login server answered")\n'; assert check in bad
    a = agent_run(w, bad.replace(check, '')); crook = w.log('prize'); return dict(good=good, no_check=a, crook=crook, check=agent_run(w, bad), crook_after=w.log('prize')[len(crook):])
def refresh(w):
    """each refresh token once; then a second use; and a one-time code used twice"""
    code, v, x = raw(w); a = js(x()); f = lambda r: ask(w, f'curl -s {L}/token -d grant_type=refresh_token -d client_id=laptop-agent -d refresh_token=$REFRESH', REFRESH=r); b = f(a['refresh_token']); r = dict(first=a, second=b, reuse=f(a['refresh_token']), newest=f(js(b)['refresh_token']))
    code, v, x = raw(w); r['code'] = [x(), x()]; r['code_then'] = f(js(r['code'][0])['refresh_token']); return r
def life(w):
    """300 seconds, for real: when does the calendar refuse; what is left after Ana has removed the app"""
    j = chat(w, 'ana'); a, b, c = connect(w, j); visit(w, c['to'], j); T = [json.loads(lines(w, 'app', 'token answer')[-1][4:])]; t0 = unpack(T[0]['access_token'].split('.')[1])['iat']; R = []
    def at(s): time.sleep(max(0, t0 + s - time.time()))
    def note(what, r): R.append(dict(at=round(time.time() - t0, 1), what=what, cmd=r['cmd'], out=r['out']))
    direct = lambda n: ask(w, f'curl -s {K}/events -H "Authorization: Bearer $TOKEN"', TOKEN=T[n]['access_token'])
    at(1); note('first token', direct(0)); at(298); note('first token', direct(0)); at(301); note('first token', direct(0)); at(302); note('the app', ask(w, f'curl -s {C}/calendar -b {j}')); T.append(json.loads(lines(w, 'app', 'token answer')[-1][4:])); t1 = unpack(T[1]['access_token'].split('.')[1])['iat'] - t0
    at(330); note('Ana removes the app', ask(w, f'curl -s {L}/my-apps/remove -d name=ana -d password=demo-login-word -d app=chat-app')); at(332); note('second token', direct(1)); at(t1 + 298); note('second token', direct(1)); at(t1 + 301); note('second token', direct(1)); at(t1 + 303); note('the app', ask(w, f'curl -s {C}/calendar -b {j}')); return dict(rows=R, second_made_at=t1, log=lines(w, 'app', 'token answer')[-1])
def signin(w):
    """Sign in with login.test; then a token given to another app is shown as proof"""
    w.run('laptop', 'rm -f /tmp/new.jar'); a = visit(w, C + '/signin', 'new.jar'); p = visit(w, a['to'], 'new.jar'); b = allow(w, a['to'], 'new.jar'); c = visit(w, b['to'], 'new.jar'); s = json.loads(lines(w, 'app', 'token answer')[-1][4:]); i = s['id_token']; me = ask(w, f'curl -s {C}/v1/me -b new.jar')
    P = '-u party-app:demo-party-secret-not-real'; g = dict(client='party-app', back='https://party.test/callback', secret=P); party = js(raw(w, scope='calendar.read', **g)[2]()); pid = js(raw(w, scope='openid', resource=None, **g)[2]()); h = f'curl -s {C}/signin-with-token -d "token=$TOKEN"'; w.app(idtoken=False); r = dict(genuine_is_enough=ask(w, h, TOKEN=party['access_token'])); w.app()
    r.update(access=ask(w, h, TOKEN=party['access_token']), id_of_party=ask(w, h, TOKEN=pid['id_token']), id_of_chat=ask(w, h, TOKEN=i)); cal = ask(w, f'curl -s {K}/events -H "Authorization: Bearer $ID_TOKEN"', ID_TOKEN=i)
    return dict(steps=[a, p, b, c], asked=params(a['to']), me=me, header=unpack(i.split('.')[0]), content=unpack(i.split('.')[1]), access=unpack(s['access_token'].split('.')[1]), shown=r, at_calendar=cal, party=unpack(party['access_token'].split('.')[1]))
def kinds(w): return dict(out=w.run('laptop', f'{PY} {H}/kinds.py 2>&1').out)
def assertion(w): return dict(out=w.run('laptop', f'{PY} {H}/assertion.py 2>&1').out)
def fingerprint(w):
    """the check of the login server, by hand, with the verifier of the run `flow`"""
    f = json.load(open('/out/flow.json')); t = open(H + '/fingerprint.py').read().replace('THE_VERIFIER', f['request']['code_verifier']); open(ST + '/fingerprint.py', 'w').write(t); return dict(code=t, out=w.run('laptop', f'{PY} {ST}/fingerprint.py').out, sent=f['asked']['code_challenge'])
def nobody(w):
    """a program that logs in as itself; a display that shows a code"""
    a = ask(w, f"curl -s {L}/token -u nightly-backup:demo-backup-secret-not-real -d grant_type=client_credentials -d scope=chats.backup -d resource={C}"); d = ask(w, f'curl -s {L}/device_authorization -d client_id=kitchen-display -d scope=calendar.read -d resource={K}'); g = 'urn:ietf:params:oauth:grant-type:device_code'
    poll = lambda: ask(w, f'curl -s {L}/token -d client_id=kitchen-display -d grant_type={g} -d device_code=$DEVICE', DEVICE=js(d)['device_code']); x = poll(); f = f"-d name=ana -d password=demo-login-word -d code={js(d)['user_code']}"; page = ask(w, f'curl -s {L}/device {f}'); y = ask(w, f'curl -s {L}/device {f} -d choice=allow'); z = poll()
    return dict(program=a, content=unpack(js(a)['access_token'].split('.')[1]), device=d, before=x, page=page, allowed=y, after=z, device_content=unpack(js(z)['access_token'].split('.')[1]))

ALL = [password, flow, refuse, stolen, injected, state, agent, refresh, signin, kinds, assertion, fingerprint, nobody, life]
if __name__ == '__main__':
    todo = [f for f in ALL if f.__name__ in sys.argv[1:]] or ALL
    for f in todo:
        with World16() as w: r = f(w)
        json.dump(r, open(f'/out/{f.__name__}.json', 'w'), indent=1); print('==', f.__name__); print(short_tokens(json.dumps(r, indent=1)), flush=True)
