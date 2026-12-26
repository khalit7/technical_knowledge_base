from mcp.server import MCPServer

mcp = MCPServer("sky-tools", version="1.1.0")
CAMERAS = {"berlin": "grey", "cairo": "blue"}

@mcp.tool()
def look_at_sky(city: str) -> str:
    """Look at the sky above a city and say its colour."""
    return CAMERAS[city.lower()]

@mcp.resource("sky://cameras")
def cameras() -> str:
    """The cities that have a camera."""
    return "Berlin, Cairo"

@mcp.prompt()
def postcard(city: str) -> str:
    """A postcard about the sky above a city."""
    return f"Look at the sky above {city} and write me a postcard of two sentences about it."

if __name__ == "__main__":
    mcp.run("stdio")
