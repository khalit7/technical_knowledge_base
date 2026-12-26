"""The painter on painter.test in the course's world: python serve_world.py [pace] [login | open | first]. open: the page for the yes asks for no password; first: the painter of asks_first.py; login: every request needs one of two made-up access tokens."""
import sys
import uvicorn
from starlette.authentication import AuthCredentials, AuthenticationBackend, AuthenticationError, SimpleUser
from starlette.middleware.authentication import AuthenticationMiddleware
from starlette.responses import JSONResponse
import painter
WHO = {'Bearer demo-ana': 'ana', 'Bearer demo-ben': 'ben'}


class Tokens(AuthenticationBackend):
    async def authenticate(self, conn):
        if conn.url.path.startswith('/.well-known/'): return
        who = WHO.get(conn.headers.get('authorization'))
        if not who: raise AuthenticationError('log in first')
        return AuthCredentials(['authenticated']), SimpleUser(who)


painter.PACE = float(sys.argv[1]) if len(sys.argv) > 1 else painter.PACE
if 'open' in sys.argv: painter.PASSWORD = ''
if 'first' in sys.argv: import asks_first
app = painter.make_app('https://painter.test')
if 'login' in sys.argv: app = AuthenticationMiddleware(app, backend=Tokens(), on_error=lambda c, e: JSONResponse({'error': str(e)}, 401, {'WWW-Authenticate': 'Bearer'}))
uvicorn.run(app, host='0.0.0.0', port=443, log_level='error', ssl_certfile='/run/world/pki/painter.test.pem', ssl_keyfile='/run/world/pki/painter.test.key')
