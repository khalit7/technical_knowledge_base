"""The calendar of lesson 16, https://calendar.test: the world's, with a calendar for Ana and one for Ben, deleting, and a door for name and password (Basic) beside the one for access tokens."""
import base64, json
import jwt
from check_token import check
from small_server import Small, run
ME = 'https://calendar.test'
events = {'ana': {1: '10:00 look at the sky', 2: '14:00 doctor'}, 'ben': {1: '09:00 fishing'}}


class Calendar(Small):
    def who(s, right):
        kind, _, x = s.headers.get('Authorization', '').partition(' ')
        if kind == 'Basic':
            name, _, word = base64.b64decode(x).decode().partition(':')
            if json.load(open('/run/world/state/people.json')).get(name) == word: return name                      # with the password, everything is allowed
            s.reply(401, {'error': 'name or password is wrong'}, WWW_Authenticate='Basic'); return
        if kind != 'Bearer': s.reply(401, {'error': 'no access token'}, WWW_Authenticate='Bearer'); return
        try: t = check(x, ME)
        except jwt.PyJWTError as e: s.reply(401, {'error': f'{type(e).__name__}: {e}'}, WWW_Authenticate='Bearer error="invalid_token"'); return
        if right not in t['scope'].split(): s.reply(403, {'error': f'this needs {right}, the token has {t["scope"]}'}, WWW_Authenticate=f'Bearer error="insufficient_scope", scope="{right}"'); return
        return t['sub']
    def do_GET(s):
        n = s.who('calendar.read')
        if n: s.reply(200, {'person': n, 'events': list(events[n].values())})
    def do_POST(s):
        x = s.raw(); n = s.who('calendar.write')
        if n: events[n][max(events[n], default=0) + 1] = x.decode(); s.reply(201, {'written': x.decode()})
    def do_DELETE(s):
        n = s.who('calendar.write'); k = int(s.path.split('/')[2])
        if n: s.reply(200, {'deleted': events[n].pop(k, None)})


if __name__ == '__main__': run('calendar.test', Calendar)
