"""The live box: seventeen tokens at the tool server of the lesson (audience checked, scope tools.use). Made with the login server's own key, one thing or several changed. Writes out/box.json."""
import itertools, jwt
from world18 import *
with World18(audience=True, scope='tools.use') as w:
    R = {'none': post(w, 'tools/list')}; key = open(ST + '/login.key').read(); good = token(w); base = unpack(good.split('.')[1]); post(w, 'tools/list', TOKEN=good)
    for aud, end, scope, sig in itertools.product(('tools', 'calendar'), ('later', 'over'), ('use', 'read'), ('right', 'changed')):
        t = jwt.encode({**base, 'aud': {'tools': TOOLS, 'calendar': CAL}[aud], 'exp': int(time.time()) + (300 if end == 'later' else -60), 'scope': {'use': 'tools.use', 'read': 'calendar.read'}[scope]}, key, 'ES256', {'typ': 'at+jwt', 'kid': 'login-1'})
        if sig == 'changed': h, b, s = t.split('.'); t = '.'.join((h, b, ('A' if s[0] != 'A' else 'B') + s[1:]))
        n = len(w.said()); r = post(w, 'tools/list', TOKEN=t); time.sleep(.1); R[' '.join((aud, end, scope, sig))] = dict(r, said=w.said()[n:])
    R['plain good'] = post(w, 'tools/list', TOKEN=good)
json.dump(R, open('/out/box.json', 'w'), indent=1)
for k, r in R.items(): print(k, '|', r['out'].split('\n')[0], '|', next((l for l in r['out'].split('\n') if l.startswith('www-')), ''), '|', r.get('said'))
