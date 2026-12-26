import asyncio
from mcp import Client
from mcp.client.oauth import BrowserAuth

SERVER = "https://tools.test/mcp"
login = BrowserAuth(
    "Ana's assistant",
    client_metadata_url="https://assistant.test/client.json",
)

async def main():
    async with Client(SERVER, auth=login) as client:
        for tool in (await client.list_tools()).tools:
            print(tool.name)
        r = await client.call_tool("look_at_sky", {"city": "Cairo"})
        print(r.content[0].text)

asyncio.run(main())
