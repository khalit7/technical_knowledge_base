"""The painter's shop as MCP tools (lesson 17): the caller must know the steps."""
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
mcp = MCPServer("paint-shop", version="1.0.0")
SKY = {"noon": "blue", "evening": "red", "night": "black"}

@mcp.tool()
def mix_colour(hour: str) -> str:
    """Mix the colour of the sky at an hour: noon, evening or night."""
    if hour not in SKY:
        raise ToolError("noon, evening or night?")
    return SKY[hour]

@mcp.tool()
def paint_layer(layer: str, colour: str) -> str:
    """Paint one layer. A sky has three, in this order: background, clouds, light."""
    return f"{layer} in {colour}"

if __name__ == "__main__":
    mcp.run("stdio")
