"""The calendar, https://calendar.test: somebody else's service that holds the person's data. GET /events needs the right calendar.read, POST /events calendar.write."""
import jwt
from check_token import check
from small_server import Small, run
ME, events = 'https://calendar.test', [{'at': '2026-12-28 10:00', 'what': 'look at the sky'}]


class Calendar(Small):
    def allowed(s, right):
        a = s.headers.get('Authorization', '')
        if not a.startswith('Bearer '): s.reply(401, {'error': 'no access token'}, WWW_Authenticate='Bearer'); return
        try: t = check(a[7:], ME)
        except jwt.PyJWTError as e: s.reply(401, {'error': f'{type(e).__name__}: {e}'}, WWW_Authenticate='Bearer error="invalid_token"'); return
        if right not in t['scope'].split(): s.reply(403, {'error': f'this token may not do that: it needs {right}, it has {t["scope"]}'}, WWW_Authenticate=f'Bearer error="insufficient_scope", scope="{right}"'); return
        return t
    def do_GET(s):
        if s.path != '/events': return s.reply(404, {'error': 'not found'})
        t = s.allowed('calendar.read')
        if t: s.reply(200, {'person': t['sub'], 'events': events})
    def do_POST(s):
        s.raw(); t = s.allowed('calendar.write')
        if t: s.reply(201, {'ok': True})


if __name__ == '__main__': run('calendar.test', Calendar)
