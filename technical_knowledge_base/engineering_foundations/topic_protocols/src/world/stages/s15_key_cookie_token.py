"""Lesson 15: three ways to say who you are: an API key, a cookie, a signed token. Which one needs a look into the app's memory, and what happens after logging out."""
from netw import *
if __name__ == '__main__':
    head(15, 'key, cookie, token')
    with World('front', 'app') as w:
        me = 'curl -s https://chat.test/v1/me'; w.show('laptop', "curl -si --http1.1 https://chat.test/v1/me")
        w.show('laptop', me + " -H 'x-api-key: demo-key-ana-not-real'"); w.show('laptop', me + " -H 'x-api-key: demo-key-ana-not-reel'")
        w.show('laptop', "curl -si --http1.1 -c /tmp/jar https://chat.test/login --json '{\"name\": \"ana\", \"password\": \"demo-password\"}'"); w.show('laptop', me + ' -b /tmp/jar')
        o = w.show('laptop', "curl -s -b /tmp/jar -X POST https://chat.test/v1/token -d '{\"seconds\": 3}'"); t = json.loads(o.out)['token']; import base64
        for name, part in zip(('header', 'content', 'signature'), t.split('.')): print(f'  {name:<10}', base64.urlsafe_b64decode(part + '==').decode() if name != 'signature' else f'{len(base64.urlsafe_b64decode(part + "=="))} bytes')
        with_t = lambda x: me + f" -H 'Authorization: Bearer {x}'"; w.show('laptop', with_t(t), label=me + ' -H "Authorization: Bearer $TOKEN"')
        h, c, s = t.split('.'); forged = json.loads(base64.urlsafe_b64decode(c + '==')); forged['sub'] = 'ben'; f = base64.urlsafe_b64encode(json.dumps(forged).encode()).rstrip(b'=').decode()
        w.show('laptop', with_t(f'{h}.{f}.{s}'), label=me + ' -H "Authorization: Bearer $CHANGED"     (the content now says ben, the old signature)')
        print('-- logged out: the cookie is worth nothing, the token still works until its time is over'); w.run('laptop', 'curl -s -b /tmp/jar -X POST https://chat.test/logout'); w.show('laptop', me + ' -b /tmp/jar'); w.show('laptop', with_t(t), label=me + ' -H "Authorization: Bearer $TOKEN"')
        time.sleep(3); print('-- three seconds later'); w.show('laptop', with_t(t), label=me + ' -H "Authorization: Bearer $TOKEN"')
