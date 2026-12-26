"""Lesson 16: the chat app may read Ana's calendar, without her password: OAuth with PKCE from start to end, every message. The browser is played by curl."""
import base64, hashlib
from urllib.parse import parse_qsl, urlsplit
from netw import *
def params(url): return dict(parse_qsl(urlsplit(url).query))
def visit(w, url, extra=''):
    o = w.run('laptop', f"curl -si --http1.1 -b /tmp/j -c /tmp/j {extra} '{url}'"); h, _, b = o.out.replace('\r\n', '\n').partition('\n\n'); loc = next((l.split(' ', 1)[1] for l in h.splitlines() if l.lower().startswith('location')), None); return h.splitlines()[0], loc, b.strip()
def allow(w, url, choice='allow'): return visit(w, url, f"--data-urlencode name=ana --data-urlencode password=demo-password -d choice={choice}")
if __name__ == '__main__':
    head(16, 'OAuth with PKCE')
    with World('front', 'app', 'login', 'calendar') as w:
        P = lambda d: [print(f'       {k} = {v}') for k, v in d.items()]
        st, loc, _ = visit(w, 'https://chat.test/connect-calendar'); print('1. browser -> chat.test /connect-calendar:', st, '\n   sent on to', loc.split('?')[0]); P(params(loc)); ch = params(loc)['code_challenge']
        st, _, page = visit(w, loc); print('2. browser -> login.test /authorize:', st); print('   ' + page.replace('\n', '\n   '))
        st, back, _ = allow(w, loc); print('3. browser -> login.test, name, password, Allow:', st, '\n   sent back to', back.split('?')[0]); P(params(back))
        st, _, b = visit(w, back); L = w.log('app').splitlines(); g = lambda s: next(l[len(s) + 1:] for l in L if l.startswith(s))
        print('4. chat.test -> login.test /token (not through the browser)'); P(json.loads(g('token request'))); v = g('verifier'); print('   login.test checks: the fingerprint of the verifier is the challenge of step 1:', base64.urlsafe_b64encode(hashlib.sha256(v.encode()).digest()).rstrip(b'=').decode() == ch)
        a = json.loads(g('token answer')[4:]); print('   answer:'); P({k: (x[:40] + '...' if len(str(x)) > 60 else x) for k, x in a.items()}); print('   inside the access token:'); P(json.loads(base64.urlsafe_b64decode(a['access_token'].split('.')[1] + '==')))
        print('5. chat.test -> calendar.test /events with the access token:', g('calendar answer')); print('6. chat.test -> browser:', st, b)
        T = a['access_token']; print('\n-- what else can be tried'); w.show('app', f"curl -s -X POST https://calendar.test/events -d x -H 'Authorization: Bearer {T}'", label='curl -X POST https://calendar.test/events -H "Authorization: Bearer $TOKEN"     (write, with a token that may read)')
        tok = f"curl -s https://login.test/token -u chat-app:demo-client-secret-not-real -d grant_type=authorization_code -d redirect_uri=https://chat.test/callback -d code={params(back)['code']} -d code_verifier={v}"; w.show('app', tok, label='the same code a second time')
        st, loc, _ = visit(w, 'https://chat.test/connect-calendar'); _, back, _ = allow(w, loc); w.show('app', tok.replace(tok.split(' code=')[1].split()[0], params(back)['code']), label='a stolen code, without the right verifier')
        st, loc, _ = visit(w, 'https://chat.test/connect-calendar'); _, back, _ = allow(w, loc, 'refuse'); print('Ana refuses:', params(back), visit(w, back)[::2])
        print('a changed return address:', visit(w, loc.replace('chat.test%2Fcallback', 'evil.test%2Fcallback'))[::2])
