import time, jwt
from cryptography.hazmat.primitives.asymmetric import ec
from mcp.server import MCPServer
from mcp.server.auth.provider import AccessToken
from mcp.server.auth.settings import AuthSettings
from starlette.testclient import TestClient

login_key, ME = ec.generate_private_key(ec.SECP256R1()), "https://tools.test/mcp"

def token_for(service):                      # what the login server does
    return jwt.encode({"iss": "https://login.test", "sub": "ana", "aud": service,
                       "exp": int(time.time()) + 300}, login_key, "ES256")

class Verifier:                              # signature, issuer, end
    async def verify_token(self, token):
        try:
            c = jwt.decode(token, login_key.public_key(), algorithms=["ES256"],
                           issuer="https://login.test", options={"verify_aud": False})
        except jwt.InvalidTokenError:
            return None
        return AccessToken(token=token, client_id="demo", scopes=[],
                           expires_at=c["exp"], resource=c["aud"])

def ask(service, **setting):                 # one request to a server with this setting
    mcp = MCPServer("sky-tools", log_level="ERROR", token_verifier=Verifier(), auth=AuthSettings(
        issuer_url="https://login.test", resource_server_url=ME, **setting))
    with TestClient(mcp.streamable_http_app(), base_url="http://127.0.0.1:8000") as web:
        label = {"io.modelcontextprotocol/protocolVersion": "2026-07-28",
                 "io.modelcontextprotocol/clientCapabilities": {}}
        return web.post("/mcp", headers={
            "Authorization": "Bearer " + token_for(service),
            "Accept": "application/json, text/event-stream",
            "MCP-Protocol-Version": "2026-07-28", "Mcp-Method": "tools/list"},
            json={"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {"_meta": label}}).status_code

for service in ME, "https://calendar.test":
    print(f"token for {service}")
    print("   library's default:           ", ask(service))
    print("   validate_token_resource=True:", ask(service, validate_token_resource=True))
