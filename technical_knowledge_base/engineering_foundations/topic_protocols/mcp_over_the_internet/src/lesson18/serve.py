from mcp.server import MCPServer
from mcp.server.auth.settings import AuthSettings
from mcp.server.transport_security import TransportSecuritySettings
from verifier import Verifier            # questions 1 to 3

mcp = MCPServer("sky-tools", token_verifier=Verifier(), auth=AuthSettings(
    issuer_url="https://login.test",
    resource_server_url="https://tools.test/mcp",
    validate_token_resource=True,        # question 4
    required_scopes=["tools.use"]))      # question 5

@mcp.tool()
def look_at_sky(city: str) -> str:
    """Look at the sky above a city and say its colour."""
    return "grey" if city == "Berlin" else "blue"

names = TransportSecuritySettings(allowed_hosts=["tools.test"])
mcp.run("streamable-http", host="127.0.0.1", port=8000,
        transport_security=names)
