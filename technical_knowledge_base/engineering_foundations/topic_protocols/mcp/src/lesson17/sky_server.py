from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

mcp = MCPServer("sky-tools", version="1.0.0")
CAMERAS = {"berlin": "grey", "cairo": "blue"}

@mcp.tool()
def look_at_sky(city: str) -> str:
    """Look at the sky above a city and say its colour."""
    if city.lower() not in CAMERAS:
        raise ToolError(f"no camera in {city}; there is one in Berlin and one in Cairo")
    return CAMERAS[city.lower()]

if __name__ == "__main__":
    mcp.run("stdio")
