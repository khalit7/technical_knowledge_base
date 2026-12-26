"""The tool server: one tool, look_at_sky, offered over MCP with the official Python SDK.  python tools_server.py stdio | http | http-login
stdio: started by the program that uses it, speaks over standard input and output. http: https://tools.test/mcp. http-login: the same, only with an access token from login.test."""
import json, sys
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError                # its text reaches the model; any other exception is answered with a general sentence
from mcp.server.auth.provider import AccessToken
from mcp.server.auth.settings import AuthSettings
from mcp.server.transport_security import TransportSecuritySettings
MODE, ME = sys.argv[1], 'https://tools.test/mcp'


class Verifier:
    async def verify_token(self, token):
        import jwt; from check_token import ISSUER, check
        try: c = check(token, ME)                                    # signature, issuer, for whom, until when
        except jwt.PyJWTError as e: print('token refused:', type(e).__name__, e, file=sys.stderr, flush=True); return None
        return AccessToken(token=token, client_id=c['client_id'], scopes=c['scope'].split(), expires_at=c['exp'], resource=c['aud'], subject=c['sub'], claims={'iss': c['iss']})


login = dict(token_verifier=Verifier(), auth=AuthSettings(issuer_url='https://login.test', resource_server_url=ME, required_scopes=['tools.use'], validate_token_resource=True)) if MODE == 'http-login' else {}
mcp = MCPServer('sky-tools', version='1.0.0', log_level='ERROR', **login)


@mcp.tool()
def look_at_sky(city: str) -> str:
    """Look at the sky above a city and say its colour."""
    if city.lower() not in ('berlin', 'cairo'): raise ToolError(f'no camera in {city}; there is one in Berlin and one in Cairo')
    return 'grey' if city.lower() == 'berlin' else 'blue'


class Tap:
    """writes every message, both ways, to the log"""
    def __init__(s, app): s.app = app
    async def __call__(s, scope, receive, send):
        if scope['type'] != 'http': return await s.app(scope, receive, send)
        h = {k.decode(): v.decode() for k, v in scope['headers']}; body, out, status = [], [], [0, {}]
        async def r(): m = await receive(); body.append(m.get('body', b'')); return m
        async def w(m):
            if m['type'] == 'http.response.start': status[:] = m['status'], {k.decode(): v.decode() for k, v in m['headers']}
            else: out.append(m.get('body', b''))
            await send(m)
        await s.app(scope, r, w)
        print('TAP ' + json.dumps({'request': f'{scope["method"]} {scope["path"]}', 'headers': {k: v for k, v in h.items() if k.startswith('mcp') or k in ('accept', 'content-type')}, 'body': b''.join(body).decode(), 'status': status[0], 'answer headers': {k: v for k, v in status[1].items() if k in ('content-type', 'www-authenticate') or k.startswith('mcp')}, 'answer': b''.join(out).decode()}), flush=True)


if __name__ == '__main__':
    if MODE == 'stdio': mcp.run('stdio')
    else:
        import uvicorn
        app = mcp.streamable_http_app(host='0.0.0.0', transport_security=TransportSecuritySettings(allowed_hosts=['tools.test'], allowed_origins=['https://tools.test']))
        uvicorn.run(Tap(app), host='0.0.0.0', port=443, log_level='error', ssl_certfile='/run/world/pki/tools.test.pem', ssl_keyfile='/run/world/pki/tools.test.key')
