"""The chat service of lesson 15: the world's app.py with a few more paths. usage: python service.py [port] [trusting] [origin]
GET    /v1/chats/<n>        a chat of the person who asks. Somebody else's chat and a chat that does not exist get the same 404
GET    /v1/everybodys-bill  only for the operator: 403 for Ana
POST   /v1/buy              buys credits, also from an old web form (amount=500)
DELETE /v1/keys             revokes the API keys of the person who asks
An API key is also accepted in the query, ?key=.., as some older services do: the lesson shows why that is a bad idea."""
import json, sys
from urllib.parse import parse_qs
import app
OWNER = {1: ('ana', 'About the sky'), 2: ('ben', 'A present for Ana')}


class Service(app.App):
    origin = False                                        # True: a purchase whose proof is a cookie must come from the service's own page
    trusting = False                                      # True: believes the header X-User, as if only the front proxy could set it

    def person(s):
        if s.trusting and s.headers.get('X-User'): return s.headers['X-User']
        name, how = app.who(s.headers)
        if not name: s.error(401, 'not_logged_in', how if ' ' in how and how != 'API key' else f'this {how} is not known', WWW_Authenticate='Bearer')
        return name

    def do_GET(s):
        path, _, query = s.path.partition('?'); key = parse_qs(query).get('key')
        if key: s.headers['x-api-key'] = key[0]
        if path.startswith('/v1/chats/'):
            name = s.person(); n = int(path.split('/')[3])
            if name: s.reply(200, {'title': OWNER[n][1]}) if n in OWNER and OWNER[n][0] == name else s.error(404, 'not_found', f'no chat {n}')
        elif path == '/v1/everybodys-bill':
            name = s.person()
            if name: s.error(403, 'not_allowed', f'{name} may not see this')
        elif path == '/v1/me' and s.trusting and s.headers.get('X-User'): s.reply(200, {'name': s.headers['X-User'], 'known by': 'the header X-User'})
        else: super().do_GET()

    def do_POST(s):
        if s.path != '/v1/buy': return super().do_POST()
        amount = parse_qs(s.rfile.read(int(s.headers['Content-Length'])).decode())['amount'][0]; name = s.person()
        if name and s.origin and app.who(s.headers)[1] == 'cookie' and s.headers.get('Origin') != 'https://chat.test': s.error(403, 'foreign_page', 'this request does not come from our own page')
        elif name: s.reply(200, {'bought': int(amount), 'for': name})

    def do_DELETE(s):
        name = s.person()
        if name:
            for k in [k for k, v in app.API_KEYS.items() if v == name]: del app.API_KEYS[k]
            s.reply(204)


if __name__ == '__main__':
    Service.trusting, Service.origin = 'trusting' in sys.argv, 'origin' in sys.argv
    app.ThreadingHTTPServer(('0.0.0.0', int(sys.argv[1]) if sys.argv[1:] else 8000), Service).serve_forever()
