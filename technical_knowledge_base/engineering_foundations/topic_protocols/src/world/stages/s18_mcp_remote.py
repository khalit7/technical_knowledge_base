"""Lesson 18: the same tool server, now at https://tools.test/mcp and behind the login server: from "no token" to the first call. Tokens for the wrong server: failures/f17 to f19."""
from urllib.parse import urlencode
from s16_oauth_pkce import allow, params, visit
import base64, hashlib, secrets
from netw import *
CALL = r'''
import asyncio, sys
from mcp import Client; from mcp.client.oauth import BearerAuth
async def main(t):
    async def token(): return t
    async with Client('https://tools.test/mcp', auth=BearerAuth(token)) as c:
        print([x.name for x in (await c.list_tools()).tools]); r = await c.call_tool('look_at_sky', {'city': 'Cairo'}); print('look_at_sky(Cairo):', r.content[0].text)
asyncio.run(main(sys.argv[1]))
'''
RAW = "curl -si --http1.1 https://tools.test/mcp -H 'accept: application/json, text/event-stream' --json '{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"tools/list\"}'"
def get_token(w, scope='tools.use', resource='https://tools.test/mcp'):
    v = secrets.token_urlsafe(32); q = dict(response_type='code', client_id='laptop-agent', redirect_uri='http://127.0.0.1:9999/callback', scope=scope, resource=resource, state='s1', code_challenge=base64.urlsafe_b64encode(hashlib.sha256(v.encode()).digest()).rstrip(b'=').decode(), code_challenge_method='S256')
    _, back, _ = allow(w, 'https://login.test/authorize?' + urlencode(q)); f = dict(grant_type='authorization_code', client_id='laptop-agent', redirect_uri=q['redirect_uri'], code=params(back)['code'], code_verifier=v, resource=resource)
    return json.loads(w.run('laptop', "curl -s https://login.test/token -d '" + urlencode(f) + "'").out)['access_token']
def taps(w): return [json.loads(l[4:]) for l in w.log('tools_server@tools').splitlines() if l.startswith('TAP ')]
if __name__ == '__main__':
    head(18, 'MCP over the internet')
    with World('login', 'tools') as w:
        w.stop('tools_server@tools'); w.start_tools('http-login')
        print('1. a call without a token'); w.show('laptop', RAW, label='curl -i https://tools.test/mcp --json {tools/list}')
        print('2. where may I log in?'); w.show('laptop', 'curl -s https://tools.test/.well-known/oauth-protected-resource/mcp')
        print('3. how?'); w.show('laptop', 'curl -s https://login.test/.well-known/oauth-authorization-server')
        T = get_token(w); print('4. login as in lesson 16; inside the token:', base64.urlsafe_b64decode(T.split('.')[1] + '==').decode()); n = len(taps(w))
        cap = w.capture('laptop', filt='tcp'); print('5. the client of the SDK with the token'); print(w.run('laptop', [PY, '-c', CALL, T])); C = count(cap.stop()); print('  ', C); time.sleep(.3)
        for t in taps(w)[n:]: print(f'\n   {t["request"]}  {t["headers"]}\n     {t["body"][:600]}\n   {t["status"]}  {t["answer headers"]}\n     {t["answer"].strip()[:900]}')
