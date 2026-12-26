"""The tool server of lesson 18, https://tools.test/mcp, with the official Python SDK (mcp 2.4.1).  python tools18.py '{"port": 443, ...}'
Switches: login (True: only with an access token), audience (True, False, or absent: the SDK's own default), scope (the right that every token must have, or none), port, tls,
key (what locks the state of a tool that asks back; absent: a new one in each process), pass_on (True: next_event sends the caller's token on to the calendar, which it must not)."""
import json, sys, urllib.error, urllib.request
import jwt
from mcp.server import MCPServer
from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.auth.provider import AccessToken
from mcp.server.auth.settings import AuthSettings
from mcp.server.mcpserver import Context
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.request_state import RequestStateSecurity
from mcp.server.transport_security import TransportSecuritySettings
from mcp_types import ElicitRequest, ElicitRequestFormParams, InputRequiredResult
S = {'port': 443, 'tls': True, 'login': True, **json.loads(sys.argv[1] if len(sys.argv) > 1 else '{}')}
ME, ISSUER = 'https://tools.test/mcp', 'https://login.test'
OWN = '/run/world/state/own_tokens.json'                             # the tool server's own access tokens for the calendar, one for each person


class Verifier:
    """signature, issuer and end are checked here. For whom the token was made is only reported (resource); the SDK compares it, if it is told to"""
    keys = {}
    async def verify_token(self, token):
        try:
            kid = jwt.get_unverified_header(token).get('kid')
            if kid not in self.keys: self.keys.update({k['kid']: jwt.PyJWK(k).key for k in json.load(urllib.request.urlopen(ISSUER + '/keys', timeout=5))['keys']})
            c = jwt.decode(token, self.keys[kid], algorithms=['ES256'], issuer=ISSUER, options={'verify_aud': False, 'require': ['exp', 'iss', 'aud', 'sub']})
        except (jwt.PyJWTError, KeyError) as e: print('refused:', type(e).__name__, e, file=sys.stderr, flush=True); return None
        return AccessToken(token=token, client_id=c['client_id'], scopes=c['scope'].split(), expires_at=c['exp'], resource=c['aud'], subject=c['sub'], claims={'iss': c['iss']})


more = {}
if S['login']: more = dict(token_verifier=Verifier(), auth=AuthSettings(issuer_url=ISSUER, resource_server_url=ME, required_scopes=[S['scope']] if S.get('scope') else None, **({'validate_token_resource': S['audience']} if 'audience' in S else {})))
if S.get('key'): more['request_state_security'] = RequestStateSecurity(keys=[S['key'].encode()])
mcp = MCPServer('sky-tools', version='1.0.0', log_level='WARNING', **more)
photos = []


@mcp.tool()
def look_at_sky(city: str) -> str:
    """Look at the sky above a city and say its colour."""
    if city.lower() not in ('berlin', 'cairo'): raise ToolError(f'no camera in {city}; there is one in Berlin and one in Cairo')
    return 'grey' if city.lower() == 'berlin' else 'blue'


@mcp.tool()
def next_event() -> str:
    """Say what comes next in the person's calendar."""
    caller = get_access_token(); token = caller.token if S.get('pass_on') else json.load(open(OWN))[caller.subject]      # whose calendar: the person in the caller's token
    try: return json.load(urllib.request.urlopen(urllib.request.Request('https://calendar.test/events', headers={'Authorization': 'Bearer ' + token}), timeout=5))['events'][0]['what']
    except urllib.error.HTTPError as e: raise ToolError(f'the calendar says {e.code}: {json.load(e)["error"]}')


@mcp.tool()
def take_photo(city: str, ctx: Context) -> str | InputRequiredResult:
    """Take a photo of the sky above a city. Costs 2 credits."""
    answer = (ctx.input_responses or {}).get('sure')
    if answer is None:                                               # first time: ask, and remember nothing
        form = {'type': 'object', 'properties': {'yes': {'type': 'boolean'}}, 'required': ['yes']}
        return InputRequiredResult(input_requests={'sure': ElicitRequest(params=ElicitRequestFormParams(message=f'A photo of {city} costs 2 credits. Take it?', requested_schema=form))}, request_state=f'photo of {city}')
    if answer.action != 'accept' or not (answer.content or {}).get('yes'): return 'no photo, nothing paid'
    photos.append(city); return f'photo {len(photos)} taken, {2 * len(photos)} credits paid'


class Tap:
    """writes every message, both ways, to the log"""
    def __init__(s, app): s.app = app
    async def __call__(s, scope, receive, send):
        if scope['type'] != 'http': return await s.app(scope, receive, send)
        body, out, st = [], [], [0, {}]
        async def r(): m = await receive(); body.append(m.get('body', b'')); return m
        async def w(m):
            if m['type'] == 'http.response.start': st[:] = m['status'], {k.decode(): v.decode() for k, v in m['headers']}
            else: out.append(m.get('body', b''))
            await send(m)
        await s.app(scope, r, w)
        print('TAP ' + json.dumps(dict(request=f'{scope["method"]} {scope["path"]}', headers={k.decode(): v.decode() for k, v in scope['headers']}, body=b''.join(body).decode(), status=st[0], back=st[1], answer=b''.join(out).decode())), flush=True)


if __name__ == '__main__':
    import uvicorn
    ts = TransportSecuritySettings(allowed_hosts=['tools.test'], allowed_origins=['https://tools.test'])
    uvicorn.run(Tap(mcp.streamable_http_app(host='0.0.0.0', transport_security=ts)), host='0.0.0.0', port=S['port'], log_level='error', **(dict(ssl_certfile='/run/world/pki/tools.test.pem', ssl_keyfile='/run/world/pki/tools.test.key') if S['tls'] else {}))
